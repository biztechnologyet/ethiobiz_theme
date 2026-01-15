"""
EthioBiz Theme - Check Server Logs for JS Errors
Bismillah Ar-Rahman Ar-Rahim

Checks browser console and server logs for JavaScript errors.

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
        
        print("\n=== RECENT WEB ERRORS ===")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} tail -n 50 /home/frappe/frappe-bench/logs/web.error.log")
        print(out if out else "No errors")
        
        print("\n=== RECENT FRAPPE ERRORS ===")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} tail -n 50 /home/frappe/frappe-bench/logs/frappe.log")
        print(out if out else "No errors")
        
        print("\n=== CHECK JS FILE ===")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} head -n 20 /home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/public/js/ethiobiz_theme.js")
        print(out)
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
