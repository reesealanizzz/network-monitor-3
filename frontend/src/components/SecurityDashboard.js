// SecurityDashboard.js
// Complete React component for network security monitoring
// Copy this to: frontend/src/components/SecurityDashboard.js

import React, { useState, useEffect } from 'react';
import './SecurityDashboard.css';

function SecurityDashboard() {
  const [securityAnalysis, setSecurityAnalysis] = useState(null);
  const [anomalies, setAnomalies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [devices, setDevices] = useState([]);
  const [scanResults, setScanResults] = useState({});
  const [scanning, setScanning] = useState({});
  const [availableTools, setAvailableTools] = useState(null);

  useEffect(() => {
    fetchSecurityData();
    fetchDevices();
    fetchAvailableTools();

    // Refresh every 30 seconds
    const interval = setInterval(fetchSecurityData, 30000);

    return () => clearInterval(interval);
  }, []);

  const fetchSecurityData = async () => {
    try {
      // Fetch overall security analysis
      const analysisResponse = await fetch('http://localhost:5050/api/security/analyze');
      const analysisData = await analysisResponse.json();
      setSecurityAnalysis(analysisData);

      // Fetch recent anomalies
      const anomaliesResponse = await fetch('http://localhost:5050/api/security/anomalies?hours=24');
      const anomaliesData = await anomaliesResponse.json();
      setAnomalies(anomaliesData);

      setLastUpdate(new Date());
      setLoading(false);
      setError(null);
    } catch (err) {
      console.error('Error fetching security data:', err);
      setError('Failed to fetch security data. Is the backend running?');
      setLoading(false);
    }
  };

  const fetchDevices = async () => {
    try {
      const response = await fetch('http://localhost:5050/api/devices');
      const data = await response.json();
      setDevices(data);
    } catch (err) {
      console.error('Error fetching devices:', err);
    }
  };

  const fetchAvailableTools = async () => {
    try {
      const response = await fetch('http://localhost:5050/api/security/tools');
      const data = await response.json();
      setAvailableTools(data);
    } catch (err) {
      console.error('Error fetching tools:', err);
    }
  };

  const scanDevice = async (ip, scanLevel = 'quick') => {
    setScanning(prev => ({ ...prev, [ip]: true }));
    try {
      const response = await fetch(
        `http://localhost:5050/api/security/scan/${ip}?scan_level=${scanLevel}`,
        { method: 'POST' }
      );
      const data = await response.json();

      if (data.success) {
        setScanResults(prev => ({ ...prev, [ip]: data.scan_result }));
      }
    } catch (err) {
      console.error(`Error scanning ${ip}:`, err);
    } finally {
      setScanning(prev => ({ ...prev, [ip]: false }));
    }
  };

  const getThreatLevelColor = (level) => {
    const colors = {
      'low': '#10b981',
      'medium': '#f59e0b',
      'high': '#ef4444',
      'critical': '#dc2626',
      'none': '#10b981',
      'unknown': '#6b7280'
    };
    return colors[level?.toLowerCase()] || colors.unknown;
  };

  const getThreatLevelEmoji = (level) => {
    const emojis = {
      'low': '✅',
      'medium': '⚠️',
      'high': '🚨',
      'critical': '🔴',
      'none': '✅',
      'unknown': '❓'
    };
    return emojis[level?.toLowerCase()] || emojis.unknown;
  };

  if (loading) {
    return (
      <div className="security-dashboard">
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Analyzing network security...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="security-dashboard">
        <div className="error-container">
          <h2>⚠️ Error</h2>
          <p>{error}</p>
          <button onClick={fetchSecurityData} className="retry-button">
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="security-dashboard">
      <div className="dashboard-header">
        <h1>🛡️ Network Security Analysis</h1>
        {lastUpdate && (
          <div className="last-update">
            Last updated: {lastUpdate.toLocaleTimeString()}
          </div>
        )}
      </div>

      {/* Security Score Card */}
      <div className={`security-score-card threat-${securityAnalysis?.overall_threat_level}`}>
        <div className="score-container">
          <div className="score-badge">
            <div className="score-number">
              {securityAnalysis?.security_score || 0}
            </div>
            <div className="score-label">Security Score</div>
          </div>
          <div className="threat-info">
            <div className="threat-level">
              <span className="threat-emoji">
                {getThreatLevelEmoji(securityAnalysis?.overall_threat_level)}
              </span>
              <span className="threat-text">
                Threat Level: {(securityAnalysis?.overall_threat_level || 'Unknown').toUpperCase()}
              </span>
            </div>
            <div className="devices-analyzed">
              {securityAnalysis?.devices_analyzed || 0} devices analyzed
            </div>
          </div>
        </div>
      </div>

      {/* Executive Summary */}
      {securityAnalysis?.summary && (
        <div className="summary-card">
          <h3>📊 Executive Summary</h3>
          <p className="summary-text">{securityAnalysis.summary}</p>
        </div>
      )}

      <div className="dashboard-grid">
        {/* Key Findings */}
        {securityAnalysis?.key_findings?.length > 0 && (
          <div className="findings-card">
            <h3>🔍 Key Findings</h3>
            <ul className="findings-list">
              {securityAnalysis.key_findings.map((finding, idx) => (
                <li key={idx}>{finding}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Network Health */}
        {securityAnalysis?.network_health_assessment && (
          <div className="health-card">
            <h3>💚 Network Health</h3>
            <p>{securityAnalysis.network_health_assessment}</p>
          </div>
        )}
      </div>

      {/* Devices of Concern */}
      {securityAnalysis?.devices_of_concern?.length > 0 && (
        <div className="concern-section">
          <h3>⚠️ Devices Requiring Attention</h3>
          <div className="concern-grid">
            {securityAnalysis.devices_of_concern.map((device, idx) => (
              <div key={idx} className="device-concern-card">
                <div className="concern-header">
                  <span className="device-name">{device.device}</span>
                </div>
                <div className="concern-body">
                  <div className="concern-reason">
                    <strong>Issue:</strong> {device.reason}
                  </div>
                  <div className="concern-action">
                    <strong>Action:</strong> {device.recommended_action}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommendations */}
      {securityAnalysis?.recommendations?.length > 0 && (
        <div className="recommendations-card">
          <h3>💡 Security Recommendations</h3>
          <ol className="recommendations-list">
            {securityAnalysis.recommendations.map((rec, idx) => (
              <li key={idx}>{rec}</li>
            ))}
          </ol>
        </div>
      )}

      {/* Recent Anomalies */}
      <div className="anomalies-section">
        <h3>🚨 Recent Anomalies (Last 24 Hours)</h3>
        {anomalies.length === 0 ? (
          <div className="no-anomalies">
            <p>✅ No anomalies detected. Network appears normal.</p>
          </div>
        ) : (
          <div className="anomaly-list">
            {anomalies.slice(0, 10).map((anomaly, idx) => (
              <div 
                key={idx} 
                className={`anomaly-card threat-${anomaly.threat_level}`}
              >
                <div className="anomaly-header">
                  <div className="anomaly-device">
                    <span className="device-icon">🖥️</span>
                    <span className="device-ip">{anomaly.device_ip}</span>
                  </div>
                  <span className={`threat-badge threat-${anomaly.threat_level}`}>
                    {(anomaly.threat_level || 'unknown').toUpperCase()}
                  </span>
                </div>
                <div className="anomaly-details">
                  <div className="severity-score">
                    Severity: {anomaly.severity_score}/100
                  </div>
                  {anomaly.anomalies && anomaly.anomalies.length > 0 && (
                    <div className="anomaly-items">
                      {anomaly.anomalies.map((a, i) => (
                        <div key={i} className="anomaly-item">
                          <span className="anomaly-icon">⚠️</span>
                          <span className="anomaly-description">
                            {a.description}
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
                <div className="anomaly-footer">
                  <span className="anomaly-time">
                    {new Date(anomaly.timestamp).toLocaleString()}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Vulnerability Scanner */}
      <div className="vulnerability-scanner-section">
        <h3>🔍 Vulnerability Scanner</h3>

        {/* Tool Status */}
        {availableTools && (
          <div className="tools-status">
            <div className="tools-header">Available Security Tools:</div>
            <div className="tools-grid">
              <div className={`tool-badge ${availableTools.available_tools.nc ? 'available' : 'unavailable'}`}>
                {availableTools.available_tools.nc ? '✅' : '❌'} netcat
              </div>
              <div className={`tool-badge ${availableTools.available_tools.nmap ? 'available' : 'unavailable'}`}>
                {availableTools.available_tools.nmap ? '✅' : '❌'} nmap
              </div>
              <div className={`tool-badge ${availableTools.available_tools.hydra ? 'available' : 'unavailable'}`}>
                {availableTools.available_tools.hydra ? '✅' : '❌'} hydra
              </div>
              <div className={`tool-badge ${availableTools.available_tools.msfconsole ? 'available' : 'unavailable'}`}>
                {availableTools.available_tools.msfconsole ? '✅' : '❌'} metasploit
              </div>
            </div>
            {availableTools.recommendations && availableTools.recommendations.length > 0 && (
              <div className="install-recommendations">
                <p><strong>Install missing tools:</strong></p>
                {availableTools.recommendations.map((rec, idx) => (
                  <div key={idx} className="install-command">
                    <code>{rec}</code>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Device Scanner */}
        <div className="device-scanner">
          <h4>Scan Devices for Vulnerabilities</h4>
          <div className="devices-scan-grid">
            {devices.slice(0, 10).map((device) => (
              <div key={device.ip} className="device-scan-card">
                <div className="device-scan-header">
                  <div className="device-scan-name">
                    {device.hostname || device.ip}
                  </div>
                  <div className="device-scan-ip">{device.ip}</div>
                </div>

                <div className="scan-controls">
                  <button
                    onClick={() => scanDevice(device.ip, 'quick')}
                    disabled={scanning[device.ip]}
                    className="scan-button scan-quick"
                  >
                    {scanning[device.ip] ? '⏳ Scanning...' : '⚡ Quick Scan'}
                  </button>
                  <button
                    onClick={() => scanDevice(device.ip, 'standard')}
                    disabled={scanning[device.ip]}
                    className="scan-button scan-standard"
                  >
                    {scanning[device.ip] ? '⏳ Scanning...' : '🔎 Standard Scan'}
                  </button>
                  <button
                    onClick={() => scanDevice(device.ip, 'deep')}
                    disabled={scanning[device.ip]}
                    className="scan-button scan-deep"
                  >
                    {scanning[device.ip] ? '⏳ Scanning...' : '🎯 Deep Scan'}
                  </button>
                </div>

                {/* Scan Results */}
                {scanResults[device.ip] && (
                  <div className="scan-results">
                    <div className="scan-results-header">
                      <strong>Scan Results</strong>
                      <span className={`risk-badge risk-${Math.floor(scanResults[device.ip].risk_score / 25)}`}>
                        Risk: {scanResults[device.ip].risk_score}/100
                      </span>
                    </div>

                    {/* Open Ports */}
                    {scanResults[device.ip].open_ports?.length > 0 && (
                      <div className="open-ports-section">
                        <div className="section-title">
                          🔓 Open Ports ({scanResults[device.ip].open_ports.length})
                        </div>
                        <div className="ports-list">
                          {scanResults[device.ip].open_ports.slice(0, 8).map((port, idx) => (
                            <div key={idx} className="port-item">
                              <span className="port-number">{port.port}</span>
                              <span className="port-service">{port.service}</span>
                              <span className="port-status">{port.status}</span>
                            </div>
                          ))}
                          {scanResults[device.ip].open_ports.length > 8 && (
                            <div className="ports-more">
                              +{scanResults[device.ip].open_ports.length - 8} more
                            </div>
                          )}
                        </div>
                      </div>
                    )}

                    {/* Vulnerabilities */}
                    {scanResults[device.ip].vulnerabilities?.length > 0 && (
                      <div className="vulnerabilities-section">
                        <div className="section-title">
                          ⚠️ Vulnerabilities ({scanResults[device.ip].vulnerabilities.length})
                        </div>
                        <div className="vuln-list">
                          {scanResults[device.ip].vulnerabilities.map((vuln, idx) => (
                            <div key={idx} className={`vuln-item severity-${vuln.severity}`}>
                              <div className="vuln-header">
                                <span className="vuln-service">{vuln.service}:{vuln.port}</span>
                                <span className={`severity-badge ${vuln.severity}`}>
                                  {vuln.severity}
                                </span>
                              </div>
                              <div className="vuln-issue">{vuln.issue}</div>
                              <div className="vuln-recommendation">
                                💡 {vuln.recommendation}
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* No Vulnerabilities */}
                    {scanResults[device.ip].vulnerabilities?.length === 0 && (
                      <div className="no-vulnerabilities">
                        ✅ No known vulnerabilities detected
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Refresh Button */}
      <div className="dashboard-actions">
        <button onClick={fetchSecurityData} className="refresh-button">
          🔄 Refresh Analysis
        </button>
      </div>
    </div>
  );
}

export default SecurityDashboard;
