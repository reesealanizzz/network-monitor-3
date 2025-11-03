#!/usr/bin/env node

/**
 * Network Monitor Diagnostic Tool
 * 
 * Run this script to identify what's wrong with your network monitor
 * Usage: node diagnose.js
 */

const http = require('http');
const https = require('https');

console.log('🔍 Network Monitor Diagnostic Tool\n');
console.log('=' .repeat(50));

// Colors for terminal output
const colors = {
  reset: '\x1b[0m',
  red: '\x1b[31m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m'
};

function log(message, color = 'reset') {
  console.log(`${colors[color]}${message}${colors.reset}`);
}

// Test 1: Check if server is running
async function checkServerRunning() {
  log('\n1️⃣  Checking if server is running on port 3000...', 'blue');
  
  return new Promise((resolve) => {
    const req = http.get('http://localhost:3000', (res) => {
      log('   ✅ Server is running', 'green');
      resolve(true);
    });
    
    req.on('error', (err) => {
      log('   ❌ Server is NOT running', 'red');
      log(`   Error: ${err.message}`, 'red');
      log('\n   💡 Solution: Start your server with "npm start" or "node server.js"', 'yellow');
      resolve(false);
    });
    
    req.end();
  });
}

// Test 2: Check API endpoints
async function checkAPIEndpoint(endpoint, name) {
  log(`\n2️⃣  Checking ${name} endpoint: ${endpoint}...`, 'blue');
  
  return new Promise((resolve) => {
    const req = http.get(`http://localhost:3000${endpoint}`, (res) => {
      let data = '';
      
      res.on('data', chunk => {
        data += chunk;
      });
      
      res.on('end', () => {
        if (res.statusCode === 200 || res.statusCode === 503) {
          log(`   ✅ Endpoint exists (Status: ${res.statusCode})`, 'green');
          
          try {
            const json = JSON.parse(data);
            log(`   📄 Response: ${JSON.stringify(json, null, 2)}`, 'reset');
            
            // Check if health checks are working
            if (endpoint === '/api/health') {
              if (json.checks) {
                const allTrue = Object.values(json.checks).every(v => v === true);
                if (allTrue) {
                  log('   ✅ All health checks passing!', 'green');
                } else {
                  log('   ⚠️  Some health checks failing', 'yellow');
                  Object.entries(json.checks).forEach(([key, value]) => {
                    const icon = value ? '✅' : '❌';
                    log(`      ${icon} ${key}: ${value}`);
                  });
                }
              } else {
                log('   ⚠️  Response missing "checks" property', 'yellow');
                log('   💡 Solution: Update your API to return proper format', 'yellow');
              }
            }
            resolve(true);
          } catch (e) {
            log(`   ⚠️  Response is not valid JSON: ${data}`, 'yellow');
            resolve(false);
          }
        } else {
          log(`   ⚠️  Unexpected status code: ${res.statusCode}`, 'yellow');
          resolve(false);
        }
      });
    });
    
    req.on('error', (err) => {
      log(`   ❌ Endpoint not accessible`, 'red');
      log(`   Error: ${err.message}`, 'red');
      log('   💡 Solution: Check if the route is defined in your server', 'yellow');
      resolve(false);
    });
    
    req.end();
  });
}

// Test 3: Check if network operations work
async function checkNetworkOperations() {
  log('\n3️⃣  Testing basic network operations...', 'blue');
  
  const dns = require('dns').promises;
  const net = require('net');
  
  // Test DNS
  try {
    await dns.resolve4('google.com');
    log('   ✅ DNS resolution works', 'green');
  } catch (error) {
    log('   ❌ DNS resolution failed', 'red');
    log(`   Error: ${error.message}`, 'red');
  }
  
  // Test internet connectivity
  return new Promise((resolve) => {
    const socket = new net.Socket();
    socket.setTimeout(3000);
    
    socket.on('connect', () => {
      log('   ✅ Internet connectivity works', 'green');
      socket.destroy();
      resolve(true);
    });
    
    socket.on('timeout', () => {
      log('   ❌ Internet connectivity test timeout', 'red');
      socket.destroy();
      resolve(false);
    });
    
    socket.on('error', (err) => {
      log('   ❌ Internet connectivity failed', 'red');
      log(`   Error: ${err.message}`, 'red');
      resolve(false);
    });
    
    socket.connect(53, '8.8.8.8');
  });
}

// Test 4: Check frontend
async function checkFrontend() {
  log('\n4️⃣  Checking frontend...', 'blue');
  
  return new Promise((resolve) => {
    const req = http.get('http://localhost:3000', (res) => {
      let data = '';
      
      res.on('data', chunk => {
        data += chunk;
      });
      
      res.on('end', () => {
        if (data.includes('Network Monitor') || data.includes('network-monitor')) {
          log('   ✅ Frontend is loading', 'green');
        } else {
          log('   ⚠️  Frontend may not be loading correctly', 'yellow');
        }
        
        // Check for common issues
        if (data.includes('fetch') || data.includes('api')) {
          log('   ℹ️  Frontend appears to make API calls', 'reset');
        }
        
        resolve(true);
      });
    });
    
    req.on('error', (err) => {
      log('   ❌ Cannot load frontend', 'red');
      resolve(false);
    });
    
    req.end();
  });
}

// Main diagnostic function
async function runDiagnostics() {
  console.log('\nStarting diagnostics...\n');
  
  const serverRunning = await checkServerRunning();
  
  if (!serverRunning) {
    log('\n' + '='.repeat(50), 'reset');
    log('\n❌ DIAGNOSIS: Server is not running', 'red');
    log('\n💡 SOLUTION:', 'yellow');
    log('   1. Navigate to your project: cd ~/Desktop/network-monitor-3', 'yellow');
    log('   2. Start the server: npm start', 'yellow');
    log('   3. Run this diagnostic again\n', 'yellow');
    return;
  }
  
  await checkAPIEndpoint('/api/health', 'Health Check');
  await checkAPIEndpoint('/api/network/gateway', 'Gateway Check');
  await checkAPIEndpoint('/api/network/internet', 'Internet Check');
  await checkAPIEndpoint('/api/network/dns', 'DNS Check');
  
  await checkNetworkOperations();
  await checkFrontend();
  
  log('\n' + '='.repeat(50), 'reset');
  log('\n📋 SUMMARY', 'blue');
  log('\nIf you see ❌ marks above, here are the most common fixes:\n', 'reset');
  log('1. Missing API endpoints:', 'yellow');
  log('   → Use the provided network-health-native.js module', 'reset');
  log('   → Update your server.js with the example routes\n', 'reset');
  log('2. Health checks failing:', 'yellow');
  log('   → Replace your health check logic with the working version', 'reset');
  log('   → Make sure you\'re using Node.js native modules\n', 'reset');
  log('3. Frontend not updating:', 'yellow');
  log('   → Check browser console for errors (Cmd+Option+I)', 'reset');
  log('   → Verify API calls are using correct endpoints\n', 'reset');
  
  log('📄 For detailed fix instructions, see: COMPLETE-FIX-GUIDE.md\n', 'green');
}

// Run diagnostics
runDiagnostics()
  .then(() => {
    log('✅ Diagnostics complete!\n', 'green');
  })
  .catch((error) => {
    log(`\n❌ Diagnostic error: ${error.message}\n`, 'red');
    process.exit(1);
  });
