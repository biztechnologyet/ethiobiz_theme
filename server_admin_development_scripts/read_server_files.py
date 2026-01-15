"""
EthioBiz Theme - Read Server Files
Bismillah Ar-Rahman Ar-Rahim

Reads hooks.py and theme-viewer.html from the server.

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
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        paths = [
            "/home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/hooks.py",
            "/home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/www/theme-viewer.html"
        ]
        
        for path in paths:
            print(f"\n--- Content of {path} ---")
            out, err, status = run_cmd(client, f"docker exec {BACKEND} cat {path}")
            if status == 0:
                print(out)
            else:
                print(f"Error reading {path}: {err}")
                
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
