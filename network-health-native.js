/**
 * Network Health Check Module (Node.js Native)
 * 
 * This module uses Node.js built-in modules to check network health
 * without relying on external system commands.
 */

const dns = require('dns').promises;
const net = require('net');
const http = require('http');
const https = require('https');

/**
 * Check if the default gateway is reachable by attempting to connect
 */
async function checkGateway() {
  return new Promise((resolve) => {
    // Try to connect to a well-known local IP (router's default)
    // Most routers use 192.168.1.1, 192.168.0.1, or 10.0.0.1
    const commonGateways = ['192.168.1.1', '192.168.0.1', '10.0.0.1', '192.168.1.254'];
    
    let resolved = false;
    let successCount = 0;
    let completedChecks = 0;
    
    const checkGatewayIP = (ip) => {
      const socket = new net.Socket();
      const timeout = 2000;
      
      socket.setTimeout(timeout);
      
      socket.on('connect', () => {
        console.log(`✓ Gateway reachable: ${ip}`);
        socket.destroy();
        if (!resolved) {
          resolved = true;
          resolve(true);
        }
      });
      
      socket.on('timeout', () => {
        socket.destroy();
        completedChecks++;
        if (completedChecks === commonGateways.length && !resolved) {
          console.error('✗ Gateway check failed: No gateway responded');
          resolve(false);
        }
      });
      
      socket.on('error', () => {
        completedChecks++;
        if (completedChecks === commonGateways.length && !resolved) {
          console.error('✗ Gateway check failed: No gateway responded');
          resolve(false);
        }
      });
      
      // Try to connect to port 80 (HTTP) or 443 (HTTPS) on the gateway
      socket.connect(80, ip);
    };
    
    // Check all common gateways in parallel
    commonGateways.forEach(checkGatewayIP);
    
    // Fallback timeout
    setTimeout(() => {
      if (!resolved) {
        resolved = true;
        console.error('✗ Gateway check timeout');
        resolve(false);
      }
    }, 3000);
  });
}

/**
 * Check if internet connection is working by connecting to a reliable server
 */
async function checkInternet() {
  return new Promise((resolve) => {
    const options = {
      hostname: '8.8.8.8',
      port: 53,
      timeout: 3000
    };
    
    const socket = new net.Socket();
    
    socket.setTimeout(options.timeout);
    
    socket.on('connect', () => {
      console.log('✓ Internet connected');
      socket.destroy();
      resolve(true);
    });
    
    socket.on('timeout', () => {
      console.error('✗ Internet check timeout');
      socket.destroy();
      resolve(false);
    });
    
    socket.on('error', (err) => {
      console.error('✗ Internet check failed:', err.message);
      resolve(false);
    });
    
    socket.connect(options.port, options.hostname);
  });
}

/**
 * Check if DNS resolution is working
 */
async function checkDNS() {
  try {
    // Try to resolve a reliable domain
    await dns.resolve4('google.com');
    console.log('✓ DNS working');
    return true;
  } catch (error) {
    console.error('✗ DNS check failed:', error.message);
    
    // Fallback: try another domain
    try {
      await dns.resolve4('cloudflare.com');
      console.log('✓ DNS working (via fallback)');
      return true;
    } catch (fallbackError) {
      return false;
    }
  }
}

/**
 * Alternative internet check using HTTPS request
 */
async function checkInternetHTTPS() {
  return new Promise((resolve) => {
    const options = {
      hostname: 'www.google.com',
      port: 443,
      path: '/',
      method: 'HEAD',
      timeout: 3000
    };
    
    const req = https.request(options, (res) => {
      console.log('✓ Internet connected (HTTPS check)');
      resolve(true);
    });
    
    req.on('timeout', () => {
      console.error('✗ Internet HTTPS check timeout');
      req.destroy();
      resolve(false);
    });
    
    req.on('error', (err) => {
      console.error('✗ Internet HTTPS check failed:', err.message);
      resolve(false);
    });
    
    req.end();
  });
}

/**
 * Run all health checks and return results
 */
async function runHealthChecks() {
  console.log('\n=== Running Network Health Checks ===\n');
  
  const startTime = Date.now();
  
  // Run checks in parallel for speed
  const [gateway, internet, dns] = await Promise.all([
    checkGateway(),
    checkInternet(),
    checkDNS()
  ]);
  
  const duration = Date.now() - startTime;
  
  const results = {
    gateway,
    internet,
    dns,
    timestamp: new Date().toISOString(),
    duration: `${duration}ms`
  };
  
  console.log('\n=== Health Check Results ===');
  console.log(JSON.stringify(results, null, 2));
  console.log('================================\n');
  
  return results;
}

/**
 * Express.js route handler for health checks
 */
function createHealthCheckRoute() {
  return async (req, res) => {
    try {
      const results = await runHealthChecks();
      
      const allHealthy = results.gateway && results.internet && results.dns;
      const statusCode = allHealthy ? 200 : 503;
      
      res.status(statusCode).json({
        status: allHealthy ? 'healthy' : 'unhealthy',
        checks: results
      });
    } catch (error) {
      console.error('Health check error:', error);
      res.status(500).json({
        status: 'error',
        message: error.message
      });
    }
  };
}

/**
 * Get individual check results for API endpoints
 */
const individualChecks = {
  gateway: async (req, res) => {
    try {
      const result = await checkGateway();
      res.json({ status: result, check: 'gateway' });
    } catch (error) {
      res.status(500).json({ status: false, error: error.message });
    }
  },
  
  internet: async (req, res) => {
    try {
      const result = await checkInternet();
      res.json({ status: result, check: 'internet' });
    } catch (error) {
      res.status(500).json({ status: false, error: error.message });
    }
  },
  
  dns: async (req, res) => {
    try {
      const result = await checkDNS();
      res.json({ status: result, check: 'dns' });
    } catch (error) {
      res.status(500).json({ status: false, error: error.message });
    }
  }
};

// Export functions
module.exports = {
  checkGateway,
  checkInternet,
  checkDNS,
  runHealthChecks,
  createHealthCheckRoute,
  individualChecks
};

// If run directly, execute health checks
if (require.main === module) {
  runHealthChecks()
    .then(results => {
      const allHealthy = results.gateway && results.internet && results.dns;
      process.exit(allHealthy ? 0 : 1);
    })
    .catch(error => {
      console.error('Fatal error:', error);
      process.exit(1);
    });
}
