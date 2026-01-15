"""
EthioBiz Theme - Complete Reinstall
Bismillah Ar-Rahman Ar-Rahim

Uninstalls and reinstalls the app completely to fix asset issues.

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
    print("COMPLETE APP REINSTALL")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Uninstall app
        print("\n[1] Uninstalling app...")
        out, err, _ = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et uninstall-app bismillah_ethiobiz --yes --force'")
        print(out[:500] if out else "Uninstalled")
        
        time.sleep(2)
        
        # 2. Reinstall app
        print("\n[2] Reinstalling app...")
        out, err, _ = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et install-app bismillah_ethiobiz --force'")
        print(out[:500] if out else "Installed")
        
        # 3. Build assets
        print("\n[3] Building assets...")
        out, err, status = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench build'", timeout=300)
        if status == 0:
            print("[SUCCESS] Assets built")
        
        # 4. Clear cache
        print("\n[4] Clearing cache...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-website-cache'")
        
        # 5. Restart
        print("\n[5] Restarting services...")
        run_cmd(client, f"docker restart {BACKEND}")
        print("Waiting for restart...")
        time.sleep(15)
        
        # 6. Verify
        print("\n[6] Verifying assets...")
        http_css, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/css/ethiobiz_theme.css")
        http_js, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/js/ethiobiz_theme.js")
        http_logo, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/images/ethiobiz_logo.png")
        
        print(f"CSS: {http_css}, JS: {http_js}, Logo: {http_logo}")
        
        if http_css == "200" and http_js == "200" and http_logo == "200":
            print("\n" + "="*70)
            print("[SUCCESS] ALL ASSETS WORKING!")
            print("="*70)
        else:
            print("\n[WARN] Assets still 404 - will run manual deployment")
            
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
