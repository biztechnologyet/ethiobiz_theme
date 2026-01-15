"""
Diagnose Assets Structure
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
    out = stdout.read().decode().strip()
    return out

def main():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOSt, 22, USER, PASSWORD)
    
    print("Checking assets directory structure...")
    # List frappe/dist/css to see what files actually exist
    out = run_cmd(client, f"docker exec {BACKEND} ls -R /home/frappe/frappe-bench/sites/assets/frappe/dist/css")
    print("\n--- frappe/dist/css ---")
    print(out[:2000]) # truncated
    
    # Check if login.bundle.css exists anywhere
    out = run_cmd(client, f"docker exec {BACKEND} find /home/frappe/frappe-bench/sites/assets -name 'login.bundle.css*'")
    print("\n--- Find login.bundle.css ---")
    print(out)
    
    # Check if ethiobiz theme assets exist
    out = run_cmd(client, f"docker exec {BACKEND} ls -R /home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz")
    print("\n--- bismillah_ethiobiz assets ---")
    print(out)
    
    client.close()

if __name__ == "__main__":
    main()
