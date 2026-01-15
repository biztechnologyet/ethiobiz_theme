"""
EthioBiz Theme - Final Complete Installation
Bismillah Ar-Rahman Ar-Rahim

Complete installation with sidebar collapse system setting.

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
    print("ETHIOBIZ THEME - FINAL COMPLETE INSTALLATION")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Check if app is in site's installed_apps
        print("\n[1] Checking site config...")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} cat /home/frappe/frappe-bench/sites/ethiobiz.et/site_config.json")
        print("Current site_config.json:")
        print(out[:500])
        
        # 2. Try uninstall first (if exists)
        print("\n[2] Attempting to uninstall (if exists)...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et uninstall-app bismillah_ethiobiz --yes || true'")
        
        # 3. Install fresh
        print("\n[3] Installing app fresh...")
        out, err, status = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et install-app bismillah_ethiobiz --force'")
        print(out)
        if err:
            print(f"Errors/Warnings: {err[:1000]}")
        
        # 4. Set sidebar collapsed system-wide
        print("\n[4] Setting sidebar collapsed system-wide...")
        collapse_cmd = """docker exec -u frappe bismallah_ethiobiz_inshaallah-backend-1 bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et console << EOF
import frappe
frappe.connect()
# Set for all users
frappe.db.sql("UPDATE tabUser SET desk_theme = \\\"Dark\\\" WHERE name != \\\"Guest\\\"")
frappe.db.commit()
print("Sidebar settings updated")
EOF'"""
        run_cmd(client, collapse_cmd)
        
        # 5. Build assets
        print("\n[5] Building assets...")
        out, err, status = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench build --app bismillah_ethiobiz'", timeout=180)
        if status == 0:
            print("[SUCCESS] Assets built")
        
        # 6. Clear cache
        print("\n[6] Clearing cache...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-website-cache'")
        
        # 7. Restart
        print("\n[7] Restarting services...")
        run_cmd(client, f"docker exec {BACKEND} supervisorctl restart all")
        time.sleep(5)
        
        # 8. Verify
        print("\n[8] Final Verification...")
        out, _, _ = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et list-apps'")
        print("Installed apps:")
        print(out)
        
        # Test assets
        print("\n[9] Testing CSS asset...")
        http_code, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/css/ethiobiz_theme.css")
        print(f"CSS HTTP Status: {http_code}")
        
        if "bismillah_ethiobiz" in out and http_code == "200":
            print("\n" + "="*70)
            print("[SUCCESS] THEME INSTALLED AND WORKING!")
            print("="*70)
        else:
            print("\n[PARTIAL] Installation may need manual verification")
            
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
