"""
EthioBiz Theme - Check Browser Console Errors
Bismillah Ar-Rahman Ar-Rahim

Creates a test page to check for JavaScript errors.

(c) 2025 EthioBiz | Biz Technology Solutions
"""

import paramiko
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOST = "128.140.82.215"
USER = "root"
PASSWORD = "bizTECHNOLOGY@123"
BACKEND = "bismallah_ethiobiz_inshaallah-backend-1"

def run_cmd(client, cmd, timeout=60):
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        print("\n=== CHECKING CURRENT JS FILE ===")
        # Check first 50 lines of JS
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} head -n 50 /home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/public/js/ethiobiz_theme.js")
        print(out)
        
        print("\n=== CHECKING FOR SYNTAX ERRORS ===")
        # Try to validate JS syntax
        out, err, status = run_cmd(client, f"docker exec {BACKEND} node -c /home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/public/js/ethiobiz_theme.js 2>&1 || echo 'Syntax check not available'")
        print(out if out else err)
        
        print("\n=== CHECKING RECENT FRAPPE LOGS ===")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} tail -n 20 /home/frappe/frappe-bench/logs/frappe.log 2>/dev/null || echo 'No logs'")
        print(out)
        
        print("\n=== TESTING PAGE LOAD ===")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s 'http://localhost:8000/app/home' | grep -i 'ethiobiz_theme.js'")
        if out:
            print(f"[SUCCESS] JS is linked in page: {out[:200]}")
        else:
            print("[WARN] JS not found in page HTML")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
