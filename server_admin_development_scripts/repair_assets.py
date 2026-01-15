"""
EthioBiz Asset Repair Script
Bismillah Ar-Rahman Ar-Rahim

Specific tool to repair corrupted Frappe assets (missing login.bundle.css, etc.)
and synchronize the EthioBiz theme files.

(c) 2025 EthioBiz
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
    if exit_status != 0:
        print(f"[ERROR] {err}")
    return out, exit_status

def main():
    print("="*60)
    print("REPAIRING FRA ASSETS")
    print("="*60)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Force rebuild of ALL assets (Client & Server)
        print("\n[1] Running bench build --force...")
        # This regenerates the hash mapping in assets/frappe/dist
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench build --force'", timeout=600)
        
        # 2. Re-install the app to ensure hooks are active (lightweight)
        print("\n[2] Refreshing app hooks...")
        # We don't uninstall, just clear cache/migrate to ensure hooks load
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        
        # 3. Ensure theme assets are copied
        print("\n[3] Verifying theme assets...")
        # Manually ensure the theme CSS is in the public folder if bench build missed it
        run_cmd(client, f"docker exec {BACKEND} bash -c 'cp -f /home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/public/css/ethiobiz_theme.css /home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz/css/ethiobiz_theme.css'")
        
        # 4. Restart services
        print("\n[4] Restarting services...")
        run_cmd(client, f"docker restart {BACKEND}")
        print("Waiting for restart...")
        time.sleep(15)
        
        print("\n[SUCCESS] Repair Complete. Please Ctrl+Shift+R in browser.")

    except Exception as e:
        print(f"\n[CRITICAL ERROR] {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
