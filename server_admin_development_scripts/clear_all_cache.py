"""
Aggressive Cache Clear
"""
import paramiko
import sys
import time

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
    
    print("Clearing ALL caches to fix hash mismatch...")
    
    # Clear Frappe Cache
    print("1. Bench clear-cache...")
    run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
    
    # Clear Website Cache explicitly
    print("2. Bench clear-website-cache...")
    run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-website-cache'")
    
    # Restart Redis (if possible via supervisor or direct) - usually handled by bench clear-cache but explicit restart helps
    print("3. Restarting Supervisor to flush memory...")
    run_cmd(client, f"docker exec {BACKEND} supervisorctl restart all")
    
    print("Waiting for services to come back up...")
    time.sleep(20)
    
    print("Cache clear complete. Please hard refresh browser.")
    
    client.close()

if __name__ == "__main__":
    main()
