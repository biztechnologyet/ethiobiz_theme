"""
EthioBiz Theme - Final System Restart
Bismillah Ar-Rahman Ar-Rahim

Restarts backend completely to reload hooks.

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

def run_cmd(client, cmd, timeout=60):
    print(f"\n>>> {cmd[:100]}...")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    print("="*70)
    print("FINAL SYSTEM RESTART")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Stop all services
        print("\n[1] Stopping all services...")
        run_cmd(client, f"docker exec {BACKEND} supervisorctl stop all")
        time.sleep(2)
        
        # 2. Clear cache one more time
        print("\n[2] Clearing cache...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        
        # 3. Start all services
        print("\n[3] Starting all services...")
        run_cmd(client, f"docker exec {BACKEND} supervisorctl start all")
        time.sleep(5)
        
        # 4. Check status
        print("\n[4] Checking service status...")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} supervisorctl status")
        print(out)
        
        # 5. Test page load
        print("\n[5] Testing page load...")
        time.sleep(3)
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s http://localhost:8000/app/home | head -n 20")
        if "<!DOCTYPE html>" in out:
            print("[SUCCESS] Pages are loading!")
        else:
            print("[WARN] Page load issue")
            
        print("\n" + "="*70)
        print("[COMPLETE] SYSTEM RESTARTED")
        print("="*70)
        print("\nPlease test:")
        print("1. https://ethiobiz.et/login")
        print("2. https://ethiobiz.et/app/home")
        print("3. https://ethiobiz.et/app/dobiz")
        print("\nHard refresh (Ctrl+Shift+R) on each page!")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
