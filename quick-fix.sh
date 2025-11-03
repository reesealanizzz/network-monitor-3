#!/bin/bash

# Network Monitor Quick Fix Script
# This script will help you quickly fix your network monitor

echo "🔧 Network Monitor Quick Fix"
echo "============================="
echo ""

# Check if we're in the right directory
if [ ! -f "package.json" ]; then
    echo "❌ Error: Not in a Node.js project directory"
    echo "💡 Please run this from your network-monitor-3 directory:"
    echo "   cd ~/Desktop/network-monitor-3"
    echo "   bash /path/to/quick-fix.sh"
    exit 1
fi

echo "✅ Found package.json"
echo ""

# Backup existing files
echo "📦 Creating backup..."
if [ -f "server.js" ]; then
    cp server.js server.js.backup.$(date +%s)
    echo "✅ Backed up server.js"
fi

if [ -f "network-health.js" ]; then
    cp network-health.js network-health.js.backup.$(date +%s)
    echo "✅ Backed up network-health.js"
fi

echo ""

# Copy the fix files
SCRIPT_DIR="$(dirname "$0")"

if [ -f "$SCRIPT_DIR/network-health-native.js" ]; then
    cp "$SCRIPT_DIR/network-health-native.js" ./network-health.js
    echo "✅ Installed network-health.js"
else
    echo "❌ Cannot find network-health-native.js"
    echo "💡 Please ensure all fix files are in the same directory"
    exit 1
fi

echo ""
echo "📋 Next Steps:"
echo ""
echo "1. Update your server.js to use the new health check module:"
echo "   const { runHealthChecks } = require('./network-health');"
echo ""
echo "2. Add the API route (or update existing one):"
echo "   app.get('/api/health', async (req, res) => {"
echo "     const results = await runHealthChecks();"
echo "     res.json({ checks: results });"
echo "   });"
echo ""
echo "3. Restart your server:"
echo "   npm start"
echo ""
echo "4. Test it:"
echo "   curl http://localhost:3000/api/health"
echo ""
echo "5. Refresh your browser"
echo ""
echo "For detailed instructions, see: COMPLETE-FIX-GUIDE.md"
echo ""
echo "✨ Setup complete! Follow the steps above to finish the fix."
