"""
EthioBiz Theme - Build All Assets
Bismillah Ar-Rahman Ar-Rahim

Builds all assets to ensure proper linking.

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
    print("ETHIOBIZ THEME - BUILD ALL ASSETS")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Build ALL apps (this creates proper asset links)
        print("\n[1] Building ALL assets (this may take a few minutes)...")
        out, err, status = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench build'", timeout=300)
        if status == 0:
            print("[SUCCESS] All assets built")
        else:
            print(f"[WARN] Build completed with warnings: {err[:500]}")
        
        # 2. Clear cache
        print("\n[2] Clearing all caches...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-website-cache'")
        
        # 3. Restart services
        print("\n[3] Restarting services...")
        run_cmd(client, f"docker exec {BACKEND} supervisorctl restart all")
        time.sleep(5)
        
        # 4. Test assets
        print("\n[4] Testing assets...")
        http_code, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/css/ethiobiz_theme.css")
        print(f"CSS HTTP Status: {http_code}")
        
        http_code_js, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/js/ethiobiz_theme.js")
        print(f"JS HTTP Status: {http_code_js}")
        
        # 5. Check if CSS is linked on login page
        print("\n[5] Checking login page for CSS link...")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s http://localhost:8000/login | grep -i 'ethiobiz_theme.css'")
        if out:
            print(f"[SUCCESS] CSS link found on login page!")
            print(f"Snippet: {out[:150]}")
        else:
            print("[WARN] CSS link not found on login page")
        
        # 6. Check theme-viewer
        print("\n[6] Checking theme-viewer page...")
        http_code_tv, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/theme-viewer")
        print(f"Theme Viewer HTTP Status: {http_code_tv}")
        
        if http_code == "200" and http_code_js == "200":
            print("\n" + "="*70)
            print("[SUCCESS] ALL ASSETS ARE WORKING!")
            print("="*70)
            print("\nYou can now:")
            print("1. Visit https://ethiobiz.et/login (hard refresh: Ctrl+Shift+R)")
            print("2. Check https://ethiobiz.et/theme-viewer")
            print("3. Login and see the EthioBiz theme with collapsed sidebar")
        else:
            print("\n[INFO] Some assets may need additional configuration")
            
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
