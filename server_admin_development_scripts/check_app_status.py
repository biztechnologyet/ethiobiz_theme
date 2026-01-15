"""
EthioBiz Theme - Diagnostic
Bismillah Ar-Rahman Ar-Rahim

Checks installed apps and restarts bench.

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
        
        # 1. Apps List
        print("\n[1] Listing Apps...")
        out, err, status = run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et list-apps'")
        print(out)
        
        # 2. Check apps.txt
        print("\n[2] Checking apps.txt...")
        out, err, status = run_cmd(client, f"docker exec {BACKEND} cat /home/frappe/frappe-bench/sites/apps.txt")
        print(out)
        
        # 3. Check if bismillah_ethiobiz is in compiled pycache of hooks
        # (Hard to check directly, but we can check if the module is importable)
        print("\n[3] Checking if module is importable...")
        cmd = f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et shell --command \"import bismillah_ethiobiz; print(bismillah_ethiobiz.__file__)\"'"
        out, err, status = run_cmd(client, cmd)
        print(out if status == 0 else f"Import Error: {err}")

        # 4. Force Restart
        print("\n[4] Force Restarting Bench...")
        run_cmd(client, f"docker exec {BACKEND} supervisorctl reload")
        # Wait a bit
        import time
        time.sleep(5)
        run_cmd(client, f"docker exec {BACKEND} supervisorctl status")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
