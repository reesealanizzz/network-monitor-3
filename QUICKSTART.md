# Network Anomaly Detection System - Quick Start 🚀

## One-Command Startup

Run everything with a single command:

```bash
cd ~/Desktop/network-monitor-3
./start.sh
```

**That's it!** The script will:
- ✅ Kill any existing processes on ports 5050 and 3000
- ✅ Start the backend server (port 5050)
- ✅ Start the frontend server (port 3000)
- ✅ Automatically open your browser to http://localhost:3000
- ✅ Monitor both servers and keep them running
- ✅ Clean up everything when you press Ctrl+C

---

## What You'll See

```
========================================
  Network Anomaly Detection System
========================================

Checking for existing processes...
Starting backend server...
Waiting for backend to initialize...
✓ Backend running on http://localhost:5050

Starting frontend server...
Waiting for frontend to initialize...
✓ Frontend running on http://localhost:3000

========================================
  🚀 System Ready!
========================================

📊 Monitor Tab:     http://localhost:3000
🛡️  Security Tab:    http://localhost:3000 (click Security)
🔧 Backend API:     http://localhost:5050

Logs:
  Backend:  tail -f backend.log
  Frontend: tail -f frontend.log

Press Ctrl+C to stop all servers

Opening browser...
✓ Browser opened

System Status:
────────────────────────────────────────
```

The browser will automatically open to http://localhost:3000!

---

## Using the System

### 1. Monitor Tab (Default)
Shows your network monitoring dashboard:
- Network health status
- Active devices
- Network topology map
- Bandwidth usage charts
- Speed test

### 2. Security Tab 🛡️
Click **"🛡️ Security"** in the header to access:
- AI-powered security analysis by Claude
- Security score (0-100)
- Threat level assessment
- Devices requiring attention
- Security recommendations
- Recent anomalies timeline

---

## Stopping the System

Press **Ctrl+C** in the terminal running the script. It will automatically:
- Stop the backend server
- Stop the frontend server
- Clean up all processes
- Kill any lingering processes on ports 5050 and 3000

---

## Viewing Logs

While the system is running, open a new terminal:

```bash
# Backend logs
cd ~/Desktop/network-monitor-3
tail -f backend.log

# Frontend logs
tail -f frontend.log
```

---

## Troubleshooting

### "Permission denied" when running ./start.sh
```bash
chmod +x start.sh
./start.sh
```

### Ports already in use
The script automatically kills processes on ports 5050 and 3000, but if you still have issues:
```bash
lsof -ti:5050 | xargs kill -9
lsof -ti:3000 | xargs kill -9
```

### Backend fails to start
Check the backend log:
```bash
cat backend.log
```

Common issues:
- Missing dependencies: `cd backend && pip3 install -r requirements.txt`
- Missing .env file: Make sure `.env` exists with your API key

### Frontend fails to start
Check the frontend log:
```bash
cat frontend.log
```

Common issues:
- Missing dependencies: `cd frontend && npm install`
- Port 3000 in use: Kill the process or change the port

---

## Manual Startup (Alternative)

If you prefer to run servers separately:

**Terminal 1 - Backend:**
```bash
cd ~/Desktop/network-monitor-3/backend
python3 network_monitor.py
```

**Terminal 2 - Frontend:**
```bash
cd ~/Desktop/network-monitor-3/frontend
npm start
```

Then manually open http://localhost:3000

---

## First-Time Setup

If you haven't installed dependencies yet:

```bash
cd ~/Desktop/network-monitor-3

# Backend dependencies
cd backend
pip3 install -r requirements.txt
cd ..

# Frontend dependencies
cd frontend
npm install
cd ..

# Now run the startup script
./start.sh
```

---

## What Happens on Startup

1. **Cleanup** - Kills any existing processes on ports 5050/3000
2. **Backend Start** - Launches Python Flask server
3. **Health Check** - Verifies backend is responding
4. **Frontend Start** - Launches React development server
5. **Browser Launch** - Opens http://localhost:3000 automatically
6. **Monitoring** - Keeps both servers running and monitors their status

---

## Tips

💡 **First run takes longer** - Frontend needs to compile React app (30-60 seconds)

💡 **Building baselines** - Security analysis needs 5-10 minutes to learn your network's normal behavior

💡 **Claude AI** - First security analysis may take 10-30 seconds while Claude processes your network data

💡 **Background mode** - Keep the terminal running. Don't close it until you're done using the system

💡 **Multiple terminals** - You can open additional terminals to view logs without stopping the servers

---

## Quick Commands Reference

```bash
# Start everything
./start.sh

# Stop everything
Ctrl+C (in the terminal running start.sh)

# View backend logs
tail -f backend.log

# View frontend logs
tail -f frontend.log

# Check if servers are running
lsof -i:5050  # Backend
lsof -i:3000  # Frontend

# Kill manually if needed
lsof -ti:5050 | xargs kill -9
lsof -ti:3000 | xargs kill -9
```

---

## Next Steps

1. ✅ Run `./start.sh`
2. ✅ Wait for browser to open
3. ✅ Explore the Monitor tab
4. ✅ Click Security tab to see AI analysis
5. ✅ Let it run for 5-10 minutes to build baselines
6. ✅ Generate test traffic (browse web, run scans)
7. ✅ Watch anomalies appear in Security tab!

---

For detailed information about features and configuration, see:
- **SECURITY_INTEGRATION_README.md** - Complete documentation
- **PROJECT_SUMMARY.md** - Project overview

**Enjoy your AI-powered network security system! 🛡️**
