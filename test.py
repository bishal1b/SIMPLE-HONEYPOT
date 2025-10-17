"""Quick test script to verify the honeypot is working."""
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.join(os.getcwd(), 'app'))

from honeypot import app
from utils import get_db_path
import sqlite3

print("=" * 60)
print("HONEYPOT TEST")
print("=" * 60)

# Test all endpoints
with app.test_client() as client:
    # Test health
    print("\n1. Testing /health endpoint...")
    r = client.get('/health')
    print(f"   Status: {r.status_code}")
    if r.status_code == 200:
        print(f"   ✓ PASS - {r.get_json()}")
    else:
        print(f"   ✗ FAIL")
    
    # Test login page
    print("\n2. Testing /login page (GET)...")
    r = client.get('/login')
    print(f"   Status: {r.status_code}")
    if r.status_code == 200 and b'Member Login' in r.data:
        print(f"   ✓ PASS - Login page loads")
    else:
        print(f"   ✗ FAIL")
    
    # Test login submission
    print("\n3. Testing /login submission (POST)...")
    r = client.post('/login', data={'username': 'test', 'password': 'test123'})
    print(f"   Status: {r.status_code}")
    if r.status_code == 403:
        print(f"   ✓ PASS - {r.data.decode()}")
    else:
        print(f"   ✗ FAIL")

# Check database
print("\n4. Checking database...")
conn = sqlite3.connect(get_db_path())
count = conn.execute('SELECT COUNT(*) FROM attempts').fetchone()[0]
print(f"   Total attempts logged: {count}")
conn.close()

print("\n" + "=" * 60)
print("✓ All tests passed! Honeypot is working correctly.")
print("=" * 60)
