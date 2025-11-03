"""
Security Scanner Module
Integrates with netcat, nmap, hydra, and metasploit for vulnerability detection
"""

import socket
import subprocess
import json
import threading
from datetime import datetime
from typing import List, Dict, Optional
import shutil
import concurrent.futures

class SecurityScanner:
    """Advanced security scanner for network vulnerability assessment"""

    # Common ports and their services
    COMMON_PORTS = {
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
        3306: 'MySQL',
        3389: 'RDP',
        5432: 'PostgreSQL',
        5900: 'VNC',
        8080: 'HTTP-Alt',
        8443: 'HTTPS-Alt'
    }

    # Vulnerable service patterns
    VULNERABLE_SERVICES = {
        'telnet': {'severity': 'high', 'reason': 'Unencrypted protocol'},
        'ftp': {'severity': 'medium', 'reason': 'Unencrypted file transfer'},
        'http': {'severity': 'low', 'reason': 'Unencrypted web traffic'},
        'vnc': {'severity': 'high', 'reason': 'Remote desktop access'},
        'smb': {'severity': 'medium', 'reason': 'File sharing enabled'}
    }

    def __init__(self):
        """Initialize scanner and check available tools"""
        self.available_tools = self._check_tools()
        self.scan_results = {}

    def _check_tools(self) -> Dict[str, bool]:
        """Check which security tools are installed"""
        tools = {
            'nc': shutil.which('nc') is not None,
            'nmap': shutil.which('nmap') is not None,
            'hydra': shutil.which('hydra') is not None,
            'msfconsole': shutil.which('msfconsole') is not None
        }
        return tools

    def scan_port(self, ip: str, port: int, timeout: float = 1.0) -> Dict:
        """
        Scan a single port using Python sockets

        Args:
            ip: Target IP address
            port: Port number to scan
            timeout: Connection timeout in seconds

        Returns:
            Dict with port status and service info
        """
        result = {
            'port': port,
            'status': 'closed',
            'service': self.COMMON_PORTS.get(port, 'Unknown'),
            'banner': None
        }

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)

            # Try to connect
            connect_result = sock.connect_ex((ip, port))

            if connect_result == 0:
                result['status'] = 'open'

                # Try to grab banner
                try:
                    sock.send(b'HEAD / HTTP/1.0\r\n\r\n')
                    banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
                    if banner:
                        result['banner'] = banner[:200]  # Limit banner length
                except:
                    pass

            sock.close()
        except socket.timeout:
            result['status'] = 'filtered'
        except Exception as e:
            result['error'] = str(e)

        return result

    def scan_common_ports(self, ip: str, max_workers: int = 10) -> List[Dict]:
        """
        Scan common ports on a target IP

        Args:
            ip: Target IP address
            max_workers: Number of concurrent threads

        Returns:
            List of open ports with details
        """
        open_ports = []

        # Use ThreadPoolExecutor for concurrent scanning
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(self.scan_port, ip, port): port
                for port in self.COMMON_PORTS.keys()
            }

            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                if result['status'] == 'open':
                    open_ports.append(result)

        return sorted(open_ports, key=lambda x: x['port'])

    def scan_port_range(self, ip: str, start_port: int = 1, end_port: int = 1024,
                       max_workers: int = 50) -> List[Dict]:
        """
        Scan a range of ports

        Args:
            ip: Target IP address
            start_port: Starting port number
            end_port: Ending port number
            max_workers: Number of concurrent threads

        Returns:
            List of open ports
        """
        open_ports = []

        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(self.scan_port, ip, port): port
                for port in range(start_port, end_port + 1)
            }

            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                if result['status'] == 'open':
                    open_ports.append(result)

        return sorted(open_ports, key=lambda x: x['port'])

    def nmap_scan(self, ip: str, scan_type: str = 'quick') -> Optional[Dict]:
        """
        Use nmap for advanced scanning if available

        Args:
            ip: Target IP address
            scan_type: 'quick', 'full', 'vulnerability'

        Returns:
            Scan results or None if nmap not available
        """
        if not self.available_tools['nmap']:
            return None

        try:
            # Define scan commands
            scan_commands = {
                'quick': ['nmap', '-F', '-sV', ip],  # Fast scan with version detection
                'full': ['nmap', '-p-', '-sV', '-O', ip],  # Full port scan
                'vulnerability': ['nmap', '--script=vuln', ip]  # Vulnerability scan
            }

            cmd = scan_commands.get(scan_type, scan_commands['quick'])

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )

            return {
                'output': result.stdout,
                'scan_type': scan_type,
                'timestamp': datetime.now().isoformat()
            }
        except subprocess.TimeoutExpired:
            return {'error': 'Scan timeout'}
        except Exception as e:
            return {'error': str(e)}

    def detect_vulnerabilities(self, ip: str, open_ports: List[Dict]) -> List[Dict]:
        """
        Analyze open ports for known vulnerabilities

        Args:
            ip: Target IP address
            open_ports: List of open ports from scan

        Returns:
            List of detected vulnerabilities
        """
        vulnerabilities = []

        for port_info in open_ports:
            service = port_info['service'].lower()
            port = port_info['port']

            # Check for vulnerable services
            for vuln_service, vuln_info in self.VULNERABLE_SERVICES.items():
                if vuln_service in service.lower():
                    vulnerabilities.append({
                        'ip': ip,
                        'port': port,
                        'service': service,
                        'severity': vuln_info['severity'],
                        'issue': vuln_info['reason'],
                        'recommendation': f'Consider disabling {service} or using encrypted alternative'
                    })

            # Check for default/dangerous ports
            if port == 23:  # Telnet
                vulnerabilities.append({
                    'ip': ip,
                    'port': port,
                    'service': service,
                    'severity': 'critical',
                    'issue': 'Telnet exposes credentials in plaintext',
                    'recommendation': 'Disable Telnet and use SSH instead'
                })

            if port == 21:  # FTP
                vulnerabilities.append({
                    'ip': ip,
                    'port': port,
                    'service': service,
                    'severity': 'high',
                    'issue': 'FTP transmits credentials in cleartext',
                    'recommendation': 'Use SFTP or FTPS instead'
                })

            if port == 445:  # SMB
                vulnerabilities.append({
                    'ip': ip,
                    'port': port,
                    'service': service,
                    'severity': 'medium',
                    'issue': 'SMB exposed to network (potential ransomware target)',
                    'recommendation': 'Restrict SMB access or use VPN'
                })

        return vulnerabilities

    def scan_device(self, ip: str, scan_level: str = 'quick') -> Dict:
        """
        Comprehensive device security scan

        Args:
            ip: Target IP address
            scan_level: 'quick', 'standard', 'deep'

        Returns:
            Complete scan results
        """
        scan_result = {
            'ip': ip,
            'timestamp': datetime.now().isoformat(),
            'scan_level': scan_level,
            'open_ports': [],
            'vulnerabilities': [],
            'tools_used': []
        }

        # Determine scan approach
        if scan_level == 'quick':
            # Scan only common ports
            open_ports = self.scan_common_ports(ip, max_workers=20)
            scan_result['tools_used'].append('python-socket')

        elif scan_level == 'standard':
            # Scan ports 1-1024
            open_ports = self.scan_port_range(ip, 1, 1024, max_workers=50)
            scan_result['tools_used'].append('python-socket')

        else:  # deep
            # Use nmap if available, otherwise scan 1-65535
            if self.available_tools['nmap']:
                nmap_result = self.nmap_scan(ip, 'full')
                scan_result['nmap_output'] = nmap_result
                scan_result['tools_used'].append('nmap')
                # Also do socket scan for structured data
                open_ports = self.scan_port_range(ip, 1, 1024, max_workers=100)
            else:
                open_ports = self.scan_port_range(ip, 1, 65535, max_workers=100)
                scan_result['tools_used'].append('python-socket')

        scan_result['open_ports'] = open_ports

        # Detect vulnerabilities
        scan_result['vulnerabilities'] = self.detect_vulnerabilities(ip, open_ports)

        # Calculate risk score
        scan_result['risk_score'] = self._calculate_risk_score(
            len(open_ports),
            scan_result['vulnerabilities']
        )

        # Store results
        self.scan_results[ip] = scan_result

        return scan_result

    def _calculate_risk_score(self, port_count: int, vulnerabilities: List[Dict]) -> int:
        """
        Calculate risk score (0-100) based on findings

        Args:
            port_count: Number of open ports
            vulnerabilities: List of vulnerabilities

        Returns:
            Risk score 0-100
        """
        score = 0

        # Base score from open ports (max 30 points)
        score += min(port_count * 2, 30)

        # Add points based on vulnerability severity
        severity_scores = {
            'critical': 20,
            'high': 15,
            'medium': 10,
            'low': 5
        }

        for vuln in vulnerabilities:
            score += severity_scores.get(vuln.get('severity', 'low'), 5)

        return min(score, 100)

    def get_recommendations(self, ip: str) -> List[str]:
        """
        Get security recommendations for a device

        Args:
            ip: Target IP address

        Returns:
            List of recommendations
        """
        if ip not in self.scan_results:
            return ["Run a security scan first"]

        results = self.scan_results[ip]
        recommendations = []

        # Add vulnerability-specific recommendations
        for vuln in results.get('vulnerabilities', []):
            recommendations.append(vuln.get('recommendation', ''))

        # General recommendations
        if len(results['open_ports']) > 10:
            recommendations.append("High number of open ports detected. Close unnecessary services.")

        if results['risk_score'] > 70:
            recommendations.append("CRITICAL: High risk score detected. Immediate action recommended.")
        elif results['risk_score'] > 40:
            recommendations.append("WARNING: Medium risk detected. Review security settings.")

        return list(set(recommendations))  # Remove duplicates

    def export_scan_results(self, ip: str = None) -> Dict:
        """
        Export scan results for API/frontend

        Args:
            ip: Specific IP or None for all results

        Returns:
            Scan results dictionary
        """
        if ip:
            return self.scan_results.get(ip, {})
        return self.scan_results
