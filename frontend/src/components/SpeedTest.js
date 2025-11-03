import React, { useState } from 'react';
import './SpeedTest.css';

const SpeedTest = ({ speedTest, onRunTest }) => {
  const [testing, setTesting] = useState(false);

  const handleRunTest = async () => {
    setTesting(true);
    await onRunTest();
    setTesting(false);
  };

  return (
    <div className="speed-test">
      <h3>Internet Speed</h3>
      
      {speedTest ? (
        <div className="speed-results">
          <div className="speed-metric">
            <div className="speed-icon">↓</div>
            <div className="speed-label">Download</div>
            <div className="speed-value">{speedTest.download} <span className="unit">Mbps</span></div>
          </div>
          
          <div className="speed-metric">
            <div className="speed-icon">↑</div>
            <div className="speed-label">Upload</div>
            <div className="speed-value">{speedTest.upload} <span className="unit">Mbps</span></div>
          </div>
          
          <div className="speed-metric">
            <div className="speed-icon">⚡</div>
            <div className="speed-label">Ping</div>
            <div className="speed-value">{speedTest.ping} <span className="unit">ms</span></div>
          </div>
          
          <div className="speed-server">
            Server: {speedTest.server}
          </div>
        </div>
      ) : (
        <div className="no-speed-data">
          <p>No speed test data available</p>
        </div>
      )}
      
      <button 
        className="speed-test-button" 
        onClick={handleRunTest}
        disabled={testing}
      >
        {testing ? 'Testing...' : 'Run Speed Test'}
      </button>
    </div>
  );
};

export default SpeedTest;
