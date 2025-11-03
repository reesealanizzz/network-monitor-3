import React, { useState } from 'react';
import './DeviceCard.css';

const DeviceCard = ({ device, bandwidth }) => {
  const [isScanning, setIsScanning] = useState(false);
  const [scanResults, setScanResults] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [customLabel, setCustomLabel] = useState('');
  const [showScanDetails, setShowScanDetails] = useState(false);
  const getDeviceIcon = (vendor, hostname) => {
    const vendorLower = (vendor || '').toLowerCase();
    const hostnameLower = (hostname || '').toLowerCase();
    
    if (vendorLower.includes('apple') || hostnameLower.includes('iphone') || hostnameLower.includes('ipad') || hostnameLower.includes('mac')) {
      return '📱';
    } else if (vendorLower.includes('samsung') || vendorLower.includes('google')) {
      return '📱';
    } else if (hostnameLower.includes('router') || hostnameLower.includes('gateway')) {
      return '🌐';
    } else if (hostnameLower.includes('tv') || vendorLower.includes('roku') || vendorLower.includes('chromecast')) {
      return '📺';
    } else if (hostnameLower.includes('pc') || hostnameLower.includes('desktop') || hostnameLower.includes('laptop')) {
      return '💻';
    } else if (vendorLower.includes('nest') || vendorLower.includes('ring') || vendorLower.includes('smart')) {
      return '🏠';
    } else if (device.vendor === 'This Computer') {
      return '💻';
    }
    return '🔌';
  };

  const formatBytes = (bytes) => {
    if (bytes === 0) return '0 KB/s';
    const k = 1024;
    const sizes = ['B/s', 'KB/s', 'MB/s', 'GB/s'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  const handleDeepScan = async () => {
    setIsScanning(true);
    try {
      const response = await fetch(`http://localhost:5050/api/devices/${device.ip}/deep-scan`, {
        method: 'POST'
      });
      const data = await response.json();
      setScanResults(data);
      setShowScanDetails(true);
    } catch (error) {
      console.error('Deep scan failed:', error);
      alert('Deep scan failed. Please try again.');
    } finally {
      setIsScanning(false);
    }
  };

  const handleSaveLabel = async () => {
    try {
      await fetch(`http://localhost:5050/api/devices/${device.ip}/label`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ label: customLabel })
      });
      setIsEditing(false);
    } catch (error) {
      console.error('Failed to save label:', error);
      alert('Failed to save label. Please try again.');
    }
  };

  const getDeviceTypeBadge = (type, confidence) => {
    const typeLabels = {
      'router': '🌐 Router',
      'web-server': '🖥️ Web Server',
      'database-server': '💾 Database',
      'file-server': '📁 File Server',
      'smart-tv': '📺 Smart TV',
      'mobile': '📱 Mobile',
      'apple-device': ' Apple',
      'computer': '💻 Computer',
      'iot-device': '🏠 IoT Device',
      'gaming-console': '🎮 Gaming',
      'printer': '🖨️ Printer',
      'host-computer': '🖥️ Host',
      'unknown': '🔌 Unknown'
    };

    const label = typeLabels[type] || '🔌 Device';
    const confidenceColor = confidence >= 80 ? '#10b981' : confidence >= 60 ? '#f59e0b' : '#ef4444';

    return { label, confidenceColor };
  };

  return (
    <div className="device-card">
      <div className="device-card-header">
        <div className="device-icon">{getDeviceIcon(device.vendor, device.hostname)}</div>

        <div className="device-header-info">
          <div className="hostname-row">
            <h3 className="device-hostname">{device.hostname}</h3>
            <div className={`status-indicator ${device.status}`}></div>
          </div>

          {/* Device Type Badge with Confidence */}
          {scanResults && scanResults.device_type && (
            <div className="device-type-badge" style={{
              borderColor: getDeviceTypeBadge(scanResults.device_type.type, scanResults.device_type.confidence).confidenceColor
            }}>
              <span className="badge-label">
                {getDeviceTypeBadge(scanResults.device_type.type, scanResults.device_type.confidence).label}
              </span>
              <span className="badge-confidence" style={{
                color: getDeviceTypeBadge(scanResults.device_type.type, scanResults.device_type.confidence).confidenceColor
              }}>
                {scanResults.device_type.confidence}%
              </span>
            </div>
          )}

          {/* Custom Label Section */}
          {isEditing ? (
            <div className="label-edit-section">
              <input
                type="text"
                value={customLabel}
                onChange={(e) => setCustomLabel(e.target.value)}
                placeholder="Enter device label..."
                className="label-input"
              />
              <button onClick={handleSaveLabel} className="btn-save">💾 Save</button>
              <button onClick={() => setIsEditing(false)} className="btn-cancel">❌</button>
            </div>
          ) : (
            <div className="label-display-section">
              {customLabel && <div className="custom-label">🏷️ {customLabel}</div>}
            </div>
          )}
        </div>
      </div>

      <div className="device-info">
        <div className="device-details">
          <div className="detail-row">
            <span className="label">IP:</span>
            <span className="value">{device.ip}</span>
          </div>
          <div className="detail-row">
            <span className="label">MAC:</span>
            <span className="value">{device.mac}</span>
          </div>
          <div className="detail-row">
            <span className="label">Vendor:</span>
            <span className="value">{device.vendor}</span>
          </div>
        </div>

        {bandwidth && (bandwidth.download || bandwidth.upload) ? (
          <div className="bandwidth-info">
            <div className="bandwidth-row">
              <span className="bandwidth-label">↓ Download:</span>
              <span className="bandwidth-value">{formatBytes(bandwidth.download * 1024)}</span>
            </div>
            <div className="bandwidth-row">
              <span className="bandwidth-label">↑ Upload:</span>
              <span className="bandwidth-value">{formatBytes(bandwidth.upload * 1024)}</span>
            </div>
          </div>
        ) : null}

        {/* Open Ports Display */}
        {scanResults && scanResults.open_ports && scanResults.open_ports.length > 0 && (
          <div className="open-ports-section">
            <h4 className="section-title">🔌 Open Ports ({scanResults.open_ports.length})</h4>
            <div className="ports-grid">
              {scanResults.open_ports.slice(0, 6).map((port) => (
                <div key={port.port} className="port-badge">
                  <span className="port-number">{port.port}</span>
                  <span className="port-service">{port.service}</span>
                </div>
              ))}
              {scanResults.open_ports.length > 6 && (
                <div className="port-badge more-ports">
                  +{scanResults.open_ports.length - 6} more
                </div>
              )}
            </div>
          </div>
        )}

        {/* Deep Scan Details */}
        {showScanDetails && scanResults && (
          <div className="scan-details">
            <div className="scan-header">
              <h4>🔍 Deep Scan Results</h4>
              <button onClick={() => setShowScanDetails(false)} className="btn-close-details">✕</button>
            </div>

            {scanResults.latency && (
              <div className="scan-metric">
                <span className="metric-label">Latency:</span>
                <span className="metric-value">
                  {scanResults.latency.avg.toFixed(2)} ms (±{scanResults.latency.stddev.toFixed(2)})
                </span>
              </div>
            )}

            {scanResults.packet_loss !== null && (
              <div className="scan-metric">
                <span className="metric-label">Packet Loss:</span>
                <span className="metric-value">{scanResults.packet_loss}%</span>
              </div>
            )}

            {scanResults.open_ports && scanResults.open_ports.length > 6 && (
              <div className="all-ports">
                <h5>All Open Ports:</h5>
                <div className="ports-list">
                  {scanResults.open_ports.map((port) => (
                    <div key={port.port} className="port-item">
                      {port.port} - {port.service}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Action Buttons */}
      <div className="device-actions">
        <button
          onClick={handleDeepScan}
          disabled={isScanning}
          className="btn-deep-scan"
        >
          {isScanning ? '🔄 Scanning...' : '🔍 Deep Scan'}
        </button>
        <button
          onClick={() => setIsEditing(!isEditing)}
          className="btn-edit-label"
        >
          ✏️ Edit Label
        </button>
      </div>
    </div>
  );
};

export default DeviceCard;
