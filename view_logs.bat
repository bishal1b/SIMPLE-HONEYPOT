@echo off
REM View the last 20 honeypot attempts
echo ========================================
echo HONEYPOT - Recent Login Attempts
echo ========================================
echo.

python -c "import sqlite3; conn=sqlite3.connect('data/honeypot.db'); print(f'Total attempts: {conn.execute(\"SELECT COUNT(*) FROM attempts\").fetchone()[0]}\n'); print('%-20s %-15s %-15s %-20s' %% ('TIMESTAMP', 'IP', 'USERNAME', 'PASSWORD')); print('-' * 70); cursor=conn.execute('SELECT ts_utc, ip, username, password FROM attempts ORDER BY id DESC LIMIT 20'); [print('%-20s %-15s %-15s %-20s' %% (row[0][:19], row[1], row[2][:15], row[3][:20])) for row in cursor]; conn.close()"

echo.
echo ========================================
pause
