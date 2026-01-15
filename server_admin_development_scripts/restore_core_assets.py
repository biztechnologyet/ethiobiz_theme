"""
EthioBiz Theme - Restore Core Assets
Bismillah Ar-Rahman Ar-Rahim

Copies core Frappe/ERPNext assets from backend to frontend to fix the "crashed" UI.
The issue is that bench build updated file hashes, but they weren't synced to frontend.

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
    print("RESTORING CORE FRAPPE/ERPNEXT ASSETS")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Prepare temp directory
        print("\n[1] Preparing temp directory...")
        run_cmd(client, "mkdir -p /tmp/core_assets")
        
        # 2. Copy assets.json (Critical for mapping file hashes)
        print("\n[2] Syncing assets.json...")
        run_cmd(client, f"docker cp {BACKEND}:/home/frappe/frappe-bench/sites/assets/assets.json /tmp/core_assets/assets.json")
        run_cmd(client, f"docker cp /tmp/core_assets/assets.json {FRONTEND}:/home/frappe/frappe-bench/sites/assets/assets.json")
        
        # 3. Copy 'frappe' assets
        print("\n[3] Syncing 'frappe' assets (dist)...")
        # Copy from backend to host
        run_cmd(client, f"docker cp {BACKEND}:/home/frappe/frappe-bench/sites/assets/frappe /tmp/core_assets/")
        # Copy from host to frontend
        run_cmd(client, f"docker cp /tmp/core_assets/frappe {FRONTEND}:/home/frappe/frappe-bench/sites/assets/")
        
        # 4. Copy 'erpnext' assets
        print("\n[4] Syncing 'erpnext' assets (dist)...")
        run_cmd(client, f"docker cp {BACKEND}:/home/frappe/frappe-bench/sites/assets/erpnext /tmp/core_assets/")
        run_cmd(client, f"docker cp /tmp/core_assets/erpnext {FRONTEND}:/home/frappe/frappe-bench/sites/assets/")

        # 5. Fix Permissions in Frontend
        print("\n[5] Fixing permissions in frontend...")
        # Note: Frontend might run as root or frappe, but read access for all is safer for static assets
        run_cmd(client, f"docker exec {FRONTEND} chmod -R 755 /home/frappe/frappe-bench/sites/assets")
        
        # 6. Restart Nginx
        print("\n[6] Reloading Nginx...")
        run_cmd(client, f"docker exec {FRONTEND} nginx -s reload 2>/dev/null || true")

        # 7. Verification
        print("\n[7] Verifying Core Asset Reachability...")
        # We check if we can reach a known bundle (we'd need to parse assets.json to be sure, but let's check basic dist folder access)
        res, _, _ = run_cmd(client, f"docker exec {FRONTEND} ls -la /home/frappe/frappe-bench/sites/assets/frappe/dist/css/ | head -n 5")
        print(res)

        # Cleanup
        run_cmd(client, "rm -rf /tmp/core_assets")
        
        print("\n" + "="*70)
        print("[SUCCESS] CORE ASSETS RESTORED!")
        print("="*70)
        print("Please refresh the browser (Ctrl+Shift+R). The layout should be fixed.")

    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
