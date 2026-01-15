"""
EthioBiz Theme - Frontend Verification
Bismillah Ar-Rahman Ar-Rahim

Checks if the specific missing CSS file exists in the frontend container.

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
FRONTEND = "bismallah_ethiobiz_inshaallah-frontend-1"

def run_cmd(client, cmd, timeout=30):
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    print("="*70)
    print("FRONTEND FILE CHECK")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # Check specific file
        target_file = "/home/frappe/frappe-bench/sites/assets/frappe/dist/css/website.bundle.FQKCMSCF.css"
        print(f"\n[1] Checking for specific hash file:\n{target_file}")
        
        out, _, status = run_cmd(client, f"docker exec {FRONTEND} ls -la {target_file}")
        if status == 0:
            print(f"[OK] File exists: {out}")
        else:
            print("[ERROR] File missing in frontend!")
            
        # List all files in that dir to see what IS there
        print("\n[2] Listing all files in that directory:")
        out, _, _ = run_cmd(client, f"docker exec {FRONTEND} ls -la /home/frappe/frappe-bench/sites/assets/frappe/dist/css/")
        print(out)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
