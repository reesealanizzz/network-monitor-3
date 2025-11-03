import React from 'react';
import './NetworkMap.css';

const NetworkMap = ({ devices }) => {
  const router = devices.find(d => 
    d.hostname.toLowerCase().includes('router') || 
    d.hostname.toLowerCase().includes('gateway')
  );
  
  const otherDevices = devices.filter(d => d !== router);

  return (
    <div className="network-map">
      <svg width="100%" height="400" viewBox="0 0 800 400">
        {/* Internet Cloud */}
        <g transform="translate(400, 50)">
          <circle cx="0" cy="0" r="30" fill="#4A90E2" opacity="0.2" />
          <text x="0" y="5" textAnchor="middle" fontSize="24">☁️</text>
          <text x="0" y="50" textAnchor="middle" fontSize="12" fill="#888">Internet</text>
        </g>

        {/* Connection line to router */}
        <line x1="400" y1="80" x2="400" y2="150" stroke="#4A90E2" strokeWidth="2" strokeDasharray="5,5" />

        {/* Router */}
        <g transform="translate(400, 180)">
          <circle cx="0" cy="0" r="40" fill="#E94E77" opacity="0.2" />
          <text x="0" y="10" textAnchor="middle" fontSize="32">🌐</text>
          <text x="0" y="60" textAnchor="middle" fontSize="14" fontWeight="bold" fill="#E94E77">
            {router ? router.hostname : 'Router'}
          </text>
        </g>

        {/* Connected Devices */}
        {otherDevices.map((device, index) => {
          const angle = (index / otherDevices.length) * 2 * Math.PI - Math.PI / 2;
          const radius = 150;
          const x = 400 + Math.cos(angle) * radius;
          const y = 180 + Math.sin(angle) * radius;

          const getIcon = (d) => {
            const vendor = (d.vendor || '').toLowerCase();
            const hostname = (d.hostname || '').toLowerCase();
            
            if (vendor.includes('apple') || hostname.includes('iphone') || hostname.includes('mac')) return '📱';
            if (hostname.includes('tv')) return '📺';
            if (hostname.includes('pc') || hostname.includes('laptop')) return '💻';
            if (d.vendor === 'This Computer') return '💻';
            return '🔌';
          };

          return (
            <g key={device.ip}>
              {/* Connection line */}
              <line 
                x1="400" 
                y1="180" 
                x2={x} 
                y2={y} 
                stroke="#4A90E2" 
                strokeWidth="1.5" 
                opacity="0.4"
              />
              
              {/* Device */}
              <g transform={`translate(${x}, ${y})`}>
                <circle cx="0" cy="0" r="25" fill="#7ED321" opacity="0.2" />
                <text x="0" y="8" textAnchor="middle" fontSize="20">{getIcon(device)}</text>
                <text 
                  x="0" 
                  y="45" 
                  textAnchor="middle" 
                  fontSize="10" 
                  fill="#666"
                  style={{ maxWidth: '80px' }}
                >
                  {device.hostname.length > 12 ? device.hostname.substring(0, 12) + '...' : device.hostname}
                </text>
              </g>
            </g>
          );
        })}
      </svg>
    </div>
  );
};

export default NetworkMap;
