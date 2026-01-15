"""
EthioBiz Theme - Server-Side Verification
Bismillah Ar-Rahman Ar-Rahim

Verifies the theme deployment by curling pages locally from the server.
This bypasses external rate limits.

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

def run_cmd(client, cmd, timeout=30):
    print(f"\n>>> {cmd[:180]}...")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    print("="*70)
    print("ETHIOBIZ THEME - SERVER-SIDE VERIFICATION")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Login Page Check
        print("\n[1] Checking Login Page for CSS link...")
        # Curl localhost:8000 (standard frappe port inside container)
        cmd = f"docker exec {BACKEND} curl -s http://localhost:8000/login | grep 'ethiobiz_theme.css'"
        out, err, status = run_cmd(client, cmd)
        
        if status == 0 and "ethiobiz_theme.css" in out:
             print("[SUCCESS] Login page contains link to ethiobiz_theme.css")
             print(f"Snippet: {out.strip()[:100]}...")
        else:
             print("[FAIL] Login page does NOT contain ethiobiz_theme.css link")
             print(f"Output: {out}")
             
        # 2. Theme Viewer Status Check
        print("\n[2] Checking Theme Viewer HTTP Status...")
        cmd = f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/theme-viewer"
        out, err, status = run_cmd(client, cmd)
        
        if out == "200":
            print(f"[SUCCESS] Theme Viewer returned HTTP {out}")
        else:
            print(f"[FAIL] Theme Viewer returned HTTP {out}")
            # If 500, get logs
            if out == "500":
                print("\n[!] Fetching recent error logs...")
                run_cmd(client, f"docker exec {BACKEND} tail -n 20 /home/frappe/frappe-bench/logs/web.error.log")
        
        # 3. Access CSS File Check
        print("\n[3] Checking CSS Asset Reachability...")
        cmd = f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/css/ethiobiz_theme.css"
        out, err, status = run_cmd(client, cmd)
        print(f"CSS File Status: {out}")

    except Exception as e:
        print(f"\n[ERROR] {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
