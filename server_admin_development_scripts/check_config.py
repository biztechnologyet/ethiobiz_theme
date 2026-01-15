"""
Check Apps and Assets Config
"""
import paramiko
import sys
import json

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
    
    # Check apps.txt
    print("Checking apps.txt...")
    out = run_cmd(client, f"docker exec {BACKEND} cat /home/frappe/frappe-bench/sites/apps.txt")
    print("\n--- apps.txt ---")
    print(out)
    
    # Check assets.json
    print("\nChecking assets.json...")
    out = run_cmd(client, f"docker exec {BACKEND} cat /home/frappe/frappe-bench/sites/assets/assets.json")
    print("\n--- assets.json (Snippet) ---")
    try:
        assets = json.loads(out)
        # Check for login.bundle.css mapping
        if 'login.bundle.css' in assets:
            print(f"login.bundle.css MAPPED TO: {assets['login.bundle.css']}")
        else:
            print("login.bundle.css NOT FOUND in assets.json")
            
        # Print first 10 keys
        print("First 10 keys:", list(assets.keys())[:10])
    except:
        print("Could not parse JSON or file empty.")
        print(out[:500])

    client.close()

if __name__ == "__main__":
    main()
