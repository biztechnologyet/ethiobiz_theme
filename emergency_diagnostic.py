"""
EthioBiz Theme - Emergency Diagnostic
Bismillah Ar-Rahman Ar-Rahim

Checks what's currently deployed and if there are JS errors.

(c) 2025 EthioBiz | Biz Technology Solutions
"""

import paramiko
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOST = "128.140.82.215"
USER = "root"
PASSWORD = "bizTECHNOLOGY@123"
BACKEND = "bismallah_ethiobiz_inshaallah-backend-1"

def run_cmd(client, cmd, timeout=60):
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    print("="*70)
    print("EMERGENCY DIAGNOSTIC")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Check if JS file exists and is valid
        print("\n[1] Checking JS file syntax...")
        out, err, status = run_cmd(client, f"docker exec {BACKEND} node -c /home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/public/js/ethiobiz_theme.js")
        if status == 0:
            print("[OK] JS syntax is valid")
        else:
            print(f"[ERROR] JS syntax error: {err}")
        
        # 2. Check recent errors
        print("\n[2] Recent web errors...")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} tail -n 30 /home/frappe/frappe-bench/logs/web.error.log 2>/dev/null || echo 'No error log'")
        print(out[:1000])
        
        # 3. Check if assets are accessible
        print("\n[3] Testing asset accessibility...")
        http_js, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/js/ethiobiz_theme.js")
        http_css, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/css/ethiobiz_theme.css")
        print(f"JS: {http_js}, CSS: {http_css}")
        
        # 4. Check if app is still installed
        print("\n[4] Checking app installation...")
        out, _, _ = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et list-apps'")
        if "bismillah_ethiobiz" in out:
            print("[OK] App is installed")
        else:
            print("[ERROR] App not in list!")
        
        # 5. Test a simple page load
        print("\n[5] Testing page load...")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s http://localhost:8000/app/home | head -n 50")
        if "<!DOCTYPE html>" in out:
            print("[OK] Page loads HTML")
        else:
            print("[ERROR] Page not loading properly")
            
        # 6. Check for any recent changes
        print("\n[6] Last modified files in app...")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} find /home/frappe/frappe-bench/apps/bismillah_ethiobiz -type f -mmin -30 -ls")
        print(out if out else "No recent changes")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
