# Network Anomaly Detection System - Integration Complete! 🎉

## 🚀 What Was Built

Your **network-monitor-3** has been successfully upgraded to a full **AI-Powered Network Anomaly Detection System** by integrating NetguardAI components.

### New Capabilities Added

✅ **AI-Powered Threat Detection** - Claude AI analyzes traffic patterns and provides natural language explanations
✅ **Statistical Anomaly Detection** - Learns baseline behavior and detects deviations
✅ **Real-time Security Dashboard** - Beautiful UI showing security scores, threats, and recommendations
✅ **Pattern-Based Detection** - Identifies port scans, data exfiltration, C2 beaconing, and unusual activity
✅ **Actionable Intelligence** - Not just alerts, but specific actions to take

---

## 📁 What Changed

### Backend Changes (network-monitor-3/backend/)

**New Files Added:**
- `anomaly_detector.py` - Statistical anomaly detection engine
- `claude_analyzer.py` - Claude AI integration for threat analysis
- `traffic_analyzer.py` - Detailed traffic metrics collection

**Modified Files:**
- `network_monitor.py` - Integrated anomaly detection and added 3 new security API endpoints
- `requirements.txt` - Added `anthropic` and `python-dotenv` dependencies

**New Configuration:**
- `.env` - Contains your Anthropic API key (keep this secure!)
- `.gitignore` - Updated to exclude `.env` from version control

### Frontend Changes (network-monitor-3/frontend/src/)

**New Files Added:**
- `components/SecurityDashboard.js` - Security monitoring UI component
- `components/SecurityDashboard.css` - Security dashboard styling

**Modified Files:**
- `App.js` - Added tab navigation and Security tab
- `App.css` - Added tab button styling

---

## 🎯 New Features

### 1. Security Dashboard Tab

Click the **"🛡️ Security"** tab in the header to access:

- **Security Score** (0-100) - Overall network security rating
- **Threat Level** - Classification: LOW/MEDIUM/HIGH/CRITICAL
- **Executive Summary** - Plain English overview by Claude AI
- **Key Findings** - Important security observations
- **Devices of Concern** - Specific devices requiring attention
- **Security Recommendations** - Actionable steps to improve security
- **Recent Anomalies** - Timeline of detected anomalies (last 24 hours)

### 2. Anomaly Detection

The system automatically detects:

**Statistical Anomalies:**
- Unusual traffic volume (bytes sent/received)
- Connection pattern deviations
- Abnormal connection rates
- Protocol usage changes

**Attack Patterns:**
- **Port Scanning** - Device contacting 50+ unique ports
- **Data Exfiltration** - Large uploads (100MB+) with unusual ratios
- **C2 Beaconing** - Regular connection intervals indicating command & control
- **Unusual Time Activity** - High activity during off-hours (midnight-6am)

### 3. Claude AI Analysis

Every anomaly gets:
- Natural language explanation of what happened
- Why it's concerning
- Recommended actions
- Confidence assessment
- Baseline deviation analysis

### 4. New API Endpoints

**Backend now exposes:**

```bash
# Overall security analysis
GET http://localhost:5050/api/security/analyze

# Device-specific analysis
GET http://localhost:5050/api/security/device/<device_ip>

# Recent anomalies
GET http://localhost:5050/api/security/anomalies?hours=24
```

---

## 🚀 How to Run

### Quick Start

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

Then open http://localhost:3000 and click the **"🛡️ Security"** tab!

### Using the Startup Script

```bash
cd ~/Desktop/network-monitor-3
./start.sh
```

---

## 🔍 How It Works

### Architecture

```
┌─────────────────────────────────────┐
│   Network Monitor (Existing)        │
│   - Device Discovery                │
│   - Network Health                  │
│   - Bandwidth Tracking              │
└──────────────┬──────────────────────┘
               │
    ┌──────────▼──────────┐
    │  Traffic Analyzer   │◄── Collects detailed metrics
    └──────────┬──────────┘
               │
    ┌──────────▼──────────┐
    │ Anomaly Detector    │◄── Statistical analysis
    │  - Baseline learning │
    │  - Pattern matching  │
    └──────────┬──────────┘
               │
    ┌──────────▼──────────┐
    │  Claude Analyzer    │◄── AI threat assessment
    │  - Natural language  │
    │  - Recommendations   │
    └──────────┬──────────┘
               │
    ┌──────────▼──────────┐
    │ Security Dashboard  │◄── User interface
    └─────────────────────┘
```

