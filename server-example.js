/**
 * Network Monitor Server - Example Implementation
 * 
 * This shows how to integrate the health checks into your Express server
 */

const express = require('express');
const cors = require('cors');
const path = require('path');

// Import the health check module
// Replace './network-health-native' with the actual path to your health check file
const {
  checkGateway,
  checkInternet,
  checkDNS,
  runHealthChecks,
  individualChecks
} = require('./network-health-native');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.static('public')); // Serve your frontend from 'public' directory

// Health check endpoint - returns all checks
app.get('/api/health', async (req, res) => {
  try {
    const results = await runHealthChecks();
    
    const allHealthy = results.gateway && results.internet && results.dns;
    const statusCode = allHealthy ? 200 : 503;
    
    res.status(statusCode).json({
      status: allHealthy ? 'healthy' : 'unhealthy',
      checks: {
        gatewayReachable: results.gateway,
        internetConnected: results.internet,
        dnsWorking: results.dns
      },
      timestamp: results.timestamp,
      duration: results.duration
    });
  } catch (error) {
    console.error('Health check error:', error);
    res.status(500).json({
      status: 'error',
      message: error.message,
      checks: {
        gatewayReachable: false,
        internetConnected: false,
        dnsWorking: false
      }
    });
  }
});

// Individual check endpoints
app.get('/api/network/gateway', async (req, res) => {
  try {
    const result = await checkGateway();
    res.json({ 
      status: result ? 'reachable' : 'unreachable',
      success: result 
    });
  } catch (error) {
    res.status(500).json({ 
      status: 'error',
      success: false,
      error: error.message 
    });
  }
});

app.get('/api/network/internet', async (req, res) => {
  try {
    const result = await checkInternet();
    res.json({ 
      status: result ? 'connected' : 'disconnected',
      success: result 
    });
  } catch (error) {
    res.status(500).json({ 
      status: 'error',
      success: false,
      error: error.message 
    });
  }
});

app.get('/api/network/dns', async (req, res) => {
  try {
    const result = await checkDNS();
    res.json({ 
      status: result ? 'working' : 'not working',
      success: result 
    });
  } catch (error) {
    res.status(500).json({ 
      status: 'error',
      success: false,
      error: error.message 
    });
  }
});

// Status endpoint (for monitoring)
app.get('/api/status', (req, res) => {
  res.json({
    status: 'running',
    uptime: process.uptime(),
    timestamp: new Date().toISOString()
  });
});

// Catch-all route for SPA (if you have a frontend app)
app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

// Error handling middleware
app.use((err, req, res, next) => {
  console.error('Server error:', err);
  res.status(500).json({
    status: 'error',
    message: err.message
  });
});

// Start server
app.listen(PORT, () => {
  console.log(`\n🚀 Network Monitor Server running on http://localhost:${PORT}`);
  console.log(`\nAPI Endpoints:`);
  console.log(`  GET /api/health         - All health checks`);
  console.log(`  GET /api/network/gateway  - Gateway check`);
  console.log(`  GET /api/network/internet - Internet check`);
  console.log(`  GET /api/network/dns      - DNS check`);
  console.log(`  GET /api/status         - Server status`);
  console.log(`\nPress Ctrl+C to stop\n`);
  
  // Run initial health check
  runHealthChecks()
    .then(results => {
      console.log('Initial health check completed');
    })
    .catch(error => {
      console.error('Initial health check failed:', error);
    });
});

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('\n👋 Shutting down gracefully...');
  process.exit(0);
});

process.on('SIGINT', () => {
  console.log('\n👋 Shutting down gracefully...');
  process.exit(0);
});

module.exports = app;
