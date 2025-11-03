import socket
import subprocess
import re
import json
import time
import threading
import os
from datetime import datetime
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO
import requests
from dotenv import load_dotenv
from anomaly_detector import AnomalyDetector
from claude_analyzer import ClaudeNetworkAnalyzer
from traffic_analyzer import TrafficAnalyzer
from security_scanner import SecurityScanner

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Store network data
network_data = {
    'devices': [],
    'bandwidth': {},
    'speed_test': {},
    'network_health': {}
}

# Store device labels and deep scan results
device_labels = {}
deep_scan_results = {}

# Initialize security components
anomaly_detector = AnomalyDetector(sensitivity="medium")
claude_analyzer = ClaudeNetworkAnalyzer(api_key=os.getenv('ANTHROPIC_API_KEY'))
traffic_analyzer = TrafficAnalyzer()
security_scanner = SecurityScanner()

def get_local_ip():
    """Get the local IP address of this machine"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except:
        return "127.0.0.1"

def get_network_prefix():
    """Get the network prefix (e.g., 192.168.1)"""
    local_ip = get_local_ip()
    return '.'.join(local_ip.split('.')[:-1])

def scan_network():
    """Scan the local network for active devices using arp-scan"""
    devices = []
    network_prefix = get_network_prefix()
    
    try:
        # Try using arp-scan (requires sudo, but fallback to arp)
        result = subprocess.run(
            ['arp', '-a'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            lines = result.stdout.split('\n')
            for line in lines:
                # Parse arp output: hostname (ip) at mac [ether] on interface
                match = re.search(r'\(([\d\.]+)\)\s+at\s+([\da-f:]+)', line, re.IGNORECASE)
                if match:
                    ip = match.group(1)
                    mac = match.group(2).upper()
                    
                    if ip.startswith(network_prefix):
                        # Extract hostname if present
                        hostname_match = re.search(r'^(\S+)\s+\(', line)
                        hostname = hostname_match.group(1) if hostname_match else 'Unknown'
                        
                        # Get vendor from MAC address
                        vendor = get_vendor_from_mac(mac)
                        
                        devices.append({
                            'ip': ip,
                            'mac': mac,
                            'hostname': hostname,
                            'vendor': vendor,
                            'status': 'active',
                            'last_seen': datetime.now().isoformat()
                        })
        
        # Add this device (host machine)
        local_ip = get_local_ip()
        local_hostname = socket.gethostname()
        devices.append({
            'ip': local_ip,
            'mac': 'N/A',
            'hostname': local_hostname,
            'vendor': 'This Computer',
            'status': 'active',
            'last_seen': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error scanning network: {e}")
    
    return devices

def get_vendor_from_mac(mac):
    """Get vendor name from MAC address using macvendors.com API"""
    try:
        mac_prefix = ':'.join(mac.split(':')[:3])
        response = requests.get(f'https://api.macvendors.com/{mac_prefix}', timeout=2)
        if response.status_code == 200:
            return response.text
    except:
        pass
    return 'Unknown'

def run_speed_test():
    """Run a speed test using speedtest-cli"""
    try:
        result = subprocess.run(
            ['speedtest-cli', '--json'],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            data = json.loads(result.stdout)
            return {
                'download': round(data['download'] / 1_000_000, 2),  # Convert to Mbps
                'upload': round(data['upload'] / 1_000_000, 2),      # Convert to Mbps
                'ping': round(data['ping'], 2),
                'server': data.get('server', {}).get('sponsor', 'Unknown'),
                'timestamp': datetime.now().isoformat()
            }
    except Exception as e:
        print(f"Speed test error: {e}")
    
    return {
        'download': 0,
        'upload': 0,
        'ping': 0,
        'server': 'Error',
        'timestamp': datetime.now().isoformat()
    }

def check_network_health():
    """Check network health metrics"""
    health = {
        'gateway_reachable': False,
        'internet_reachable': False,
        'dns_working': False,
        'latency_ms': 0,
        'packet_loss': 0
    }

    try:
        # Get default gateway (macOS compatible)
        result = subprocess.run(['netstat', '-nr'], capture_output=True, text=True, timeout=5)
        # On macOS, look for default route in netstat output
        gateway_match = re.search(r'default\s+([\d\.]+)', result.stdout)

        if gateway_match:
            gateway = gateway_match.group(1)

            # Ping gateway (macOS format)
            ping_result = subprocess.run(
                ['ping', '-c', '4', gateway],
                capture_output=True,
                text=True,
                timeout=10
            )

            if ping_result.returncode == 0:
                health['gateway_reachable'] = True

                # Extract latency (macOS ping format: min/avg/max/stddev)
                latency_match = re.search(r'min/avg/max/stddev = [\d\.]+/([\d\.]+)/', ping_result.stdout)
                if latency_match:
                    health['latency_ms'] = round(float(latency_match.group(1)), 2)

                # Extract packet loss
                loss_match = re.search(r'([\d\.]+)% packet loss', ping_result.stdout)
                if loss_match:
                    health['packet_loss'] = float(loss_match.group(1))

        # Check internet connectivity
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            health['internet_reachable'] = True
        except:
            pass

        # Check DNS
        try:
            socket.gethostbyname('google.com')
            health['dns_working'] = True
        except:
            pass

    except Exception as e:
        print(f"Health check error: {e}")

    return health

def scan_common_ports(ip_address, timeout=1):
    """Scan common ports on a device"""
    common_ports = {
        20: 'FTP-DATA',
        21: 'FTP',
        22: 'SSH',
        23: 'Telnet',
        25: 'SMTP',
        53: 'DNS',
        80: 'HTTP',
        110: 'POP3',
        143: 'IMAP',
        443: 'HTTPS',
        445: 'SMB',
        548: 'AFP',
        587: 'SMTP',
        993: 'IMAPS',
        995: 'POP3S',
        3306: 'MySQL',
        3389: 'RDP',
        5000: 'UPnP',
        5432: 'PostgreSQL',
        5900: 'VNC',
        8080: 'HTTP-ALT',
        8443: 'HTTPS-ALT',
        9000: 'Web-Admin'
    }

    open_ports = []
    print(f"Scanning ports on {ip_address}...")

    for port, service in common_ports.items():
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((ip_address, port))

            if result == 0:
                open_ports.append({
                    'port': port,
                    'service': service,
                    'state': 'open'
                })
                print(f"  Found open port: {port} ({service})")

            sock.close()
        except:
            pass

    return open_ports

def detect_device_type(device_info, open_ports):
    """Detect device type with confidence level based on available information"""
    vendor = (device_info.get('vendor') or '').lower()
    hostname = (device_info.get('hostname') or '').lower()
    mac = (device_info.get('mac') or '').upper()

    # Port-based detection
    port_numbers = [p['port'] for p in open_ports]

    # Detection rules with confidence scores
    detections = []

    # Router/Gateway detection
    if any(word in hostname for word in ['router', 'gateway']) or \
       any(port in port_numbers for port in [80, 443, 8080]) and 53 in port_numbers:
        detections.append(('router', 85))

    # Web Server
    if 80 in port_numbers or 443 in port_numbers or 8080 in port_numbers:
        detections.append(('web-server', 70))

    # Database Server
    if 3306 in port_numbers or 5432 in port_numbers:
        detections.append(('database-server', 90))

    # NAS/File Server
    if 445 in port_numbers or 548 in port_numbers:
        detections.append(('file-server', 80))

    # Smart TV / Media Device
    if any(word in hostname for word in ['tv', 'roku', 'chromecast', 'firetv']) or \
       any(word in vendor for word in ['roku', 'chromecast', 'samsung', 'lg', 'sony']):
        detections.append(('smart-tv', 90))

    # Mobile Device
    if any(word in hostname for word in ['iphone', 'ipad', 'android', 'phone']) or \
       any(word in vendor for word in ['apple', 'samsung', 'google', 'oneplus', 'xiaomi']):
        detections.append(('mobile', 85))

    # Apple Device
    if 'apple' in vendor or any(word in hostname for word in ['iphone', 'ipad', 'mac', 'airpods']):
        detections.append(('apple-device', 95))

    # Computer/Desktop
    if any(word in hostname for word in ['pc', 'desktop', 'laptop', 'macbook', 'imac']) or \
       22 in port_numbers:  # SSH often indicates a computer
        detections.append(('computer', 75))

    # IoT/Smart Home
    if any(word in vendor for word in ['nest', 'ring', 'ecobee', 'philips']) or \
       any(word in hostname for word in ['smart', 'iot', 'sensor']):
        detections.append(('iot-device', 80))

    # Gaming Console
    if any(word in hostname for word in ['playstation', 'xbox', 'nintendo', 'ps4', 'ps5']):
        detections.append(('gaming-console', 90))

    # Printer
    if any(word in hostname for word in ['printer', 'hp', 'canon', 'epson']) or \
       any(word in vendor for word in ['hp', 'canon', 'epson', 'brother']):
        detections.append(('printer', 85))

    # This Computer
    if device_info.get('vendor') == 'This Computer':
        detections.append(('host-computer', 100))

    # Default to generic device
    if not detections:
        detections.append(('unknown', 30))

    # Return the detection with highest confidence
    device_type, confidence = max(detections, key=lambda x: x[1])

    return {
        'type': device_type,
        'confidence': confidence,
        'all_detections': detections
    }

def deep_scan_device(ip_address):
    """Perform a deep scan on a specific device"""
    try:
        print(f"\n=== Deep Scanning {ip_address} ===")

        # Find device in current network data
        device_info = None
        for device in network_data['devices']:
            if device['ip'] == ip_address:
                device_info = device
                break

        if not device_info:
            return {'error': 'Device not found'}

        # Scan ports
        open_ports = scan_common_ports(ip_address)

        # Detect device type
        device_type_info = detect_device_type(device_info, open_ports)

        # Try to get more hostname info
        try:
            hostname_info = socket.gethostbyaddr(ip_address)
            resolved_hostname = hostname_info[0]
        except:
            resolved_hostname = device_info.get('hostname', 'Unknown')

        # Ping statistics
        try:
            ping_result = subprocess.run(
                ['ping', '-c', '4', ip_address],
                capture_output=True,
                text=True,
                timeout=10
            )

            if ping_result.returncode == 0:
                # Extract latency info
                latency_match = re.search(r'min/avg/max/stddev = ([\d\.]+)/([\d\.]+)/([\d\.]+)/([\d\.]+)', ping_result.stdout)
                if latency_match:
                    latency_info = {
                        'min': float(latency_match.group(1)),
                        'avg': float(latency_match.group(2)),
                        'max': float(latency_match.group(3)),
                        'stddev': float(latency_match.group(4))
                    }
                else:
                    latency_info = None

                # Packet loss
                loss_match = re.search(r'([\d\.]+)% packet loss', ping_result.stdout)
                packet_loss = float(loss_match.group(1)) if loss_match else 0.0
            else:
                latency_info = None
                packet_loss = 100.0
        except:
            latency_info = None
            packet_loss = None

        scan_result = {
            'ip': ip_address,
            'hostname': resolved_hostname,
            'mac': device_info.get('mac'),
            'vendor': device_info.get('vendor'),
            'open_ports': open_ports,
            'device_type': device_type_info,
            'latency': latency_info,
            'packet_loss': packet_loss,
            'scan_timestamp': datetime.now().isoformat(),
            'custom_label': device_labels.get(ip_address, None)
        }

        # Store the result
        deep_scan_results[ip_address] = scan_result

        print(f"Deep scan complete for {ip_address}")
        print(f"  Device Type: {device_type_info['type']} (confidence: {device_type_info['confidence']}%)")
        print(f"  Open Ports: {len(open_ports)}")

        return scan_result

    except Exception as e:
        print(f"Error during deep scan: {e}")
        return {'error': str(e)}

def monitor_bandwidth():
    """Monitor bandwidth usage (simplified version)"""
    # This is a placeholder - real bandwidth monitoring requires packet sniffing
    # which needs elevated privileges. For demo purposes, we'll return simulated data
    bandwidth = {}
    
    for device in network_data['devices']:
        bandwidth[device['ip']] = {
            'download': round(time.time() % 100, 2),  # Simulated data
            'upload': round(time.time() % 50, 2)      # Simulated data
        }
    
    return bandwidth

def update_network_data():
    """Background thread to continuously update network data"""
    while True:
        try:
            # Scan for devices
            network_data['devices'] = scan_network()

            # Update bandwidth
            network_data['bandwidth'] = monitor_bandwidth()

            # Check network health
            network_data['network_health'] = check_network_health()

            # Collect traffic data and update baselines for anomaly detection
            try:
                all_traffic = traffic_analyzer.get_all_device_traffic(
                    network_data['devices'],
                    deep_scan_results
                )

                # Update baselines for each device
                for device_ip, traffic_stats in all_traffic.items():
                    anomaly_detector.update_baseline(device_ip, traffic_stats)
            except Exception as e:
                print(f"Error in traffic analysis: {e}")

            # Emit updated data to all connected clients
            socketio.emit('network_update', network_data)

            print(f"Network update: {len(network_data['devices'])} devices found")

        except Exception as e:
            print(f"Error updating network data: {e}")

        time.sleep(5)  # Update every 5 seconds

@app.route('/api/devices')
def get_devices():
    """Get all discovered devices"""
    return jsonify(network_data['devices'])

@app.route('/api/bandwidth')
def get_bandwidth():
    """Get bandwidth data for all devices"""
    return jsonify(network_data['bandwidth'])

@app.route('/api/speed-test')
def speed_test():
    """Run a speed test"""
    result = run_speed_test()
    network_data['speed_test'] = result
    return jsonify(result)

@app.route('/api/health')
def health():
    """Get network health metrics"""
    return jsonify(network_data['network_health'])

@app.route('/api/status')
def status():
    """Get all network data at once"""
    return jsonify(network_data)

@app.route('/api/devices/<ip>/deep-scan', methods=['POST'])
def run_deep_scan(ip):
    """Perform a deep scan on a specific device"""
    try:
        result = deep_scan_device(ip)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/devices/<ip>/deep-scan', methods=['GET'])
def get_deep_scan(ip):
    """Get deep scan results for a device"""
    if ip in deep_scan_results:
        return jsonify(deep_scan_results[ip])
    else:
        return jsonify({'error': 'No scan results found for this device'}), 404

@app.route('/api/devices/<ip>/label', methods=['POST'])
def update_device_label(ip):
    """Update the custom label for a device"""
    try:
        data = request.get_json()
        label = data.get('label', '')
        device_labels[ip] = label

        # Also update in deep scan results if exists
        if ip in deep_scan_results:
            deep_scan_results[ip]['custom_label'] = label

        return jsonify({'success': True, 'ip': ip, 'label': label})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/devices/<ip>/label', methods=['GET'])
def get_device_label(ip):
    """Get the custom label for a device"""
    label = device_labels.get(ip, None)
    return jsonify({'ip': ip, 'label': label})

@app.route('/api/security/analyze', methods=['GET'])
def analyze_security():
    """Analyze overall network security"""
    try:
        devices = network_data.get('devices', [])
        network_health = network_data.get('network_health', {})
        recent_anomalies = anomaly_detector.get_recent_anomalies(hours=1)

        # Use Claude to analyze overall security
        analysis = claude_analyzer.analyze_network_overview(
            devices=devices,
            network_health=network_health,
            recent_anomalies=recent_anomalies
        )

        return jsonify(analysis)

    except Exception as e:
        print(f"Error in security analysis: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/security/device/<device_ip>', methods=['GET'])
def analyze_device_security(device_ip):
    """Analyze security for a specific device"""
    try:
        # Get device info
        device_data = None
        for device in network_data['devices']:
            if device['ip'] == device_ip:
                device_data = device
                break

        if not device_data:
            return jsonify({'error': 'Device not found'}), 404

        # Get current traffic stats
        deep_scan = deep_scan_results.get(device_ip)
        traffic_stats = traffic_analyzer.analyze_device_traffic(device_ip, deep_scan)

        # Check for anomalies
        anomaly_result = anomaly_detector.detect_anomalies(device_ip, traffic_stats)

        # If anomalous, get Claude's analysis
        if anomaly_result['is_anomalous']:
            baseline = anomaly_detector.get_device_baseline(device_ip)
            claude_analysis = claude_analyzer.analyze_traffic_pattern(
                device_data=device_data,
                traffic_stats=traffic_stats,
                baseline=baseline
            )

            # Merge results
            anomaly_result['claude_analysis'] = claude_analysis

        return jsonify(anomaly_result)

    except Exception as e:
        print(f"Error analyzing device {device_ip}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/security/anomalies', methods=['GET'])
def get_anomalies():
    """Get recent anomalies"""
    try:
        hours = request.args.get('hours', 24, type=int)
        anomalies = anomaly_detector.get_recent_anomalies(hours=hours)
        return jsonify(anomalies)
    except Exception as e:
        print(f"Error getting anomalies: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/security/scan/<ip>', methods=['POST'])
def scan_device_for_vulnerabilities(ip):
    """
    Perform a security vulnerability scan on a device
    Query params: scan_level (quick/standard/deep)
    """
    try:
        scan_level = request.args.get('scan_level', 'quick')
        print(f"Starting {scan_level} security scan on {ip}...")

        # Run the scan in a thread to avoid blocking
        result = security_scanner.scan_device(ip, scan_level)

        return jsonify({
            'success': True,
            'scan_result': result
        })
    except Exception as e:
        print(f"Error scanning {ip}: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/security/scan/<ip>', methods=['GET'])
def get_scan_results(ip):
    """Get the latest security scan results for a device"""
    try:
        results = security_scanner.export_scan_results(ip)
        if results:
            return jsonify(results)
        else:
            return jsonify({'error': 'No scan results found for this device'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/security/scan/all', methods=['GET'])
def get_all_scan_results():
    """Get all security scan results"""
    try:
        results = security_scanner.export_scan_results()
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/security/recommendations/<ip>', methods=['GET'])
def get_security_recommendations(ip):
    """Get security recommendations for a device"""
    try:
        recommendations = security_scanner.get_recommendations(ip)
        return jsonify({
            'ip': ip,
            'recommendations': recommendations
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/security/tools', methods=['GET'])
def get_available_tools():
    """Get list of available security tools"""
    try:
        tools = security_scanner.available_tools
        return jsonify({
            'available_tools': tools,
            'recommendations': [
                'Install nmap for advanced scanning: brew install nmap',
                'Install hydra for password testing: brew install hydra',
                'Install metasploit for vulnerability exploitation: brew install --cask metasploit'
            ] if not all(tools.values()) else []
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    socketio.emit('network_update', network_data)

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    import os
    import threading

    # Print startup info
    print("Starting Network Monitor...")
    print(f"Local IP: {get_local_ip()}")
    print(f"Network: {get_network_prefix()}.0/24")

    # Start background monitoring thread
    monitor_thread = threading.Thread(target=update_network_data, daemon=True)
    monitor_thread.start()

    # Force the port explicitly and report it
    port = int(os.environ.get("PORT", 5050))
    print(f"Starting Flask app on port {port}...")

    # Run SocketIO app with safe settings
    try:
        socketio.run(
            app,
            host='0.0.0.0',
            port=port,
            debug=False,               # Keep debug off to avoid extra reloader processes
            use_reloader=False,        # Prevent hidden reloader from using default port 5000
            allow_unsafe_werkzeug=True # Needed for dev server with SocketIO
        )
    except OSError as e:
        print(f"Failed to start on port {port}: {e}")
        print("Try a different port by setting the PORT environment variable, e.g.:")
        print("  export PORT=5051")
