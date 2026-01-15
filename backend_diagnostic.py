"""
EthioBiz Theme - Deep Backend Diagnostic
Bismillah Ar-Rahman Ar-Rahim

Checks installed apps, file presence, and hooks configuration.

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

def run_cmd(client, cmd, timeout=30):
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    print("="*70)
    print("BACKEND DIAGNOSTIC")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Check Installed Apps
        print("\n[1] Installed Apps:")
        out, _, _ = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et list-apps'")
        print(out)
        
        # 2. Check File Presence (Backend)
        print("\n[2] Checking backend asset files:")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} ls -laR /home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz")
        print(out[:500])
        
        # 3. Check Hooks Content
        print("\n[3] Checking hooks.py content:")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} cat /home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/hooks.py")
        if "app_include_css" in out:
            print("[OK] hooks.py seems to have config")
        else:
            print("[WARN] hooks.py might be empty/wrong")
            
        print("\n[4] Checking sites/ethiobiz.et/site_config.json:")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} cat /home/frappe/frappe-bench/sites/ethiobiz.et/site_config.json")
        print(out)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
