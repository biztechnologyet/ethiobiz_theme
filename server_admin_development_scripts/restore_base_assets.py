"""
Restore Base Assets
"""
import paramiko
import sys

HOSt = "128.140.82.215"
USER = "root"
PASSWORD = "bizTECHNOLOGY@123"
BACKEND = "bismallah_ethiobiz_inshaallah-backend-1"

def run_cmd(client, cmd):
    print(f"\n>>> {cmd[:100]}...")
    stdin, stdout, stderr = client.exec_command(cmd)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    return out

def main():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOSt, 22, USER, PASSWORD)
    
    print("Restoring base Frappe assets...")
    # Explicitly build frappe app to generate login.bundle.css
    run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench build --app frappe --force'")
    
    # Check if it exists now
    out = run_cmd(client, f"docker exec {BACKEND} find /home/frappe/frappe-bench/sites/assets -name 'login.bundle.css*'")
    print("\n--- Check login.bundle.css ---")
    print(out)
    
    # Fix permissions
    run_cmd(client, f"docker exec {BACKEND} chown -R frappe:frappe /home/frappe/frappe-bench/sites/assets")
    
    # Clear cache
    run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
    
    client.close()

if __name__ == "__main__":
    main()
