"""
EthioBiz Theme - Fix Login Page Assets
Bismillah Ar-Rahman Ar-Rahim

Fixes broken logo and CSS on login page.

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
    print("="*70)
    print("FIXING LOGIN PAGE ASSETS")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        # 1. Check if logo exists
        print("\n[1] Checking logo file...")
        out, _, status = run_cmd(client, f"docker exec {BACKEND} ls -lh /home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/public/images/ethiobiz_logo.png")
        if status == 0:
            print(f"[OK] Logo exists: {out}")
        else:
            print("[ERROR] Logo file not found!")
        
        # 2. Check login page HTML
        print("\n[2] Checking login page HTML...")
        out, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s http://localhost:8000/login | head -n 100")
        
        # Check for CSS link
        if "ethiobiz_theme.css" in out:
            print("[OK] CSS is linked")
        else:
            print("[WARN] CSS not linked in login page")
        
        # Check for logo path
        if "ethiobiz_logo" in out or "logo" in out:
            print("[INFO] Logo reference found")
        else:
            print("[WARN] No logo reference in HTML")
        
        # 3. Test asset URLs
        print("\n[3] Testing asset URLs...")
        
        # Test logo
        http_logo, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/images/ethiobiz_logo.png")
        print(f"Logo: {http_logo}")
        
        # Test CSS
        http_css, _, _ = run_cmd(client, f"docker exec {BACKEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8000/assets/bismillah_ethiobiz/css/ethiobiz_theme.css")
        print(f"CSS: {http_css}")
        
        # 4. Check website settings for logo
        print("\n[4] Checking Frappe website settings...")
        cmd = f"""docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et console << EOF
import frappe
frappe.connect()
ws = frappe.get_doc("Website Settings")
print("App Logo:", ws.app_logo if hasattr(ws, "app_logo") else "Not set")
print("Brand HTML:", ws.brand_html[:100] if hasattr(ws, "brand_html") and ws.brand_html else "Not set")
EOF'"""
        out, _, _ = run_cmd(client, cmd, timeout=30)
        print(out)
        
        # 5. Force update website settings
        print("\n[5] Updating website settings with EthioBiz logo...")
        cmd = f"""docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et console << EOF
import frappe
frappe.connect()
ws = frappe.get_doc("Website Settings")
ws.app_logo = "/assets/bismillah_ethiobiz/images/ethiobiz_logo.png"
ws.app_name = "EthioBiz"
ws.save()
frappe.db.commit()
print("Website settings updated!")
EOF'"""
        out, _, _ = run_cmd(client, cmd, timeout=30)
        print(out)
        
        # 6. Clear cache
        print("\n[6] Clearing cache...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-website-cache'")
        
        print("\n" + "="*70)
        print("[COMPLETE] Please refresh login page (Ctrl+Shift+R)")
        print("="*70)
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
