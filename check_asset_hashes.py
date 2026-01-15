"""
EthioBiz Theme - Asset Hash Diagnostic
Bismillah Ar-Rahman Ar-Rahim

Checks assets.json and physical files to solve the 404 mystery.

(c) 2025 EthioBiz | Biz Technology Solutions
"""

import paramiko
import sys
import json

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOST = "128.140.82.215"
USER = "root"
PASSWORD = "bizTECHNOLOGY@123"
BACKEND = "bismallah_ethiobiz_inshaallah-backend-1"

def run_cmd(client, cmd, timeout=30):
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    print("="*70)
    print("ASSET HASH DIAGNOSTIC")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Read assets.json from backend
        print("\n[1] Reading assets.json...")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} cat /home/frappe/frappe-bench/sites/assets/assets.json")
        try:
            assets_map = json.loads(out)
            website_css = assets_map.get('website.bundle.css')
            login_css = assets_map.get('login.bundle.css')
            print(f"assets.json says website.bundle.css -> {website_css}")
            print(f"assets.json says login.bundle.css   -> {login_css}")
        except:
            print(f"[ERROR] Could not parse assets.json: {out[:100]}")
            website_css = None
            login_css = None
            
        # 2. Check for physical file existence (what assets.json claims)
        if website_css:
            path = f"/home/frappe/frappe-bench/sites/assets/{website_css}"
            print(f"\n[2] Checking file existence: {path}")
            out, _, status = run_cmd(client, f"docker exec {BACKEND} ls -la {path}")
            if status == 0:
                print(f"[OK] File exists: {out}")
            else:
                print(f"[ERROR] File missing! This is the problem.")
                
        # 3. Check what files actually exist in dist/css
        print("\n[3] Listing actual files in dist/css:")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} ls -la /home/frappe/frappe-bench/sites/assets/frappe/dist/css/ | grep bundle")
        print(out)
        
        # 4. Check HTML output to see what it's requesting
        print("\n[4] Requesting HTML to see what link is generated:")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s http://localhost:8000/login | grep 'login.bundle'")
        print(f"Generated HTML link: {out.strip()}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