### Detection Process

1. **Traffic Analysis** - Collects metrics from netstat, port scans, and network stats
2. **Baseline Learning** - Builds statistical baselines over 30-50 samples per device
3. **Anomaly Detection** - Compares current metrics to baseline using z-scores and thresholds
4. **Pattern Recognition** - Checks for known attack patterns (port scans, exfiltration, etc.)
5. **AI Analysis** - Claude provides context and recommendations for anomalies
6. **Dashboard Display** - Results shown in real-time security dashboard

---

## 🧪 Testing the System

### Test 1: Port Scan Detection

```bash
# Run nmap to trigger port scan detection
nmap -F 192.168.1.0/24
```

Expected: Anomaly detected with "Port scanning" pattern

### Test 2: Baseline Building

Just let the system run for 5-10 minutes. It will:
- Collect traffic samples every 5 seconds
- Build baselines after 30 samples (2.5 minutes on medium sensitivity)
- Start detecting anomalies once baselines are established

### Test 3: Security Dashboard

1. Open http://localhost:3000
2. Click **"🛡️ Security"** tab
3. Wait for analysis to load (~10-30 seconds for first run)
4. View security score, threat level, and Claude's analysis

### Test 4: API Endpoints

```bash
# Test overall security analysis
curl http://localhost:5050/api/security/analyze | jq

# Test recent anomalies
curl http://localhost:5050/api/security/anomalies?hours=1 | jq

# Test device analysis (replace IP)
curl http://localhost:5050/api/security/device/192.168.1.100 | jq
```

---

## ⚙️ Configuration

### Adjusting Sensitivity

Edit `backend/network_monitor.py`:

```python
# Line 38 - Change sensitivity
anomaly_detector = AnomalyDetector(sensitivity="high")  # low, medium, or high
```

**Sensitivity Levels:**
- **low**: Fewer false positives, requires 50+ samples, 3.5x std deviation threshold
- **medium**: Balanced, requires 30+ samples, 2.5x std deviation threshold
- **high**: More sensitive, requires 20+ samples, 1.5x std deviation threshold

### Changing API Key

Update `.env` file:
```bash
ANTHROPIC_API_KEY=your_new_key_here
```

### Adjusting Thresholds

Edit `backend/anomaly_detector.py` to customize:
- Port scan threshold (line 204): `unique_ports > 50`
- Data exfiltration threshold (line 220): `bytes_sent > 100_000_000`
- Beaconing detection (line 286): `avg_interval < 300`
- Unusual time window (line 248): `current_hour < 6 or current_hour > 23`

---

## 📊 Understanding the Output

### Security Score (0-100)

- **90-100**: Excellent - No significant issues
- **70-89**: Good - Minor concerns, no action needed
- **50-69**: Fair - Some issues, monitor closely
- **30-49**: Poor - Multiple issues, action recommended
- **0-29**: Critical - Serious problems, immediate action required

### Threat Levels

- **LOW** ✅ - Normal network behavior, minimal risk
- **MEDIUM** ⚠️ - Some unusual activity, monitor
- **HIGH** 🚨 - Significant anomalies, investigate
- **CRITICAL** 🔴 - Severe threats, take immediate action

### Common Anomalies

**"Building baseline"** - Normal, system is learning normal behavior
**"Port scanning detected"** - Device contacted many ports (could be nmap, vulnerability scanner)
**"Unusual bandwidth pattern"** - Traffic significantly different from normal
**"Data exfiltration"** - Large upload detected
**"C2 beaconing"** - Regular connection intervals (could be legitimate updates)
**"Unusual time activity"** - Activity during off-hours

---

## 🐛 Troubleshooting

### Backend Issues

**Error: "Module not found"**
```bash
cd backend
pip3 install anthropic python-dotenv
```

**Error: "API key not found"**
- Check `.env` file exists in project root
- Verify API key is correct
- Restart backend after changing `.env`

