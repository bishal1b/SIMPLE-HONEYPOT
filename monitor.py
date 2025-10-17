"""
Real-time honeypot monitor - Watch login attempts as they happen!

This script continuously monitors the honeypot database and displays
new login attempts in real-time with color coding and timestamps.
"""
import sys
import os
import time
import sqlite3
from datetime import datetime

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
from utils import get_db_path

# ANSI color codes
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

def clear_screen():
    """Clear terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    """Print monitor header."""
    print(f"\n{Colors.BOLD}{Colors.YELLOW}{'='*80}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.YELLOW}🍯 HONEYPOT REAL-TIME MONITOR{Colors.END}")
    print(f"{Colors.BOLD}{Colors.YELLOW}{'='*80}{Colors.END}\n")
    print(f"{Colors.CYAN}Watching: {get_db_path()}{Colors.END}")
    print(f"{Colors.CYAN}Press CTRL+C to stop{Colors.END}\n")

def get_latest_attempts(last_id=0, limit=20):
    """Get attempts newer than last_id."""
    try:
        conn = sqlite3.connect(get_db_path())
        cursor = conn.execute('''
            SELECT id, ts_utc, ip, user_agent, username, password
            FROM attempts 
            WHERE id > ?
            ORDER BY id ASC
            LIMIT ?
        ''', (last_id, limit))
        attempts = cursor.fetchall()
        conn.close()
        return attempts
    except sqlite3.OperationalError:
        return []

def get_total_count():
    """Get total number of attempts."""
    try:
        conn = sqlite3.connect(get_db_path())
        count = conn.execute('SELECT COUNT(*) FROM attempts').fetchone()[0]
        conn.close()
        return count
    except sqlite3.OperationalError:
        return 0

def print_attempt(attempt):
    """Print a single attempt with nice formatting."""
    attempt_id, timestamp, ip, user_agent, username, password = attempt
    
    print(f"{Colors.BOLD}{Colors.GREEN}[NEW ATTEMPT #{attempt_id}]{Colors.END}")
    print(f"  {Colors.CYAN}⏰ Time:{Colors.END} {timestamp}")
    print(f"  {Colors.BLUE}🌐 IP:{Colors.END} {Colors.BOLD}{ip}{Colors.END}")
    print(f"  {Colors.YELLOW}👤 Username:{Colors.END} {Colors.BOLD}{username or '(empty)'}{Colors.END}")
    print(f"  {Colors.RED}🔑 Password:{Colors.END} {Colors.BOLD}{password or '(empty)'}{Colors.END}")
    print(f"  {Colors.CYAN}🖥️  User-Agent:{Colors.END} {user_agent[:60]}...")
    print(f"{Colors.YELLOW}{'-'*80}{Colors.END}\n")

def monitor_continuous():
    """Continuously monitor for new attempts."""
    # Get the last ID to start from
    conn = sqlite3.connect(get_db_path())
    try:
        last_id = conn.execute('SELECT MAX(id) FROM attempts').fetchone()[0] or 0
    except sqlite3.OperationalError:
        last_id = 0
    conn.close()
    
    clear_screen()
    print_header()
    
    total_shown = 0
    print(f"{Colors.GREEN}✓ Monitor started! Waiting for login attempts...{Colors.END}\n")
    print(f"{Colors.CYAN}Starting from ID: {last_id + 1}{Colors.END}\n")
    
    try:
        while True:
            # Check for new attempts
            new_attempts = get_latest_attempts(last_id)
            
            if new_attempts:
                for attempt in new_attempts:
                    print_attempt(attempt)
                    last_id = attempt[0]  # Update last_id
                    total_shown += 1
                
                # Update status
                total = get_total_count()
                print(f"\n{Colors.BOLD}{Colors.BLUE}📊 Status: {total_shown} new attempts shown | {total} total in database{Colors.END}\n")
            
            # Wait before checking again
            time.sleep(2)
    
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Monitor stopped. Total new attempts shown: {total_shown}{Colors.END}")
        print(f"{Colors.GREEN}Goodbye!{Colors.END}\n")

def show_recent(count=10):
    """Show the most recent attempts."""
    clear_screen()
    print_header()
    
    conn = sqlite3.connect(get_db_path())
    try:
        cursor = conn.execute('''
            SELECT id, ts_utc, ip, user_agent, username, password
            FROM attempts 
            ORDER BY id DESC
            LIMIT ?
        ''', (count,))
        attempts = cursor.fetchall()
        conn.close()
        
        if not attempts:
            print(f"{Colors.YELLOW}No attempts logged yet.{Colors.END}\n")
            return
        
        print(f"{Colors.BOLD}Last {len(attempts)} attempts:{Colors.END}\n")
        for attempt in reversed(attempts):
            print_attempt(attempt)
    
    except sqlite3.OperationalError as e:
        print(f"{Colors.RED}Error: {e}{Colors.END}\n")
        conn.close()

def main():
    """Main entry point."""
    print(f"\n{Colors.BOLD}Honeypot Monitor{Colors.END}\n")
    print("1. Real-time monitoring (continuous)")
    print("2. Show last 10 attempts")
    print("3. Show last 20 attempts")
    print("4. Exit")
    
    choice = input(f"\n{Colors.CYAN}Choose an option (1-4): {Colors.END}").strip()
    
    if choice == '1':
        monitor_continuous()
    elif choice == '2':
        show_recent(10)
    elif choice == '3':
        show_recent(20)
    elif choice == '4':
        print(f"{Colors.GREEN}Goodbye!{Colors.END}\n")
    else:
        print(f"{Colors.RED}Invalid choice{Colors.END}\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Interrupted{Colors.END}\n")
