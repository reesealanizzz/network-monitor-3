"""
Network Anomaly Detection Engine
Combines statistical analysis with Claude AI for intelligent threat detection
"""

import json
import time
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List, Optional, Tuple
import statistics

class AnomalyDetector:
    def __init__(self, sensitivity: str = "medium"):
        """
        Initialize the Anomaly Detector
        
        Args:
            sensitivity: Detection sensitivity level (low, medium, high)
        """
        self.sensitivity = sensitivity
        self.baselines = {}  # Store baseline per device
        self.history = defaultdict(list)  # Store historical data
        self.anomalies = []  # Store detected anomalies
        
        # Sensitivity thresholds
        self.thresholds = {
            "low": {"std_multiplier": 3.5, "min_samples": 50},
            "medium": {"std_multiplier": 2.5, "min_samples": 30},
            "high": {"std_multiplier": 1.5, "min_samples": 20}
        }
        
        self.current_threshold = self.thresholds[sensitivity]
        
    def update_baseline(self, device_ip: str, traffic_data: Dict):
        """
        Update the baseline for a device
        
        Args:
            device_ip: Device IP address
            traffic_data: Current traffic statistics
        """
        if device_ip not in self.history:
            self.history[device_ip] = []
        
        # Add timestamp to traffic data
        traffic_data['timestamp'] = time.time()
        self.history[device_ip].append(traffic_data)
        
        # Keep only last 24 hours of data
        cutoff_time = time.time() - (24 * 60 * 60)
        self.history[device_ip] = [
            data for data in self.history[device_ip] 
            if data.get('timestamp', 0) > cutoff_time
        ]
        
        # Rebuild baseline if we have enough samples
        if len(self.history[device_ip]) >= self.current_threshold['min_samples']:
            self._calculate_baseline(device_ip)
    
    def _calculate_baseline(self, device_ip: str):
        """Calculate statistical baseline for a device"""
        history = self.history[device_ip]
        
        if not history:
            return
        
        baseline = {
            'connections_per_minute': self._calculate_stats(history, 'connections_per_minute'),
            'bytes_sent': self._calculate_stats(history, 'bytes_sent'),
            'bytes_received': self._calculate_stats(history, 'bytes_received'),
            'unique_ports': self._calculate_stats(history, 'unique_ports'),
            'connection_count': self._calculate_stats(history, 'connection_count'),
            'updated_at': datetime.now().isoformat(),
            'sample_size': len(history)
        }
        
        self.baselines[device_ip] = baseline
    
    def _calculate_stats(self, history: List[Dict], field: str) -> Dict:
        """Calculate mean and standard deviation for a field"""
        values = [data.get(field, 0) for data in history if field in data]
        
        if not values:
            return {'mean': 0, 'std': 0, 'min': 0, 'max': 0}
        
        return {
            'mean': statistics.mean(values),
            'std': statistics.stdev(values) if len(values) > 1 else 0,
            'min': min(values),
            'max': max(values)
        }
    
    def detect_anomalies(self, device_ip: str, current_traffic: Dict) -> Dict:
        """
        Detect anomalies in current traffic compared to baseline
        
        Args:
            device_ip: Device IP address
            current_traffic: Current traffic statistics
            
        Returns:
            Anomaly detection results
        """
        result = {
            'device_ip': device_ip,
            'timestamp': datetime.now().isoformat(),
            'is_anomalous': False,
            'anomalies': [],
            'severity_score': 0,
            'baseline_available': device_ip in self.baselines
        }
        
        # If no baseline yet, can't detect anomalies
        if device_ip not in self.baselines:
            result['message'] = "Building baseline (need more data)"
            return result
        
        baseline = self.baselines[device_ip]
        anomalies_detected = []
        severity_score = 0
        
        # Check each metric
        metrics_to_check = [
            'connections_per_minute',
            'bytes_sent', 
            'bytes_received',
            'unique_ports',
            'connection_count'
        ]
        
        for metric in metrics_to_check:
            if metric in current_traffic and metric in baseline:
                anomaly = self._check_metric_anomaly(
                    metric,
                    current_traffic[metric],
                    baseline[metric]
                )
                if anomaly:
                    anomalies_detected.append(anomaly)
                    severity_score += anomaly['severity_score']
        
        # Specific pattern detection
        pattern_anomalies = self._detect_attack_patterns(device_ip, current_traffic)
        if pattern_anomalies:
            anomalies_detected.extend(pattern_anomalies)
            severity_score += sum(a['severity_score'] for a in pattern_anomalies)
        
        if anomalies_detected:
            result['is_anomalous'] = True
            result['anomalies'] = anomalies_detected
            result['severity_score'] = min(severity_score, 100)
            result['threat_level'] = self._calculate_threat_level(severity_score)
            
            # Store the anomaly
            self.anomalies.append(result)
        
        return result
    
    def _check_metric_anomaly(self, 
                              metric_name: str,
                              current_value: float,
                              baseline_stats: Dict) -> Optional[Dict]:
        """Check if a metric value is anomalous"""
        mean = baseline_stats['mean']
        std = baseline_stats['std']
        
        if std == 0:  # No variation in baseline
            if current_value > mean * 2:  # Significant increase
                return {
                    'type': 'statistical',
                    'metric': metric_name,
                    'current_value': current_value,
                    'expected_value': mean,
                    'deviation': 'high',
                    'severity_score': 30,
                    'description': f"{metric_name} is unusually high"
                }
            return None
        
        # Calculate z-score
        z_score = abs((current_value - mean) / std)
        threshold = self.current_threshold['std_multiplier']
        
        if z_score > threshold:
            return {
                'type': 'statistical',
                'metric': metric_name,
                'current_value': current_value,
                'expected_value': mean,
                'z_score': round(z_score, 2),
                'deviation': 'high' if current_value > mean else 'low',
                'severity_score': min(int(z_score * 10), 50),
                'description': f"{metric_name} deviates {z_score:.1f} standard deviations from normal"
            }
        
        return None
    
    def _detect_attack_patterns(self, device_ip: str, traffic: Dict) -> List[Dict]:
        """Detect specific attack patterns"""
        patterns = []
        
        # Port scanning detection
        if traffic.get('unique_ports', 0) > 50:
            patterns.append({
                'type': 'pattern',
                'pattern_name': 'port_scan',
                'severity_score': 40,
                'description': f"Potential port scan: {traffic['unique_ports']} unique ports contacted",
                'indicators': {
                    'unique_ports': traffic['unique_ports'],
                    'scan_rate': traffic.get('connections_per_minute', 0)
                }
            })
        
        # Data exfiltration detection
        bytes_sent = traffic.get('bytes_sent', 0)
        bytes_received = traffic.get('bytes_received', 0)
        
        if bytes_sent > 100_000_000 and bytes_sent > bytes_received * 10:  # 100MB+ upload, 10x ratio
            patterns.append({
                'type': 'pattern',
                'pattern_name': 'data_exfiltration',
                'severity_score': 50,
                'description': f"Unusual large data upload: {bytes_sent / 1_000_000:.1f} MB",
                'indicators': {
                    'bytes_sent': bytes_sent,
                    'bytes_received': bytes_received,
                    'ratio': bytes_sent / max(bytes_received, 1)
                }
            })
        
        # C2 Beaconing detection (regular intervals)
        if self._detect_beaconing_pattern(device_ip, traffic):
            patterns.append({
                'type': 'pattern',
                'pattern_name': 'c2_beaconing',
                'severity_score': 45,
                'description': "Regular connection pattern resembling C2 beaconing",
                'indicators': {
                    'pattern': 'regular_intervals',
                    'connection_frequency': traffic.get('connections_per_minute', 0)
                }
            })
        
        # Unusual time activity
        current_hour = datetime.now().hour
        if (current_hour < 6 or current_hour > 23) and traffic.get('connections_per_minute', 0) > 20:
            patterns.append({
                'type': 'pattern',
                'pattern_name': 'unusual_time',
                'severity_score': 25,
                'description': f"High activity during unusual hours ({current_hour}:00)",
                'indicators': {
                    'hour': current_hour,
                    'activity_level': traffic.get('connections_per_minute', 0)
                }
            })
        
        return patterns
    
    def _detect_beaconing_pattern(self, device_ip: str, traffic: Dict) -> bool:
        """Detect C2 beaconing patterns"""
        history = self.history.get(device_ip, [])
        
        if len(history) < 10:
            return False
        
        # Check last 10 connections for regular intervals
        recent = history[-10:]
        intervals = []
        
        for i in range(1, len(recent)):
            interval = recent[i]['timestamp'] - recent[i-1]['timestamp']
            intervals.append(interval)
        
        if not intervals:
            return False
        
        # If intervals are very consistent (low variance), it might be beaconing
        if len(intervals) > 3:
            avg_interval = statistics.mean(intervals)
            std_interval = statistics.stdev(intervals)
            
            # Coefficient of variation < 0.1 indicates very regular pattern
            if std_interval / avg_interval < 0.1 and avg_interval < 300:  # Every 5 minutes or less
                return True
        
        return False
    
    def _calculate_threat_level(self, severity_score: int) -> str:
        """Calculate threat level from severity score"""
        if severity_score >= 70:
            return "critical"
        elif severity_score >= 50:
            return "high"
        elif severity_score >= 30:
            return "medium"
        else:
            return "low"
    
    def get_recent_anomalies(self, hours: int = 1) -> List[Dict]:
        """Get anomalies from the last N hours"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        return [
            anomaly for anomaly in self.anomalies
            if datetime.fromisoformat(anomaly['timestamp']) > cutoff_time
        ]
    
    def get_device_baseline(self, device_ip: str) -> Optional[Dict]:
        """Get the baseline for a specific device"""
        return self.baselines.get(device_ip)
    
    def clear_history(self, device_ip: Optional[str] = None):
        """Clear history for a device or all devices"""
        if device_ip:
            self.history.pop(device_ip, None)
            self.baselines.pop(device_ip, None)
        else:
            self.history.clear()
            self.baselines.clear()
            self.anomalies.clear()


# Example usage
if __name__ == "__main__":
    detector = AnomalyDetector(sensitivity="medium")
    
    # Simulate building a baseline with normal traffic
    print("Building baseline with normal traffic...")
    device_ip = "192.168.1.100"
    
    for i in range(40):
        normal_traffic = {
            'connections_per_minute': 5 + (i % 3),
            'bytes_sent': 1000000 + (i * 10000),
            'bytes_received': 5000000 + (i * 50000),
            'unique_ports': 3,
            'connection_count': 5
        }
        detector.update_baseline(device_ip, normal_traffic)
    
    print(f"Baseline established with {len(detector.history[device_ip])} samples")
    
    # Simulate anomalous traffic
    print("\nTesting with anomalous traffic...")
    anomalous_traffic = {
        'connections_per_minute': 150,  # Much higher than normal
        'bytes_sent': 50000000,  # 50MB upload
        'bytes_received': 500000,  # Only 500KB download
        'unique_ports': 75,  # Port scan indicator
        'connection_count': 200
    }
    
    result = detector.detect_anomalies(device_ip, anomalous_traffic)
    
    print(json.dumps(result, indent=2))
    
    if result['is_anomalous']:
        print(f"\n⚠️  ANOMALY DETECTED!")
        print(f"Threat Level: {result['threat_level'].upper()}")
        print(f"Severity Score: {result['severity_score']}/100")
        print(f"\nAnomalies found: {len(result['anomalies'])}")
