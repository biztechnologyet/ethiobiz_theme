"""
EthioBiz Theme - Fix Frontend Assets
Bismillah Ar-Rahman Ar-Rahim

Forcefully syncs assets from backend to frontend by deleting old folders first.
Solves the "stale assets" or "nested folder" issue.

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
FRONTEND = "bismallah_ethiobiz_inshaallah-frontend-1"

def run_cmd(client, cmd, timeout=300):
    print(f"\n>>> {cmd[:100]}...")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    print("="*70)
    print("FIXING FRONTEND ASSET SYNC")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Check for nested folder (Diagnostic)
        print("\n[1] Checking for nested 'frappe/frappe'...")
        out, _, status = run_cmd(client, f"docker exec {FRONTEND} ls -d /home/frappe/frappe-bench/sites/assets/frappe/frappe")
        if status == 0:
            print(f"[WARN] Nested folder FOUND: {out}")
            print("This confirms why previous copy failed to update!")
        else:
            print("[INFO] No nested folder found.")
            
        # 2. Cleanup Frontend (Delete old folders)
        print("\n[2] Cleaning up frontend assets...")
        run_cmd(client, f"docker exec {FRONTEND} rm -rf /home/frappe/frappe-bench/sites/assets/frappe")
        run_cmd(client, f"docker exec {FRONTEND} rm -rf /home/frappe/frappe-bench/sites/assets/erpnext")
        
        # 3. Copy Fresh from Backend
        # We assume /tmp/core_assets was deleted, so pull from backend again to be safe
        print("\n[3] Preparing backend export...")
        run_cmd(client, "rm -rf /tmp/core_assets && mkdir -p /tmp/core_assets")
        
        print("   Copying 'frappe' from backend...")
        run_cmd(client, f"docker cp {BACKEND}:/home/frappe/frappe-bench/sites/assets/frappe /tmp/core_assets/")
        
        print("   Copying 'erpnext' from backend...")
        run_cmd(client, f"docker cp {BACKEND}:/home/frappe/frappe-bench/sites/assets/erpnext /tmp/core_assets/")
        
        print("   Copying 'assets.json' from backend...")
        run_cmd(client, f"docker cp {BACKEND}:/home/frappe/frappe-bench/sites/assets/assets.json /tmp/core_assets/assets.json")

        # 4. Push to Frontend
        print("\n[4] Pushing to frontend...")
        # Note: If we cp /tmp/core_assets/frappe to .../sites/assets/, it creates .../sites/assets/frappe
        # Since we deleted .../sites/assets/frappe, this should work perfectly.
        
        print("   Pushing 'frappe'...")
        run_cmd(client, f"docker cp /tmp/core_assets/frappe {FRONTEND}:/home/frappe/frappe-bench/sites/assets/")
        
        print("   Pushing 'erpnext'...")
        run_cmd(client, f"docker cp /tmp/core_assets/erpnext {FRONTEND}:/home/frappe/frappe-bench/sites/assets/")
        
        print("   Pushing 'assets.json'...")
        run_cmd(client, f"docker cp /tmp/core_assets/assets.json {FRONTEND}:/home/frappe/frappe-bench/sites/assets/assets.json")
        
        # 5. Verify New File Exists
        target_hash = "FQKCMSCF" # Based on previous diagnostic
        print(f"\n[5] Verifying if hash {target_hash} exists in frontend...")
        out, _, _ = run_cmd(client, f"docker exec {FRONTEND} ls -la /home/frappe/frappe-bench/sites/assets/frappe/dist/css/ | grep {target_hash}")
        print(out)
        
        if target_hash in out:
            print("\n" + "="*70)
            print("[SUCCESS] CORRECT ASSETS SYNCED!")
            print("="*70)
        else:
            print("\n[ERROR] Still missing the specific hash file!")

        # 6. Set Permissions & Reload
        run_cmd(client, f"docker exec {FRONTEND} chmod -R 755 /home/frappe/frappe-bench/sites/assets")
        run_cmd(client, f"docker exec {FRONTEND} nginx -s reload 2>/dev/null || true")
        
        # Cleanup
        run_cmd(client, "rm -rf /tmp/core_assets")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
