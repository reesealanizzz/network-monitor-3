import React, { useState, useEffect } from 'react';
import io from 'socket.io-client';
import DeviceCard from './components/DeviceCard';
import NetworkMap from './components/NetworkMap';
import BandwidthChart from './components/BandwidthChart';
import SpeedTest from './components/SpeedTest';
import NetworkHealth from './components/NetworkHealth';
import SecurityDashboard from './components/SecurityDashboard';
import './App.css';

function App() {
  const [devices, setDevices] = useState([]);
  const [bandwidth, setBandwidth] = useState({});
  const [speedTest, setSpeedTest] = useState(null);
  const [networkHealth, setNetworkHealth] = useState({});
  const [connected, setConnected] = useState(false);
  const [socket, setSocket] = useState(null);
  const [activeTab, setActiveTab] = useState('monitor');

  useEffect(() => {
    // Connect to WebSocket
    const newSocket = io('http://localhost:5050');
    
    newSocket.on('connect', () => {
      console.log('Connected to server');
      setConnected(true);
    });

    newSocket.on('disconnect', () => {
      console.log('Disconnected from server');
      setConnected(false);
    });

    newSocket.on('network_update', (data) => {
      console.log('Received network update:', data);
      setDevices(data.devices || []);
      setBandwidth(data.bandwidth || {});
      setNetworkHealth(data.network_health || {});
      if (data.speed_test && Object.keys(data.speed_test).length > 0) {
        setSpeedTest(data.speed_test);
      }
    });

    setSocket(newSocket);

    // Cleanup on unmount
    return () => {
      newSocket.close();
    };
  }, []);

  const runSpeedTest = async () => {
    try {
      const response = await fetch('http://localhost:5050/api/speed-test');
      const data = await response.json();
      setSpeedTest(data);
    } catch (error) {
      console.error('Speed test failed:', error);
    }
  };

  const activeDevices = devices.filter(d => d.status === 'active');

  return (
    <div className="App">
      <header className="header">
        <h1>🌐 Network Monitor</h1>
        <nav className="tab-navigation">
          <button
            className={`tab-button ${activeTab === 'monitor' ? 'active' : ''}`}
            onClick={() => setActiveTab('monitor')}
          >
            📊 Monitor
          </button>
          <button
            className={`tab-button ${activeTab === 'security' ? 'active' : ''}`}
            onClick={() => setActiveTab('security')}
          >
            🛡️ Security
          </button>
        </nav>
        <div className="connection-status">
          <span className={`status-dot ${connected ? 'connected' : 'disconnected'}`}></span>
          {connected ? 'Connected' : 'Disconnected'}
        </div>
      </header>

      <div className="dashboard">
        {activeTab === 'monitor' && (
          <>
            {/* Network Health Section */}
            <div className="section full-width">
              <NetworkHealth health={networkHealth} />
            </div>

            {/* Speed Test Section */}
            <div className="section">
              <SpeedTest speedTest={speedTest} onRunTest={runSpeedTest} />
            </div>

            {/* Device Count */}
            <div className="section stats-card">
              <h3>Active Devices</h3>
              <div className="stat-value">{activeDevices.length}</div>
            </div>

            {/* Network Map */}
            <div className="section full-width">
              <h2>Network Topology</h2>
              <NetworkMap devices={devices} />
            </div>

            {/* Bandwidth Chart */}
            <div className="section full-width">
              <h2>Bandwidth Usage</h2>
              <BandwidthChart devices={devices} bandwidth={bandwidth} />
            </div>

            {/* Device List */}
            <div className="section full-width">
              <h2>Connected Devices ({activeDevices.length})</h2>
              <div className="device-grid">
                {activeDevices.map((device, index) => (
                  <DeviceCard
                    key={device.ip}
                    device={device}
                    bandwidth={bandwidth[device.ip] || {}}
                  />
                ))}
              </div>
            </div>
          </>
        )}

        {activeTab === 'security' && (
          <SecurityDashboard />
        )}
      </div>
    </div>
  );
}

export default App;
