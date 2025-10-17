# 🍯 Simple Web Honeypot

A Flask-based honeypot that captures and logs unauthorized login attempts. Perfect for learning about web security and honeypot technology.

![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0.3-green.svg)

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r app/requirements.txt
```

### 2. Start the Honeypot
```bash
python app/honeypot.py
```
Or on Windows:
```cmd
run.bat
```

### 3. Access the Fake Login Page
Open in browser: **http://127.0.0.1:5000/login**

---

## 📱 Access from Other Devices (Mobile, Laptop, etc.)

### Step 1: Find Your IP Address
```bash
python network_info.py
```
Or manually:
```cmd
ipconfig
```
Look for **IPv4 Address** (example: 192.168.1.50)

### Step 2: Allow Through Firewall (Windows)
Right-click **`allow_firewall.bat`** → **Run as administrator**

Or manually run:
```cmd
netsh advfirewall firewall add rule name="Honeypot Flask" dir=in action=allow protocol=TCP localport=5000
```

### Step 3: Connect from Other Devices
- Make sure the device is on the **same WiFi network**
- Open browser and go to: **http://YOUR-IP:5000/login**
- Example: **http://192.168.1.50:5000/login**

---

## 👁️ Monitor Captured Attempts

### Web Dashboard (Recommended)
Open in browser: **http://127.0.0.1:5000/admin/monitor**

- **Password:** `honeypot123`
- Auto-refreshes every 10 seconds
- Shows all captured login attempts
- Export data as JSON
- Works on mobile!

**Change Password:**
```bash
set ADMIN_PASSWORD=YourPassword    # Windows
export ADMIN_PASSWORD=YourPassword  # Linux/Mac
```

### Real-Time Terminal Monitor
```bash
python monitor.py
```
Or use:
```cmd
monitor.bat
```

### REST API
```bash
# Get latest attempts
curl http://127.0.0.1:5000/api/attempts

# Limit results
curl http://127.0.0.1:5000/api/attempts?limit=10

# Export all data
curl http://127.0.0.1:5000/api/attempts/export > data.json
```

---

## 🧪 Test Everything Works

```bash
python test.py
```

Expected output:
```
✓ Health endpoint: Working
✓ Login page (GET): Working
✓ Login submission (POST): Working
✓ Database logging: Working
```

---

## 📂 Project Structure

```
simple-honeypot/
├── app/
│   ├── honeypot.py          # Main Flask application
│   ├── utils.py             # Database functions
│   ├── fake_login.html      # Login page (mobile responsive)
│   └── requirements.txt     # Dependencies
├── data/
│   └── honeypot.db          # SQLite database (auto-created)
├── allow_firewall.bat       # Firewall setup helper
├── run.bat                  # Start server (Windows)
├── monitor.py               # Real-time monitor
├── network_info.py          # IP address helper
├── test.py                  # Test suite
└── README.md                # This file
```

---

## 🐳 Docker (Optional)

```bash
# Build and run
docker compose up --build

# Or with Docker directly
docker build -t honeypot .
docker run -p 5000:5000 honeypot
```

---

## 🎯 Features

✅ Realistic fake login page  
✅ Logs username, password, IP address, timestamp  
✅ Web dashboard with real-time monitoring  
✅ REST API for integration  
✅ Mobile responsive  
✅ Network accessible (works on other devices)  
✅ SQLite database storage  
✅ Docker support  

---

## ⚠️ Important Notes

- **Educational purpose only** - Use in controlled environments
- **Change the default password** before network use
- **Don't expose to public internet** without proper security
- All data is stored in plain text in SQLite
- Deploy only in authorized, isolated environments

---

## 🛠️ Troubleshooting

### Can't connect from other devices?
1. Check if both devices are on the **same WiFi**
2. Run firewall setup: Right-click `allow_firewall.bat` → Run as admin
3. Verify server is running (check command prompt)
4. Try accessing from your computer first using the IP: `http://192.168.1.50:5000/login`

### Server not starting?
```bash
# Check if port 5000 is already in use
netstat -an | findstr :5000

# Kill the process if needed, then restart
```

### Firewall issues?
Check firewall status:
```cmd
netsh advfirewall show allprofiles state
```

---

## 📊 Database Schema

```sql
CREATE TABLE attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts_utc TEXT NOT NULL,
    ip TEXT,
    user_agent TEXT,
    username TEXT,
    password TEXT,
    geo_json TEXT
);
```

---

## 🎓 What You'll Learn

- How honeypots capture attack attempts
- Flask web application development
- SQLite database operations
- Network security concepts
- REST API design
- Real-time monitoring systems

---

**Made for educational purposes** | Star ⭐ if you find it helpful!
