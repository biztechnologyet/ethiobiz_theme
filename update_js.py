"""
EthioBiz Theme - Update JS
Bismillah Ar-Rahman Ar-Rahim

Updates only the ethiobiz_theme.js file on the server (Backend + Frontend).

(c) 2025 EthioBiz | Biz Technology Solutions
"""

import paramiko
import sys
import os

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOST = "128.140.82.215"
USER = "root"
PASSWORD = "bizTECHNOLOGY@123"
BACKEND = "bismallah_ethiobiz_inshaallah-backend-1"
FRONTEND = "bismallah_ethiobiz_inshaallah-frontend-1"
LOCAL_JS = r"c:\BISMALLAH BIZSYSTEMS INSHA'ALLAH\ethiobiz_theme\bismillah_ethiobiz\bismillah_ethiobiz\public\js\ethiobiz_theme.js"

def run_cmd(client, cmd, timeout=30):
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    print("="*70)
    print("UPDATING ETHIOBIZ JS")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        sftp = client.open_sftp()
        
        # 1. Upload to /tmp
        remote_tmp = "/tmp/ethiobiz_theme.js"
        print(f"\n[1] Uploading local JS to {remote_tmp}...")
        sftp.put(LOCAL_JS, remote_tmp)
        
        # 2. Push to Backend App Dir (Source)
        print("\n[2] Updating Backend App Source...")
        dest = "/home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/public/js/ethiobiz_theme.js"
        run_cmd(client, f"docker cp {remote_tmp} {BACKEND}:{dest}")
        
        # 3. Push to Backend Assets (Public)
        print("\n[3] Updating Backend Assets...")
        dest = "/home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz/js/ethiobiz_theme.js"
        run_cmd(client, f"docker cp {remote_tmp} {BACKEND}:{dest}")
        
        # 4. Push to Frontend Assets (Public)
        print("\n[4] Updating Frontend Assets...")
        dest = "/home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz/js/ethiobiz_theme.js"
        run_cmd(client, f"docker cp {remote_tmp} {FRONTEND}:{dest}")

        # 5. Clear Cache / Reload
        print("\n[5] Reloading...")
        run_cmd(client, f"docker exec {FRONTEND} nginx -s reload 2>/dev/null || true")
        run_cmd(client, f"rm {remote_tmp}")
        
        print("\n" + "="*70)
        print("[SUCCESS] JS UPDATED! Sidebar should now collapse automatically.")
        print("="*70)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
