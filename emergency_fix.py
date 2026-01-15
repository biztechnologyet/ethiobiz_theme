"""
EthioBiz Theme - Emergency Fix
Bismillah Ar-Rahman Ar-Rahim

Rebuilds assets and restarts everything to fix the crash.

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
    print("EMERGENCY FIX - REBUILDING EVERYTHING")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Build ALL assets (this is critical)
        print("\n[1] Building ALL assets (may take 2-3 minutes)...")
        out, err, status = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench build'", timeout=300)
        if status == 0:
            print("[SUCCESS] Build completed")
        else:
            print(f"[WARN] Build completed with warnings")
            print(err[:500] if err else "")
        
        # 2. Clear ALL caches
        print("\n[2] Clearing all caches...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-website-cache'")
        
        # 3. Restart ALL services
        print("\n[3] Restarting all services...")
        run_cmd(client, f"docker exec {BACKEND} supervisorctl restart all")
        time.sleep(5)
        
        # 4. Verify assets
        print("\n[4] Verifying assets...")
        http_js, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/js/ethiobiz_theme.js")
        http_css, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/css/ethiobiz_theme.css")
        
        print(f"JS: {http_js}, CSS: {http_css}")
        
        if http_js == "200" and http_css == "200":
            print("\n" + "="*70)
            print("[SUCCESS] SYSTEM RESTORED!")
            print("="*70)
            print("\nPlease:")
            print("1. Hard refresh browser (Ctrl+Shift+R)")
            print("2. Clear browser cache if needed")
            print("3. Test all pages")
        else:
            print("\n[WARN] Assets still not accessible - running manual deployment...")
            # If build didn't work, we need manual deployment
            print("Will need to run deploy_assets.py")
            
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