**No anomalies detected**
- System needs 20-50 samples to build baselines (5-10 minutes)
- Lower sensitivity: change to `AnomalyDetector(sensitivity="high")`
- Generate test traffic (browse web, run port scan)

**Too many false positives**
- Increase sensitivity: change to `AnomalyDetector(sensitivity="low")`
- Wait for more baseline samples to accumulate
- Adjust thresholds in `anomaly_detector.py`

### Frontend Issues

**Security tab shows error**
- Check backend is running on port 5050
- Verify API endpoints respond: `curl http://localhost:5050/api/security/analyze`
- Check browser console for errors

**"Failed to fetch security data"**
- Backend not running - start with `python3 network_monitor.py`
- Port mismatch - verify port 5050 in both frontend and backend
- CORS issue - already configured, but restart both servers if needed

**Analysis takes long time**
- First Claude API call can take 10-30 seconds
- Subsequent calls are faster
- Check your internet connection
- Verify Anthropic API key is valid

### Port Conflicts

**Port 5050 already in use:**
```bash
# Kill existing process
lsof -ti:5050 | xargs kill -9

# Or use different port
export PORT=5051
python3 network_monitor.py
```

---

## 🔒 Security & Privacy

### Data Privacy
- All network data stays local on your machine
- Only anomaly metadata sent to Claude API (no raw packet data)
- API key stored in `.env` file (not committed to git)
- No telemetry or external data sharing

### Best Practices
✅ Keep `.env` file secure and never commit it
✅ Use this system on trusted networks only
✅ Run backend without sudo when possible
✅ Review anomalies before taking action (false positives occur)
✅ Regularly update dependencies: `pip3 install -r requirements.txt --upgrade`

### What Data is Sent to Claude?
Only high-level metrics:
- Device IP, MAC, hostname, vendor
- Connection counts, bytes sent/received
- Number of unique ports contacted
- Detected anomaly types and severities

NOT sent:
- Actual packet contents
- URLs visited
- Credentials or sensitive data
- Raw network traffic

---

## 📈 Future Enhancements

Want to take this further?

**Potential Additions:**
1. **Database Storage** - SQLite to store anomaly history long-term
2. **Email/SMS Alerts** - Notifications for critical threats
3. **Packet Capture** - Integrate tcpdump for deeper analysis
4. **Machine Learning** - Train custom ML models on your network
5. **Threat Intelligence** - Integrate external threat feeds (VirusTotal, AbuseIPDB)
6. **Whitelisting** - Mark known-good devices/patterns
7. **Export Reports** - Generate PDF security reports
8. **Multi-Network** - Monitor multiple networks simultaneously
9. **Historical Analysis** - Trend analysis over weeks/months
10. **Integration** - Connect to SIEM systems (Splunk, ELK)

---

## 📚 Project Files

### Backend Structure
```
backend/
├── network_monitor.py          # Main Flask server (MODIFIED)
├── anomaly_detector.py         # NEW - Anomaly detection engine
├── claude_analyzer.py          # NEW - Claude AI integration
├── traffic_analyzer.py         # NEW - Traffic metrics collection
└── requirements.txt            # MODIFIED - Added dependencies
```

### Frontend Structure
```
frontend/src/
├── App.js                      # MODIFIED - Added Security tab
├── App.css                     # MODIFIED - Tab styling
└── components/
    ├── SecurityDashboard.js    # NEW - Security UI
    ├── SecurityDashboard.css   # NEW - Security styling
    └── [existing components]
```

---

## 🎓 Technical Details

### Anomaly Detection Algorithm

**Baseline Learning:**
1. Collect traffic samples every 5 seconds
2. Store last 24 hours of samples per device
3. Calculate mean and standard deviation for each metric
4. Require minimum samples before detecting anomalies

**Detection Methods:**
1. **Z-Score Analysis**: `z = (current - mean) / std`
2. **Threshold Checking**: Compare to sensitivity multipliers
3. **Pattern Matching**: Check for known attack signatures
4. **Temporal Analysis**: Detect time-based anomalies

**Metrics Analyzed:**
- `connections_per_minute` - Rate of new connections
- `bytes_sent` - Upload traffic volume
- `bytes_received` - Download traffic volume
- `unique_ports` - Number of different ports contacted
- `connection_count` - Total active connections

