"""
EthioBiz Theme - Complete App Installation
Bismillah Ar-Rahman Ar-Rahim

Adds app to apps.txt and installs it properly.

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
    print("="*70)
    print("ETHIOBIZ THEME - COMPLETE APP INSTALLATION")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Add to apps.txt
        print("\n[1] Adding bismillah_ethiobiz to apps.txt...")
        cmd = f"docker exec {BACKEND} bash -c 'echo bismillah_ethiobiz >> /home/frappe/frappe-bench/sites/apps.txt'"
        run_cmd(client, cmd)
        
        # Verify
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} cat /home/frappe/frappe-bench/sites/apps.txt")
        print(f"apps.txt now contains:\n{out}")
        
        # 2. Install pip package
        print("\n[2] Installing app package via pip...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && /home/frappe/frappe-bench/env/bin/pip install -e apps/bismillah_ethiobiz'")
        
        # 3. Install App on Site
        print("\n[3] Installing app on ethiobiz.et...")
        out, err, status = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et install-app bismillah_ethiobiz'")
        print(out)
        if err and "already installed" not in err.lower():
            print(f"[WARN] {err}")
        
        # 4. Build Assets
        print("\n[4] Building assets...")
        out, err, status = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench build --app bismillah_ethiobiz'", timeout=180)
        if status == 0:
            print("[SUCCESS] Assets built")
        else:
            print(f"[WARN] Build had issues: {err}")
        
        # 5. Clear Cache
        print("\n[5] Clearing Cache...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        
        # 6. Restart Services
        print("\n[6] Restarting services...")
        run_cmd(client, f"docker exec {BACKEND} supervisorctl restart all")
        time.sleep(5)
        
        # 7. Verify
        print("\n[7] Verifying Installation...")
        out, _, _ = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et list-apps'")
        print(out)
        
        if "bismillah_ethiobiz" in out:
            print("\n" + "="*70)
            print("[SUCCESS] APP INSTALLED SUCCESSFULLY!")
            print("="*70)
        else:
            print("\n[FAIL] App not showing in list")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
