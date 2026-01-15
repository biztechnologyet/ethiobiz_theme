"""
EthioBiz Theme - App Installer
Bismillah Ar-Rahman Ar-Rahim

Installs the missing bismillah_ethiobiz app.

(c) 2025 EthioBiz | Biz Technology Solutions
"""

import paramiko
import sys
import time

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOST = "128.140.82.215"
USER = "root"
PASSWORD = "bizTECHNOLOGY@123"
BACKEND = "bismallah_ethiobiz_inshaallah-backend-1"

def run_cmd(client, cmd, timeout=300):
    print(f"\n>>> {cmd[:100]}...")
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
        
        # 1. Install pip package first (ensure it's in environment)
        print("\n[1] Installing app package via pip...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && /home/frappe/frappe-bench/env/bin/pip install -e apps/bismillah_ethiobiz'")
        
        # 2. Install App on Site
        print("\n[2] Installing app on ethiobiz.et...")
        out, err, status = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et install-app bismillah_ethiobiz'")
        print(out)
        if err: print(f"[WARN] {err}")
        
        # 3. Clear Cache
        print("\n[3] Clearing Cache...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        
        # 4. Verify Install
        print("\n[4] Verifying Installation...")
        out, _, _ = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et list-apps'")
        print(out)
        
        # 5. Asset Redeploy (Safe measure)
        # Note: bench install-app might overwrite assets, so let's check
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