### Claude AI Integration

**Model**: `claude-sonnet-4-20250514`
**Max Tokens**: 2000-2500 per request
**Prompts**: Structured JSON format for consistent parsing
**Features**:
- Natural language threat explanations
- Baseline deviation analysis
- Actionable recommendations
- Confidence scoring

### API Response Format

```json
{
  "overall_threat_level": "low|medium|high|critical",
  "security_score": 0-100,
  "summary": "Brief overview...",
  "key_findings": ["finding1", "finding2"],
  "devices_of_concern": [
    {
      "device": "192.168.1.100",
      "reason": "Explanation...",
      "recommended_action": "What to do..."
    }
  ],
  "recommendations": ["rec1", "rec2"],
  "network_health_assessment": "Health status...",
  "timestamp": "2025-10-28T...",
  "devices_analyzed": 10
}
```

---

## 💼 Portfolio Project Value

This project demonstrates:

**Technical Skills:**
- ✓ Full-stack development (Python Flask + React)
- ✓ AI/ML integration (Anthropic Claude API)
- ✓ Network security fundamentals
- ✓ Real-time data processing (WebSockets)
- ✓ Statistical analysis & anomaly detection
- ✓ RESTful API design
- ✓ Modern UI/UX development

**Cybersecurity Knowledge:**
- ✓ Threat detection methodologies
- ✓ Network traffic analysis
- ✓ Attack pattern recognition
- ✓ Security monitoring & alerting
- ✓ Baseline behavioral analysis
- ✓ Incident response concepts

**Tools & Technologies:**
- ✓ Python (Flask, Socket.IO, Statistics)
- ✓ JavaScript (React, Hooks, WebSockets)
- ✓ Claude AI (Anthropic API)
- ✓ Network protocols (TCP/IP, ARP, DNS)
- ✓ System tools (netstat, socket, subprocess)

---

## 🤝 Support & Help

### Resources
- **Claude AI Docs**: https://docs.anthropic.com/
- **Flask Documentation**: https://flask.palletsprojects.com/
- **React Documentation**: https://react.dev/

### Common Questions

**Q: How long until anomalies are detected?**
A: 5-10 minutes for baseline building (30-50 samples), then real-time detection.

**Q: Can I use this on a production network?**
A: This is a proof-of-concept. For production, add authentication, HTTPS, proper logging, and use a production WSGI server.

**Q: Does this replace an IDS/IPS?**
A: No, this is a monitoring and analysis tool. It complements but doesn't replace dedicated security appliances.

**Q: How much does Claude API cost?**
A: Check https://www.anthropic.com/pricing - Free tier available for testing, pay-as-you-go for production.

**Q: Can I monitor remote networks?**
A: Currently monitors local network only. Would need VPN or agent-based architecture for remote monitoring.

---

## ✅ Integration Checklist

Completed tasks:
- [x] Installed backend dependencies (anthropic, python-dotenv)
- [x] Created `.env` file with API key
- [x] Copied NetguardAI modules to backend
- [x] Created traffic analyzer module
- [x] Integrated anomaly detection into network_monitor.py
- [x] Added 3 new security API endpoints
- [x] Copied SecurityDashboard components to frontend
- [x] Updated App.js with tab navigation
- [x] Added tab styling to App.css
- [x] Updated requirements.txt
- [x] Tested backend server startup
- [x] Verified security API endpoints work
- [x] Claude AI analysis functioning

---

## 🎉 You're All Set!

Your network monitor is now a full-fledged **AI-Powered Network Anomaly Detection System**!

**Next Steps:**
1. Start both servers (backend + frontend)
2. Open http://localhost:3000
3. Click the **"🛡️ Security"** tab
4. Let it build baselines for 5-10 minutes
5. Generate some test traffic (browse web, run scans)
6. Watch the AI analyze your network in real-time!

**Share This Project:**
- Add to your GitHub portfolio
- Include in your resume under projects
- Demonstrate during interviews
- Write a blog post about what you learned

---

**Built with Claude Code 🤖**

*This integration transforms your network monitor into an impressive cybersecurity portfolio project that showcases real-world skills in network security, AI integration, and full-stack development.*
