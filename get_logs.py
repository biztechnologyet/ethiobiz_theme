"""
EthioBiz Theme - Get Server Logs
Bismillah Ar-Rahman Ar-Rahim

Fetches web and error logs from the Frappe backend container.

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
        
        print("\n=== WEB LOGS (Last 50 lines) ===")
        out, err, _ = run_cmd(client, f"docker exec {BACKEND} tail -n 50 /home/frappe/frappe-bench/logs/web.log")
        print(out if out else "No web logs.")
        
        print("\n=== FRAPPE ERROR LOGS (Recent) ===")
        out, err, _ = run_cmd(client, f"docker exec {BACKEND} tail -n 50 /home/frappe/frappe-bench/logs/frappe.log")
        print(out if out else "No frappe logs.")
        
        print("\n=== GUNICORN ERRORS ===")
        out, err, _ = run_cmd(client, f"docker exec {BACKEND} tail -n 50 /home/frappe/frappe-bench/logs/worker.error.log")
        print(out if out else "No worker error logs.")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
