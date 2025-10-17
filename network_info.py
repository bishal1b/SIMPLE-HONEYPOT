"""
Network Access Helper - Get your local IP addresses for network access
"""
import socket
import subprocess
import platform

def get_local_ips():
    """Get all local IP addresses."""
    ips = []
    
    try:
        # Get hostname
        hostname = socket.gethostname()
        
        # Get primary IP (most reliable)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            # Doesn't need to be reachable
            s.connect(('10.255.255.255', 1))
            primary_ip = s.getsockname()[0]
            ips.append(('Primary Network IP', primary_ip))
        except Exception:
            pass
        finally:
            s.close()
        
        # Get all IPs
        host_ips = socket.gethostbyname_ex(hostname)[2]
        for ip in host_ips:
            if ip not in [x[1] for x in ips]:
                ips.append(('Additional IP', ip))
    
    except Exception as e:
        print(f"Error getting IPs: {e}")
    
    return ips

def print_network_info(port=5000):
    """Print network access information."""
    print("=" * 70)
    print("🌐 HONEYPOT NETWORK ACCESS")
    print("=" * 70)
    print()
    
    # Get IPs
    ips = get_local_ips()
    
    if not ips:
        print("⚠️  Could not detect network IP addresses")
        print("   Make sure you're connected to a network")
        return
    
    print("📍 YOUR IP ADDRESSES:")
    print()
    for label, ip in ips:
        print(f"   {label}: {ip}")
    
    print()
    print("=" * 70)
    print("🔗 ACCESS URLS (share these with other devices)")
    print("=" * 70)
    print()
    
    primary_ip = ips[0][1] if ips else "YOUR-IP"
    
    print(f"📱 Fake Login Page (for testing/demo):")
    print(f"   http://localhost:5000/login  (this device only)")
    print(f"   http://127.0.0.1:5000/login  (this device only)")
    for label, ip in ips:
        print(f"   http://{ip}:{port}/login  (network access)")
    
    print()
    print(f"🔒 Admin Monitor Dashboard (for YOU only):")
    print(f"   http://localhost:5000/admin/monitor")
    for label, ip in ips:
        print(f"   http://{ip}:{port}/admin/monitor")
    print(f"   Password: honeypot123")
    
    print()
    print("=" * 70)
    print("📱 MOBILE DEVICE INSTRUCTIONS")
    print("=" * 70)
    print()
    print("1. Make sure your mobile device is on the SAME WiFi network")
    print(f"2. Open browser on mobile and go to: http://{primary_ip}:{port}/login")
    print("3. Submit any credentials to test")
    print(f"4. Check admin dashboard: http://{primary_ip}:{port}/admin/monitor")
    print()
    
    print("=" * 70)
    print("🔥 WINDOWS FIREWALL")
    print("=" * 70)
    print()
    print("⚠️  If devices can't connect, you may need to allow Python in firewall:")
    print()
    print("   Option 1 - Quick test (disables firewall temporarily):")
    print("   netsh advfirewall set allprofiles state off")
    print()
    print("   Option 2 - Add firewall rule (recommended):")
    print(f"   netsh advfirewall firewall add rule name=\"Honeypot\" dir=in action=allow protocol=TCP localport={port}")
    print()
    print("   Option 3 - Manual:")
    print("   - Open Windows Defender Firewall")
    print("   - Click 'Allow an app through firewall'")
    print("   - Find Python and check both Private and Public")
    print()
    
    print("=" * 70)
    print("🔒 SECURITY WARNINGS")
    print("=" * 70)
    print()
    print("⚠️  Your honeypot will be accessible to ANY device on your network!")
    print("⚠️  Change the admin password before sharing network access!")
    print("⚠️  Use: set ADMIN_PASSWORD=YourPassword")
    print("⚠️  Don't expose to public internet without proper security!")
    print()
    
    print("=" * 70)
    print("✅ READY!")
    print("=" * 70)
    print()
    print("Your honeypot is now accessible on your local network.")
    print("Share the login URL with devices to start capturing attempts!")
    print()

def check_firewall_windows():
    """Check if Windows Firewall might be blocking."""
    if platform.system() == "Windows":
        try:
            result = subprocess.run(
                ['netsh', 'advfirewall', 'show', 'allprofiles', 'state'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if 'ON' in result.stdout:
                return True
        except Exception:
            pass
    return False

if __name__ == "__main__":
    try:
        port = 5000
        print_network_info(port)
        
        if platform.system() == "Windows" and check_firewall_windows():
            print()
            print("⚠️  NOTE: Windows Firewall is ON")
            print("   If devices can't connect, check the firewall instructions above")
            print()
    except KeyboardInterrupt:
        print("\n\nExiting...")
