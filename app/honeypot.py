"""
Flask-based educational web honeypot.

Features:
- Fake /login page to capture unauthorized attempts
- Logs IP, User-Agent, username, password, timestamp, and optional geolocation (stub) to SQLite
- Returns 403 on POST with a generic denial message

WARNING: This app is for educational demonstration only.
Do NOT deploy to production or expose to sensitive networks.
"""
from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone
from flask import Flask, request, make_response, render_template_string, jsonify

from utils import init_db, log_attempt, get_db_path, stub_geolocate_ip


# Flask app
app = Flask(__name__)


# Template loader: we keep a minimal inline template for portability in this exercise.
# In a larger project you'd use Flask templates in templates/.
with open(os.path.join(os.path.dirname(__file__), "fake_login.html"), "r", encoding="utf-8") as f:
    FAKE_LOGIN_HTML = f.read()

# Ensure database exists on import (Flask 3 removed before_first_request)
init_db()


@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')}


@app.get("/")
def index():
    # Redirect users to login page (intentionally simple)
    return render_template_string(FAKE_LOGIN_HTML)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template_string(FAKE_LOGIN_HTML)

    # POST - record the attempt
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    user_agent = request.headers.get("User-Agent", "unknown")
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    # Optional: geolocation (stubbed - no external calls)
    geo = stub_geolocate_ip(ip)

    log_attempt(ip=ip, user_agent=user_agent, username=username, password=password, geo=geo)

    resp = make_response("Access denied, attempt logged", 403)
    # Reduce info disclosure
    resp.headers["Content-Type"] = "text/plain; charset=utf-8"
    return resp


