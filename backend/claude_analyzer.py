"""
Claude Network Anomaly Analyzer
Integrates Anthropic's Claude API for intelligent network threat detection
"""

import anthropic
import json
from datetime import datetime
from typing import Dict, List, Optional

class ClaudeNetworkAnalyzer:
    def __init__(self, api_key: str):
        """
        Initialize the Claude Network Analyzer
        
        Args:
            api_key: Anthropic API key
        """
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-sonnet-4-20250514"
        
    def analyze_traffic_pattern(self, 
                                device_data: Dict,
                                traffic_stats: Dict,
                                baseline: Optional[Dict] = None) -> Dict:
        """
        Analyze traffic pattern for a specific device
        
        Args:
            device_data: Device information (IP, MAC, hostname, vendor)
            traffic_stats: Current traffic statistics
            baseline: Historical baseline for comparison
            
        Returns:
            Analysis results with threat assessment
        """
        
        prompt = self._build_analysis_prompt(device_data, traffic_stats, baseline)
        
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            response_text = message.content[0].text
            
            # Parse JSON response
            analysis = json.loads(response_text)
            
            # Add metadata
            analysis['timestamp'] = datetime.now().isoformat()
            analysis['device_ip'] = device_data.get('ip')
            analysis['device_name'] = device_data.get('hostname', 'Unknown')
            
            return analysis
            
        except Exception as e:
            return {
                'error': str(e),
                'timestamp': datetime.now().isoformat(),
                'device_ip': device_data.get('ip')
            }
    
    def analyze_network_overview(self,
                                 devices: List[Dict],
                                 network_health: Dict,
                                 recent_anomalies: List[Dict]) -> Dict:
        """
        Analyze overall network security posture
        
        Args:
            devices: List of all connected devices
            network_health: Network health metrics
            recent_anomalies: List of recent detected anomalies
            
        Returns:
            Overall network security assessment
        """
        
        prompt = f"""
Analyze this network security overview and provide a comprehensive assessment.

**Network Status:**
- Total Devices: {len(devices)}
- Gateway Reachable: {network_health.get('gateway', False)}
- Internet Connected: {network_health.get('internet', False)}
- DNS Working: {network_health.get('dns', False)}

**Connected Devices:**
{json.dumps(devices, indent=2)}

**Recent Anomalies (Last Hour):**
{json.dumps(recent_anomalies, indent=2) if recent_anomalies else "None detected"}

Provide a security assessment in JSON format:
{{
  "overall_threat_level": "low|medium|high|critical",
  "security_score": 0-100,
  "key_findings": ["finding1", "finding2", ...],
  "devices_of_concern": [
    {{
      "device": "device_identifier",
      "reason": "explanation",
      "recommended_action": "what to do"
    }}
  ],
  "network_health_assessment": "brief assessment",
  "recommendations": ["rec1", "rec2", ...],
  "summary": "brief executive summary"
}}

IMPORTANT: Respond ONLY with valid JSON. Do not include any text outside the JSON structure.
"""
        
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            response_text = message.content[0].text
            # Strip markdown code blocks if present
            response_text = response_text.replace('```json\n', '').replace('```\n', '').replace('```', '').strip()
            
            assessment = json.loads(response_text)
            assessment['timestamp'] = datetime.now().isoformat()
            assessment['devices_analyzed'] = len(devices)
            
            return assessment
            
        except Exception as e:
            return {
                'error': str(e),
                'timestamp': datetime.now().isoformat(),
                'overall_threat_level': 'unknown'
            }
    
    def explain_anomaly(self, anomaly_data: Dict) -> str:
        """
        Generate a human-readable explanation of an anomaly
        
        Args:
            anomaly_data: Detected anomaly information
            
        Returns:
            Plain English explanation
        """
        
        prompt = f"""
Explain this network anomaly in simple terms for a non-technical user:

{json.dumps(anomaly_data, indent=2)}

Provide:
1. What happened (in plain English)
2. Why it might be concerning
3. What the user should do about it
4. Whether it's likely a false alarm or real threat

Keep it concise but informative.
"""
        
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=800,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            return message.content[0].text
            
        except Exception as e:
            return f"Error generating explanation: {str(e)}"
    
    def _build_analysis_prompt(self, 
                               device_data: Dict, 
                               traffic_stats: Dict,
                               baseline: Optional[Dict]) -> str:
        """Build the analysis prompt for Claude"""
        
        baseline_text = ""
        if baseline:
            baseline_text = f"""
**Historical Baseline (Normal Behavior):**
{json.dumps(baseline, indent=2)}
"""
        
        prompt = f"""
Analyze this network device's traffic pattern for security anomalies.

**Device Information:**
- IP Address: {device_data.get('ip', 'Unknown')}
- MAC Address: {device_data.get('mac', 'Unknown')}
- Hostname: {device_data.get('hostname', 'Unknown')}
- Vendor: {device_data.get('vendor', 'Unknown')}

**Current Traffic Statistics:**
{json.dumps(traffic_stats, indent=2)}

{baseline_text}

**Analyze for these threat indicators:**
1. Port scanning behavior
2. Unusual data volumes (potential exfiltration)
3. Suspicious connection patterns
4. Protocol anomalies
5. Time-based behavioral changes
6. Known malicious patterns

**Respond in JSON format:**
{{
  "is_anomalous": true/false,
  "threat_level": "none|low|medium|high|critical",
  "confidence": 0-100,
  "anomaly_type": "port_scan|data_exfiltration|c2_communication|lateral_movement|normal|other",
  "indicators": [
    {{
      "indicator": "specific finding",
      "severity": "low|medium|high",
      "explanation": "why this is concerning"
    }}
  ],
  "recommended_actions": ["action1", "action2"],
  "explanation": "brief summary of findings",
  "baseline_deviation": "how it differs from normal if baseline provided"
}}

IMPORTANT: Respond ONLY with valid JSON. Do not include any text outside the JSON structure.
"""
        
        return prompt


# Example usage
if __name__ == "__main__":
    # This would be replaced with actual API key from environment
    # analyzer = ClaudeNetworkAnalyzer(api_key="your_api_key_here")
    
    # Example device data
    example_device = {
        "ip": "192.168.1.105",
        "mac": "AA:BB:CC:DD:EE:FF",
        "hostname": "unknown-device",
        "vendor": "Unknown Manufacturer"
    }
    
    # Example traffic stats
    example_traffic = {
        "connections_per_minute": 150,
        "unique_ports_contacted": 45,
        "bytes_sent": 50000000,
        "bytes_received": 500000,
        "protocols": ["TCP", "UDP", "HTTP"],
        "destination_ips": ["8.8.8.8", "1.1.1.1", "various"],
        "connection_duration_avg": 0.5,
        "time_of_activity": "02:30 AM"
    }
    
    # Example baseline
    example_baseline = {
        "avg_connections_per_minute": 5,
        "typical_ports": [80, 443],
        "avg_bytes_sent": 1000000,
        "typical_protocols": ["HTTP", "HTTPS"]
    }
    
    print("Example Claude Network Analyzer initialized")
    print("\nThis module provides:")
    print("- Real-time traffic analysis")
    print("- Baseline comparison")
    print("- Natural language threat explanations")
    print("- Actionable security recommendations")
