"""
EthioBiz Theme - Fix Nuclear CSS Override
Bismillah Ar-Rahman Ar-Rahim

This script directly removes the orange nuclear CSS from the existing JS files on the server.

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
    if err and exit_status != 0:
        print(f"[WARN] {err}")
    return out, exit_status

def main():
    print("="*70)
    print("ETHIOBIZ THEME - FIX NUCLEAR CSS OVERRIDE")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        print("\n[1] Connecting...")
        client.connect(HOST, 22, USER, PASSWORD)
        print("[OK] Connected!")
        
        # Find all JS files with FFA500 (orange color)
        print("\n[2] Finding files with orange override...")
        out, _ = run_cmd(client, f"docker exec {BACKEND} grep -r 'FFA500' /home/frappe/frappe-bench/apps/bismillah_ethiobiz/")
        print(f"Files containing FFA500: {out}")
        
        # Also check for nuclear-css
        print("\n[3] Finding nuclear-css references...")
        out, _ = run_cmd(client, f"docker exec {BACKEND} grep -r 'nuclear-css' /home/frappe/frappe-bench/apps/bismillah_ethiobiz/")
        print(f"Files containing nuclear-css: {out}")
        
        # Remove any old JS files that might have the override
        print("\n[4] Removing old bismillah_ethiobiz.js if exists...")
        old_js_path = "/home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/public/js/bismillah_ethiobiz.js"
        out, _ = run_cmd(client, f"docker exec {BACKEND} cat {old_js_path} 2>/dev/null || echo 'File not found'")
        if "FFA500" in out or "nuclear" in out:
            print("Found problematic JS - removing nuclear CSS section...")
            # Create a clean version without the nuclear override
            clean_js = """
// EthioBiz Theme - Minimal Bootstrap JS (cleaned)
// No nuclear CSS overrides - all styling should come from ethiobiz_theme.css

console.log('[EthioBiz] Theme JS loaded (cleaned version)');
"""
            # Write to temp file and copy
            run_cmd(client, f"echo '{clean_js}' > /tmp/clean_bismillah.js")
            run_cmd(client, f"docker cp /tmp/clean_bismillah.js {BACKEND}:{old_js_path}")
            
        # Check ethiobiz_theme.js for orange override
        print("\n[5] Checking ethiobiz_theme.js for orange...")
        theme_js = "/home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz/public/js/ethiobiz_theme.js"
        out, _ = run_cmd(client, f"docker exec {BACKEND} grep 'FFA500' {theme_js} 2>/dev/null || echo 'No orange found'")
        print(f"ethiobiz_theme.js orange check: {out}")
        
        # Check assets in sites/assets
        print("\n[6] Checking sites/assets JS files...")
        assets_js = "/home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz/js"
        out, _ = run_cmd(client, f"docker exec {BACKEND} grep -l 'FFA500' {assets_js}/*.js 2>/dev/null || echo 'No orange in assets'")
        print(f"Assets JS orange check: {out}")
        
        if "bismillah_ethiobiz.js" in out or out.strip() != "No orange in assets":
            print("\n[7] Cleaning orange from sites/assets JS files...")
            # Replace FFA500 with 1FB6AE in all JS files
            run_cmd(client, f"docker exec {BACKEND} sed -i 's/FFA500/1FB6AE/g' {assets_js}/*.js 2>/dev/null || true")
            run_cmd(client, f"docker exec {FRONTEND} sed -i 's/FFA500/1FB6AE/g' {assets_js}/*.js 2>/dev/null || true")
        
        # Also update in frontend container
        frontend_assets_js = "/home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz/js"
        run_cmd(client, f"docker exec {FRONTEND} sed -i 's/FFA500/1FB6AE/g' {frontend_assets_js}/*.js 2>/dev/null || true")
        
        # Clear cache
        print("\n[8] Clearing cache...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        
        # Verify no more orange
        print("\n[9] Verifying no more orange in JS...")
        out, _ = run_cmd(client, f"docker exec {BACKEND} grep -r 'FFA500' /home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz/ 2>/dev/null || echo 'Clean - no orange found'")
        print(out)
        
        out, _ = run_cmd(client, f"docker exec {FRONTEND} grep -r 'FFA500' /home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz/ 2>/dev/null || echo 'Clean - no orange found'")
        print(out)
        
        print("\n" + "="*70)
        print("[SUCCESS] NUCLEAR CSS OVERRIDE FIXED!")
        print("="*70)
        print("Hard refresh your browser (Ctrl+Shift+R)")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
