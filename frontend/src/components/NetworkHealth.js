import React from 'react';
import './NetworkHealth.css';

const NetworkHealth = ({ health }) => {
  const getStatusIcon = (status) => {
    return status ? '✅' : '❌';
  };

  const getOverallHealth = () => {
    if (!health || Object.keys(health).length === 0) return 'unknown';
    
    const checks = [
      health.gateway_reachable,
      health.internet_reachable,
      health.dns_working
    ];
    
    const passedChecks = checks.filter(c => c).length;
    
    if (passedChecks === 3) return 'excellent';
    if (passedChecks === 2) return 'good';
    if (passedChecks === 1) return 'poor';
    return 'critical';
  };

  const overallHealth = getOverallHealth();

  return (
    <div className={`network-health health-${overallHealth}`}>
      <div className="health-header">
        <h2>Network Health</h2>
        <div className={`health-status ${overallHealth}`}>
          {overallHealth.charAt(0).toUpperCase() + overallHealth.slice(1)}
        </div>
      </div>
      
      <div className="health-metrics">
        <div className="health-metric">
          <span className="metric-icon">{getStatusIcon(health.gateway_reachable)}</span>
          <span className="metric-label">Gateway Reachable</span>
        </div>
        
        <div className="health-metric">
          <span className="metric-icon">{getStatusIcon(health.internet_reachable)}</span>
          <span className="metric-label">Internet Connected</span>
        </div>
        
        <div className="health-metric">
          <span className="metric-icon">{getStatusIcon(health.dns_working)}</span>
          <span className="metric-label">DNS Working</span>
        </div>
        
        <div className="health-metric">
          <span className="metric-icon">📊</span>
          <span className="metric-label">Latency</span>
          <span className="metric-value">{health.latency_ms || 0} ms</span>
        </div>
        
        <div className="health-metric">
          <span className="metric-icon">📉</span>
          <span className="metric-label">Packet Loss</span>
          <span className="metric-value">{health.packet_loss || 0}%</span>
        </div>
      </div>
    </div>
  );
};

export default NetworkHealth;
