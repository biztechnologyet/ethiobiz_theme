"""
EthioBiz Theme - Manual Asset Deployment Script
Bismillah Ar-Rahman Ar-Rahim

This script manually copies assets to the frontend container's assets directory
to ensure CSS/JS files are served correctly.

(c) 2025 EthioBiz | Biz Technology Solutions
"""

import paramiko
import os
import time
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
APP_PATH = "/home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz"
ASSETS_PATH = "/home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz"

LOCAL_BASE = os.path.dirname(os.path.abspath(__file__))
LOCAL_APP = os.path.join(LOCAL_BASE, "bismillah_ethiobiz", "bismillah_ethiobiz")

def run_cmd(client, cmd, timeout=60):
    print(f"\n>>> {cmd[:100]}...")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    if err and exit_status != 0:
        print(f"[WARN] {err}")
    return out, exit_status

def upload_file(sftp, local_path, remote_path):
    try:
        sftp.put(local_path, remote_path)
        print(f"[OK] Uploaded: {os.path.basename(local_path)}")
        return True
    except Exception as e:
        print(f"[FAIL] {local_path}: {e}")
        return False

def main():
    print("="*70)
    print("ETHIOBIZ THEME - MANUAL ASSET DEPLOYMENT")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        print("\n[1] Connecting...")
        client.connect(HOST, 22, USER, PASSWORD)
        print("[OK] Connected!")
        
        sftp = client.open_sftp()
        
        # Create temp upload dir
        run_cmd(client, "mkdir -p /tmp/ethiobiz_assets")
        
        # Upload CSS
        print("\n[2] Uploading CSS to temp...")
        css_local = os.path.join(LOCAL_APP, "public", "css", "ethiobiz_theme.css")
        if os.path.exists(css_local):
            upload_file(sftp, css_local, "/tmp/ethiobiz_assets/ethiobiz_theme.css")
        
        # Upload JS
        print("\n[3] Uploading JS to temp...")
        js_local = os.path.join(LOCAL_APP, "public", "js", "ethiobiz_theme.js")
        if os.path.exists(js_local):
            upload_file(sftp, js_local, "/tmp/ethiobiz_assets/ethiobiz_theme.js")
            
        # Upload images
        print("\n[4] Uploading images to temp...")
        images_dir = os.path.join(LOCAL_APP, "public", "images")
        if os.path.exists(images_dir):
            for img in os.listdir(images_dir):
                img_path = os.path.join(images_dir, img)
                if os.path.isfile(img_path):
                    upload_file(sftp, img_path, f"/tmp/ethiobiz_assets/{img}")
        
        sftp.close()
        
        # Create directories in both containers
        print("\n[5] Creating asset directories in containers...")
        
        # Backend - apps directory
        run_cmd(client, f"docker exec {BACKEND} mkdir -p {APP_PATH}/public/css")
        run_cmd(client, f"docker exec {BACKEND} mkdir -p {APP_PATH}/public/js")
        run_cmd(client, f"docker exec {BACKEND} mkdir -p {APP_PATH}/public/images")
        run_cmd(client, f"docker exec {BACKEND} mkdir -p {APP_PATH}/www")
        
        # Backend - sites assets directory (this is key for web pages!)
        run_cmd(client, f"docker exec {BACKEND} mkdir -p {ASSETS_PATH}/css")
        run_cmd(client, f"docker exec {BACKEND} mkdir -p {ASSETS_PATH}/js")
        run_cmd(client, f"docker exec {BACKEND} mkdir -p {ASSETS_PATH}/images")
        
        # Frontend - sites assets directory
        run_cmd(client, f"docker exec {FRONTEND} mkdir -p {ASSETS_PATH}/css")
        run_cmd(client, f"docker exec {FRONTEND} mkdir -p {ASSETS_PATH}/js")
        run_cmd(client, f"docker exec {FRONTEND} mkdir -p {ASSETS_PATH}/images")
        
        # Copy assets to backend apps directory
        print("\n[6] Copying to backend apps directory...")
        run_cmd(client, f"docker cp /tmp/ethiobiz_assets/ethiobiz_theme.css {BACKEND}:{APP_PATH}/public/css/")
        run_cmd(client, f"docker cp /tmp/ethiobiz_assets/ethiobiz_theme.js {BACKEND}:{APP_PATH}/public/js/")
        for img in ["ethiobiz_logo.png", "atmospheric_bg.png"]:
            run_cmd(client, f"docker cp /tmp/ethiobiz_assets/{img} {BACKEND}:{APP_PATH}/public/images/ 2>/dev/null || true")
        
        # Copy assets to backend sites/assets directory
        print("\n[7] Copying to backend sites/assets directory...")
        run_cmd(client, f"docker cp /tmp/ethiobiz_assets/ethiobiz_theme.css {BACKEND}:{ASSETS_PATH}/css/")
        run_cmd(client, f"docker cp /tmp/ethiobiz_assets/ethiobiz_theme.js {BACKEND}:{ASSETS_PATH}/js/")
        for img in ["ethiobiz_logo.png", "atmospheric_bg.png"]:
            run_cmd(client, f"docker cp /tmp/ethiobiz_assets/{img} {BACKEND}:{ASSETS_PATH}/images/ 2>/dev/null || true")
        
        # Copy assets to frontend container
        print("\n[8] Copying to frontend sites/assets directory...")
        run_cmd(client, f"docker cp /tmp/ethiobiz_assets/ethiobiz_theme.css {FRONTEND}:{ASSETS_PATH}/css/")
        run_cmd(client, f"docker cp /tmp/ethiobiz_assets/ethiobiz_theme.js {FRONTEND}:{ASSETS_PATH}/js/")
        for img in ["ethiobiz_logo.png", "atmospheric_bg.png"]:
            run_cmd(client, f"docker cp /tmp/ethiobiz_assets/{img} {FRONTEND}:{ASSETS_PATH}/images/ 2>/dev/null || true")
        
        # Verify assets in frontend
        print("\n[9] Verifying assets in frontend...")
        out, _ = run_cmd(client, f"docker exec {FRONTEND} ls -la {ASSETS_PATH}/")
        print(out)
        out, _ = run_cmd(client, f"docker exec {FRONTEND} ls -la {ASSETS_PATH}/css/")
        print(out)
        
        # Test CSS accessibility via curl
        print("\n[10] Testing CSS accessibility...")
        out, _ = run_cmd(client, f"docker exec {FRONTEND} curl -s -o /dev/null -w '%{{http_code}}' http://localhost:8080/assets/bismillah_ethiobiz/css/ethiobiz_theme.css")
        print(f"HTTP Status for CSS: {out}")
        
        # Clear cache
        print("\n[11] Clearing cache...")
        run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        
        # Restart frontend nginx
        print("\n[12] Restarting nginx in frontend...")
        run_cmd(client, f"docker exec {FRONTEND} nginx -s reload 2>/dev/null || true")
        
        # Cleanup
        run_cmd(client, "rm -rf /tmp/ethiobiz_assets")
        
        print("\n" + "="*70)
        print("[SUCCESS] ASSET DEPLOYMENT COMPLETE!")
        print("="*70)
        print("\nAssets are now in both backend and frontend containers.")
        print("Please hard refresh your browser (Ctrl+Shift+R)")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
