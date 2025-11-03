"""
Traffic Analyzer Module
Collects detailed traffic metrics from network monitoring data
"""

import subprocess
import re
from typing import Dict, List
from collections import defaultdict
import time


class TrafficAnalyzer:
    def __init__(self):
        """Initialize the traffic analyzer"""
        self.connection_history = defaultdict(list)
        self.port_history = defaultdict(set)

    def analyze_device_traffic(self, device_ip: str, deep_scan_data: Dict = None) -> Dict:
        """
        Analyze traffic for a specific device

        Args:
            device_ip: IP address of the device
            deep_scan_data: Optional deep scan results with open ports

        Returns:
            Traffic statistics dictionary
        """
        stats = {
            'connections_per_minute': 0,
            'bytes_sent': 0,
            'bytes_received': 0,
            'unique_ports': 0,
            'connection_count': 0,
            'protocols': [],
            'destination_ips': []
        }

        try:
            # Get connection statistics using netstat
            netstat_result = subprocess.run(
                ['netstat', '-an'],
                capture_output=True,
                text=True,
                timeout=5
            )

            if netstat_result.returncode == 0:
                connections = self._parse_netstat(netstat_result.stdout, device_ip)
                stats['connection_count'] = len(connections)
                stats['unique_ports'] = len(set(c['port'] for c in connections))
                stats['protocols'] = list(set(c['protocol'] for c in connections))
                stats['destination_ips'] = list(set(c['dest_ip'] for c in connections if c['dest_ip']))

                # Track connection rate
                current_time = time.time()
                self.connection_history[device_ip].append({
                    'timestamp': current_time,
                    'count': len(connections)
                })

                # Calculate connections per minute
                recent_connections = [
                    c for c in self.connection_history[device_ip]
                    if current_time - c['timestamp'] <= 60
                ]
                if recent_connections:
                    stats['connections_per_minute'] = sum(c['count'] for c in recent_connections) / len(recent_connections)

            # Add port scan data if available
            if deep_scan_data and 'open_ports' in deep_scan_data:
                open_ports = deep_scan_data['open_ports']
                for port_info in open_ports:
                    self.port_history[device_ip].add(port_info['port'])

                # Update unique ports with historical data
                stats['unique_ports'] = len(self.port_history[device_ip])

            # Get network interface statistics (bytes sent/received)
            # This is a simplified version - real implementation would need packet capture
            try:
                ifconfig_result = subprocess.run(
                    ['netstat', '-ib'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )

                if ifconfig_result.returncode == 0:
                    bytes_data = self._parse_interface_bytes(ifconfig_result.stdout)
                    stats['bytes_sent'] = bytes_data.get('bytes_out', 0)
                    stats['bytes_received'] = bytes_data.get('bytes_in', 0)
            except:
                pass

        except Exception as e:
            print(f"Error analyzing traffic for {device_ip}: {e}")

        return stats

    def _parse_netstat(self, netstat_output: str, device_ip: str) -> List[Dict]:
        """Parse netstat output to extract connection information"""
        connections = []
        lines = netstat_output.split('\n')

        for line in lines:
            # Match lines with the device IP
            if device_ip in line:
                parts = line.split()
                if len(parts) >= 4:
                    protocol = parts[0].lower()

                    # Extract local and foreign addresses
                    local_addr = parts[3] if len(parts) > 3 else ''
                    foreign_addr = parts[4] if len(parts) > 4 else ''

                    # Parse port from address (format: ip.port or ip:port)
                    port_match = re.search(r'[\.\:](\d+)$', local_addr)
                    port = int(port_match.group(1)) if port_match else 0

                    # Parse destination IP
                    dest_ip_match = re.search(r'^([\d\.]+)', foreign_addr)
                    dest_ip = dest_ip_match.group(1) if dest_ip_match else None

                    connections.append({
                        'protocol': protocol,
                        'port': port,
                        'dest_ip': dest_ip,
                        'state': parts[5] if len(parts) > 5 else 'UNKNOWN'
                    })

        return connections

    def _parse_interface_bytes(self, netstat_output: str) -> Dict:
        """Parse network interface statistics"""
        bytes_data = {
            'bytes_in': 0,
            'bytes_out': 0
        }

        lines = netstat_output.split('\n')
        for line in lines:
            # Look for interface statistics (excluding loopback)
            if 'Link' in line or 'en0' in line or 'en1' in line:
                parts = line.split()
                if len(parts) >= 7:
                    try:
                        # netstat -ib format: Name Mtu Network Address Ipkts Ierrs Ibytes Opkts Oerrs Obytes
                        bytes_data['bytes_in'] += int(parts[6]) if parts[6].isdigit() else 0
                        bytes_data['bytes_out'] += int(parts[9]) if len(parts) > 9 and parts[9].isdigit() else 0
                    except (ValueError, IndexError):
                        pass

        return bytes_data

    def get_all_device_traffic(self, devices: List[Dict], deep_scan_results: Dict = None) -> Dict:
        """
        Get traffic statistics for all devices

        Args:
            devices: List of device dictionaries
            deep_scan_results: Optional dictionary of deep scan results by IP

        Returns:
            Dictionary mapping device IPs to their traffic stats
        """
        traffic_data = {}

        for device in devices:
            device_ip = device.get('ip')
            if device_ip:
                deep_scan = deep_scan_results.get(device_ip) if deep_scan_results else None
                traffic_data[device_ip] = self.analyze_device_traffic(device_ip, deep_scan)

        return traffic_data

    def clear_history(self, device_ip: str = None):
        """Clear history for a device or all devices"""
        if device_ip:
            self.connection_history.pop(device_ip, None)
            self.port_history.pop(device_ip, None)
        else:
            self.connection_history.clear()
            self.port_history.clear()


# Example usage
if __name__ == "__main__":
    analyzer = TrafficAnalyzer()

    # Test with a device IP
    test_ip = "192.168.1.100"
    stats = analyzer.analyze_device_traffic(test_ip)

    print(f"Traffic stats for {test_ip}:")
    print(f"  Connections: {stats['connection_count']}")
    print(f"  Unique ports: {stats['unique_ports']}")
    print(f"  Protocols: {stats['protocols']}")
    print(f"  Connections/min: {stats['connections_per_minute']:.2f}")
