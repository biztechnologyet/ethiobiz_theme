"""
EthioBiz Theme - Quick JS Update
Bismillah Ar-Rahman Ar-Rahim

Updates only the JS file with error handling.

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

LOCAL_BASE = os.path.dirname(os.path.abspath(__file__))
LOCAL_JS = os.path.join(LOCAL_BASE, "bismillah_ethiobiz", "bismillah_ethiobiz", "public", "js", "ethiobiz_theme.js")

def run_cmd(client, cmd, timeout=60):
    print(f"\n>>> {cmd[:100]}...")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    print("="*70)
    print("ETHIOBIZ THEME - QUICK JS FIX")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        sftp = client.open_sftp()
        
        # Upload JS
        print("\n[1] Uploading fixed JS...")
        sftp.put(LOCAL_JS, "/tmp/ethiobiz_theme.js")
        print("[OK] Uploaded")
        
        sftp.close()
        
        # Copy to all locations
        print("\n[2] Deploying to backend apps...")
        run_cmd(client, f"docker cp /tmp/ethiobiz_theme.js {BACKEND}:/home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/public/js/")
        
        print("\n[3] Deploying to backend assets...")
        run_cmd(client, f"docker cp /tmp/ethiobiz_theme.js {BACKEND}:/home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz/js/")
        
        print("\n[4] Deploying to frontend assets...")
        run_cmd(client, f"docker cp /tmp/ethiobiz_theme.js {FRONTEND}:/home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz/js/")
        
        # Clear cache
        print("\n[5] Clearing cache...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        
        # Reload nginx
        print("\n[6] Reloading nginx...")
        run_cmd(client, f"docker exec {FRONTEND} nginx -s reload 2>/dev/null || true")
        
        # Cleanup
        run_cmd(client, "rm /tmp/ethiobiz_theme.js")
        
        print("\n" + "="*70)
        print("[SUCCESS] JS FIXED AND DEPLOYED!")
        print("="*70)
        print("\nHard refresh your browser (Ctrl+Shift+R) on ethiobiz.et")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
