import React from 'react';
import './BandwidthChart.css';

const BandwidthChart = ({ devices, bandwidth }) => {
  const getTopDevices = () => {
    const deviceData = devices.map(device => ({
      ...device,
      bandwidth: bandwidth[device.ip] || { download: 0, upload: 0 },
      total: (bandwidth[device.ip]?.download || 0) + (bandwidth[device.ip]?.upload || 0)
    }));

    return deviceData
      .sort((a, b) => b.total - a.total)
      .slice(0, 5);
  };

  const topDevices = getTopDevices();
  const maxBandwidth = Math.max(...topDevices.map(d => d.total), 1);

  return (
    <div className="bandwidth-chart">
      {topDevices.length === 0 ? (
        <div className="no-data">No bandwidth data available</div>
      ) : (
        topDevices.map((device, index) => {
          const downloadPercent = (device.bandwidth.download / maxBandwidth) * 100;
          const uploadPercent = (device.bandwidth.upload / maxBandwidth) * 100;

          return (
            <div key={device.ip} className="bandwidth-bar-container">
              <div className="device-label">
                <span className="device-name">{device.hostname}</span>
                <span className="device-ip">{device.ip}</span>
              </div>
              <div className="bandwidth-bars">
                <div className="bar-row">
                  <span className="bar-label">↓</span>
                  <div className="bar-track">
                    <div 
                      className="bar-fill download" 
                      style={{ width: `${downloadPercent}%` }}
                    ></div>
                  </div>
                  <span className="bar-value">{device.bandwidth.download.toFixed(1)} KB/s</span>
                </div>
                <div className="bar-row">
                  <span className="bar-label">↑</span>
                  <div className="bar-track">
                    <div 
                      className="bar-fill upload" 
                      style={{ width: `${uploadPercent}%` }}
                    ></div>
                  </div>
                  <span className="bar-value">{device.bandwidth.upload.toFixed(1)} KB/s</span>
                </div>
              </div>
            </div>
          );
        })
      )}
    </div>
  );
};

export default BandwidthChart;
