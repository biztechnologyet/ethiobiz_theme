"""
EthioBiz Theme - Targeted Core Asset Copy
Bismillah Ar-Rahman Ar-Rahim

Copies ONLY the specific files that are missing.
assets.json says:
website.bundle.css -> website.bundle.FQKCMSCF.css
login.bundle.css   -> login.bundle.AFOCVNZU.css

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
FRONTEND = "bismallah_ethiobiz_inshaallah-frontend-1"

def run_cmd(client, cmd, timeout=60):
    print(f"\n>>> {cmd[:100]}...")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    return out, err, exit_status

def main():
    print("="*70)
    print("TARGETED ASSET COPY")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # Files we need
        files = [
            "frappe/dist/css/website.bundle.FQKCMSCF.css",
            "frappe/dist/css/login.bundle.AFOCVNZU.css",
            "frappe/dist/css/desk.bundle.AXOU76RG.css",
            "erpnext/dist/css/erpnext-web.bundle.RE6XERFG.css"
        ]
        
        run_cmd(client, "mkdir -p /tmp/targeted_assets")
        
        for f in files:
            fname = f.split('/')[-1]
            print(f"\nProcessing {fname}...")
            
            # 1. Copy from Backend to Host
            src = f"/home/frappe/frappe-bench/sites/assets/{f}"
            print(f"   Pulling from backend: {src}")
            out, err, stat = run_cmd(client, f"docker cp {BACKEND}:{src} /tmp/targeted_assets/{fname}")
            if stat != 0:
                print(f"   [ERROR] Failed to pull: {err}")
                continue
                
            # 2. Copy from Host to Frontend
            dst = f"/home/frappe/frappe-bench/sites/assets/{f}"
            print(f"   Pushing to frontend: {dst}")
            out, err, stat = run_cmd(client, f"docker cp /tmp/targeted_assets/{fname} {FRONTEND}:{dst}")
            if stat != 0:
               print(f"   [ERROR] Failed to push: {err}")
            else:
               print("   [SUCCESS] Copied.")
               
        # 3. Verify
        print("\nVerifying...")
        run_cmd(client, f"docker exec {FRONTEND} ls -la /home/frappe/frappe-bench/sites/assets/frappe/dist/css/ | grep FQKCMSCF")
        
        # 4. Reload
        run_cmd(client, f"docker exec {FRONTEND} nginx -s reload 2>/dev/null || true")
        run_cmd(client, "rm -rf /tmp/targeted_assets")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
