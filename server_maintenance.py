"""
EthioBiz Theme - Server Maintenance
Bismillah Ar-Rahman Ar-Rahim

Runs bench migrate and checks utility files.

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

def run_cmd(client, cmd, timeout=180):
    print(f"\n>>> {cmd[:100]}...")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Run Migrate
        print("\n[1] Running bench migrate...")
        out, err, status = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et migrate'")
        print(out if out else "(No output)")
        if err: print(f"[WARN] {err}")
        
        # 2. Check utils.py
        print("\n[2] Checking utils.py...")
        path = "/home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/utils.py"
        out, err, status = run_cmd(client, f"docker exec {BACKEND} cat {path}")
        print(out if status == 0 else f"Error: {err}")
        
        # 3. Check boot.py
        print("\n[3] Checking boot.py...")
        path = "/home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/boot.py"
        out, err, status = run_cmd(client, f"docker exec {BACKEND} cat {path}")
        print(out if status == 0 else f"Error: {err}")
        
        # 4. Clear Cache
        print("\n[4] Clearing cache...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