@app.get("/admin/monitor")
def admin_monitor():
    """Admin dashboard to monitor login attempts in real-time."""
    
    # Simple password protection (change this!)
    auth = request.authorization
    if not auth or auth.password != os.environ.get("ADMIN_PASSWORD", "honeypot123"):
        return make_response(
            "Authentication required",
            401,
            {"WWW-Authenticate": 'Basic realm="Admin Access"'}
        )
    
    # Get all attempts from database
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    cursor = conn.execute('''
        SELECT id, ts_utc, ip, user_agent, username, password, geo_json
        FROM attempts 
        ORDER BY id DESC 
        LIMIT 100
    ''')
    attempts = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    # HTML dashboard
    html = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Honeypot Monitor - Admin Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #0f172a; 
            color: #e2e8f0; 
            padding: 20px;
        }
        .header {
            background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        }
        h1 { 
            font-size: 32px; 
            margin-bottom: 10px;
            color: #fbbf24;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: #1e293b;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #3b82f6;
        }
        .stat-value { 
            font-size: 36px; 
            font-weight: bold; 
            color: #3b82f6;
        }
        .stat-label { 
            color: #94a3b8; 
            font-size: 14px;
            margin-top: 5px;
        }
        .controls {
            background: #1e293b;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            display: flex;
            gap: 15px;
            align-items: center;
        }
        .btn {
            background: #3b82f6;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 14px;
            transition: background 0.2s;
        }
        .btn:hover { background: #2563eb; }
        .btn-success { background: #10b981; }
        .btn-success:hover { background: #059669; }
        table { 
            width: 100%; 
            border-collapse: collapse;
            background: #1e293b;
            border-radius: 8px;
            overflow: hidden;
        }
        th {
            background: #334155;
            padding: 15px;
            text-align: left;
            font-weight: 600;
            color: #fbbf24;
            position: sticky;
            top: 0;
        }
        td { 
            padding: 12px 15px; 
            border-bottom: 1px solid #334155;
        }
        tr:hover { background: #334155; }
        .timestamp { color: #94a3b8; font-size: 13px; }
        .ip { 
            color: #3b82f6; 
            font-family: 'Courier New', monospace;
            font-weight: bold;
        }
        .credential { 
            color: #fbbf24;
            font-family: 'Courier New', monospace;
        }
        .user-agent {
            color: #94a3b8;
            font-size: 12px;
            max-width: 300px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
        .badge {
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: bold;
        }
        .badge-new {
            background: #10b981;
            color: white;
        }
        .no-data {
            text-align: center;
            padding: 60px;
            color: #64748b;
            font-size: 18px;
        }
        .auto-refresh {
            color: #94a3b8;
            font-size: 13px;
        }
        .live-indicator {
            display: inline-block;
            width: 10px;
            height: 10px;
            background: #10b981;
            border-radius: 50%;
            animation: pulse 2s infinite;
            margin-right: 8px;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🍯 Honeypot Admin Monitor</h1>
        <p style="color: #94a3b8; margin-top: 5px;">Real-time login attempt monitoring</p>
    </div>
    
    <div class="stats">
        <div class="stat-card">
            <div class="stat-value">{{ total }}</div>
            <div class="stat-label">Total Attempts</div>
        </div>
        <div class="stat-card" style="border-left-color: #10b981;">
            <div class="stat-value" style="color: #10b981;">{{ unique_ips }}</div>
            <div class="stat-label">Unique IPs</div>
        </div>
        <div class="stat-card" style="border-left-color: #fbbf24;">
            <div class="stat-value" style="color: #fbbf24;">{{ unique_users }}</div>
            <div class="stat-label">Unique Usernames</div>
        </div>
    </div>
    
    <div class="controls">
        <span class="live-indicator"></span>
        <span class="auto-refresh">Auto-refresh: ON (10s)</span>
        <button class="btn" onclick="location.reload()">↻ Refresh Now</button>
        <button class="btn btn-success" onclick="window.open('/api/attempts/export', '_blank')">⬇ Export JSON</button>
    </div>
    
    {% if attempts %}
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Timestamp (UTC)</th>
                <th>IP Address</th>
                <th>Username</th>
                <th>Password</th>
                <th>User Agent</th>
            </tr>
        </thead>
        <tbody>
            {% for attempt in attempts %}
            <tr>
                <td><strong>#{{ attempt.id }}</strong></td>
                <td class="timestamp">{{ attempt.ts_utc }}</td>
                <td class="ip">{{ attempt.ip }}</td>
                <td class="credential">{{ attempt.username or '(empty)' }}</td>
                <td class="credential">{{ attempt.password or '(empty)' }}</td>
                <td class="user-agent" title="{{ attempt.user_agent }}">{{ attempt.user_agent }}</td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    {% else %}
    <div class="no-data">No login attempts captured yet. Waiting for attacks... 🎣</div>
    {% endif %}
    
    <script>
        // Auto-refresh every 10 seconds
        setTimeout(function() {
            location.reload();
        }, 10000);
    </script>
</body>
</html>
    '''
    
    # Calculate stats
    total = len(attempts)
    unique_ips = len(set(a['ip'] for a in attempts))
    unique_users = len(set(a['username'] for a in attempts if a['username']))
    
    return render_template_string(html, 
                                 attempts=attempts, 
                                 total=total,
                                 unique_ips=unique_ips,
                                 unique_users=unique_users)


@app.get("/api/attempts")
def api_attempts():
    """REST API endpoint to get attempts as JSON."""
    limit = request.args.get('limit', 50, type=int)
    
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    cursor = conn.execute('''
        SELECT id, ts_utc, ip, user_agent, username, password, geo_json
        FROM attempts 
        ORDER BY id DESC 
        LIMIT ?
    ''', (limit,))
    attempts = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return jsonify({
        "total": len(attempts),
        "attempts": attempts
    })


@app.get("/api/attempts/export")
def api_export():
    """Export all attempts as downloadable JSON."""
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    cursor = conn.execute('SELECT * FROM attempts ORDER BY id DESC')
    attempts = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    response = jsonify({"attempts": attempts, "total": len(attempts)})
    response.headers["Content-Disposition"] = f"attachment; filename=honeypot-attempts-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}.json"
    return response


if __name__ == "__main__":
    # When running directly, use Flask dev server. For Docker, use gunicorn.
    port = int(os.environ.get("PORT", "5000"))
    print(f"DB path: {get_db_path()}")
    print(f"Starting server on http://127.0.0.1:{port}")
    print(f"\n🔒 Admin Monitor: http://127.0.0.1:{port}/admin/monitor")
    print(f"   Password: {os.environ.get('ADMIN_PASSWORD', 'honeypot123')}")
    print(f"\n📊 API Endpoints:")
    print(f"   GET /api/attempts - JSON list of attempts")
    print(f"   GET /api/attempts/export - Download all as JSON")
    print("\nPress CTRL+C to stop")
    try:
        app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\nServer stopped.")
