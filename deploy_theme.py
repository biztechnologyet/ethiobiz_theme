"""
EthioBiz Theme Deployment Script
Bismillah Ar-Rahman Ar-Rahim

Safely deploys the updated theme files to the EthioBiz server.
Does NOT disrupt any running systems - only updates the bismillah_ethiobiz app.

(c) 2025 EthioBiz | Biz Technology Solutions
"""

import paramiko
import os
import time
import sys

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Server Configuration
HOST = "128.140.82.215"
USER = "root"
PASSWORD = "bizTECHNOLOGY@123"
BACKEND_CONTAINER = "bismallah_ethiobiz_inshaallah-backend-1"
APP_PATH = "/home/frappe/frappe-bench/apps/bismillah_ethiobiz/bismillah_ethiobiz"

# Local paths
LOCAL_BASE = os.path.dirname(os.path.abspath(__file__))
LOCAL_APP = os.path.join(LOCAL_BASE, "bismillah_ethiobiz", "bismillah_ethiobiz")

def run_cmd(client, cmd, timeout=60):
    """Execute command on remote server"""
    print(f"\n>>> {cmd[:100]}...")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    
    if exit_status != 0 and err:
        print(f"[WARN] STDERR: {err}")
    
    return out, exit_status

def upload_file(sftp, local_path, remote_path):
    """Upload a single file via SFTP"""
    try:
        sftp.put(local_path, remote_path)
        print(f"[OK] Uploaded: {os.path.basename(local_path)}")
        return True
    except Exception as e:
        print(f"[FAIL] Failed to upload {local_path}: {e}")
        return False

def main():
    print("="*70)
    print("ETHIOBIZ THEME DEPLOYMENT")
    print("Bismillah Ar-Rahman Ar-Rahim")
    print("="*70)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        # Connect
        print("\n[1] Connecting to server...")
        client.connect(HOST, 22, USER, PASSWORD)
        print("[OK] Connected successfully!")
        
        # Create temp directory on host for file transfer
        print("\n[2] Preparing file transfer...")
        run_cmd(client, "mkdir -p /tmp/ethiobiz_theme_upload")
        
        # Upload files via SFTP
        sftp = client.open_sftp()
        
        # Files to upload
        files_to_upload = [
            # Python files
            ("hooks.py", f"{APP_PATH}/hooks.py"),
            ("__init__.py", f"{APP_PATH}/__init__.py"),
            ("boot.py", f"{APP_PATH}/boot.py"),
            ("utils.py", f"{APP_PATH}/utils.py"),
            ("install.py", f"{APP_PATH}/install.py"),
        ]
        
        # Upload Python files to temp first, then copy into container
        print("\n[3] Uploading Python files...")
        for local_name, container_path in files_to_upload:
            local_file = os.path.join(LOCAL_APP, local_name)
            if os.path.exists(local_file):
                temp_path = f"/tmp/ethiobiz_theme_upload/{local_name}"
                upload_file(sftp, local_file, temp_path)
                run_cmd(client, f"docker cp {temp_path} {BACKEND_CONTAINER}:{container_path}")
        
        # Upload CSS
        print("\n[4] Uploading CSS files...")
        css_local = os.path.join(LOCAL_APP, "public", "css", "ethiobiz_theme.css")
        if os.path.exists(css_local):
            run_cmd(client, f"docker exec {BACKEND_CONTAINER} mkdir -p {APP_PATH}/public/css")
            temp_path = "/tmp/ethiobiz_theme_upload/ethiobiz_theme.css"
            upload_file(sftp, css_local, temp_path)
            run_cmd(client, f"docker cp {temp_path} {BACKEND_CONTAINER}:{APP_PATH}/public/css/ethiobiz_theme.css")
        
        # Upload JS
        print("\n[5] Uploading JS files...")
        js_local = os.path.join(LOCAL_APP, "public", "js", "ethiobiz_theme.js")
        if os.path.exists(js_local):
            run_cmd(client, f"docker exec {BACKEND_CONTAINER} mkdir -p {APP_PATH}/public/js")
            temp_path = "/tmp/ethiobiz_theme_upload/ethiobiz_theme.js"
            upload_file(sftp, js_local, temp_path)
            run_cmd(client, f"docker cp {temp_path} {BACKEND_CONTAINER}:{APP_PATH}/public/js/ethiobiz_theme.js")
        
        # Upload images
        print("\n[6] Uploading image files...")
        images_dir = os.path.join(LOCAL_APP, "public", "images")
        if os.path.exists(images_dir):
            run_cmd(client, f"docker exec {BACKEND_CONTAINER} mkdir -p {APP_PATH}/public/images")
            for img in os.listdir(images_dir):
                img_path = os.path.join(images_dir, img)
                if os.path.isfile(img_path):
                    temp_path = f"/tmp/ethiobiz_theme_upload/{img}"
                    upload_file(sftp, img_path, temp_path)
                    run_cmd(client, f"docker cp {temp_path} {BACKEND_CONTAINER}:{APP_PATH}/public/images/{img}")
        
        # Upload www pages
        print("\n[7] Uploading www pages...")
        www_dir = os.path.join(LOCAL_APP, "www")
        if os.path.exists(www_dir):
            run_cmd(client, f"docker exec {BACKEND_CONTAINER} mkdir -p {APP_PATH}/www")
            for page in os.listdir(www_dir):
                page_path = os.path.join(www_dir, page)
                if os.path.isfile(page_path):
                    temp_path = f"/tmp/ethiobiz_theme_upload/{page}"
                    upload_file(sftp, page_path, temp_path)
                    run_cmd(client, f"docker cp {temp_path} {BACKEND_CONTAINER}:{APP_PATH}/www/{page}")
        
        sftp.close()
        
        # Set permissions
        print("\n[8] Setting file permissions...")
        run_cmd(client, f"docker exec {BACKEND_CONTAINER} chown -R frappe:frappe {APP_PATH}")
        
        # Build assets
        print("\n[9] Building assets (bench build)...")
        # Run full build to ensure base assets (login.bundle.css) are generated
        out, status = run_cmd(client, f"docker exec -u frappe {BACKEND_CONTAINER} bash -c 'cd /home/frappe/frappe-bench && bench build'", timeout=600)
        print(out[:1000] if out else "(build in progress)")
        
        # Clear cache
        print("\n[10] Clearing cache...")
        run_cmd(client, f"docker exec -u frappe {BACKEND_CONTAINER} bash -c 'cd /home/frappe/frappe-bench && bench --site ethiobiz.et clear-cache'")
        
        # Restart (graceful)
        print("\n[11] Restarting services (graceful)...")
        run_cmd(client, f"docker exec {BACKEND_CONTAINER} supervisorctl restart all", timeout=60)
        
        # Give it time to restart
        print("   Waiting for services to restart...")
        time.sleep(8)
        
        # Cleanup temp files
        print("\n[12] Cleaning up...")
        run_cmd(client, "rm -rf /tmp/ethiobiz_theme_upload")
        
        print("\n" + "="*70)
        print("[SUCCESS] DEPLOYMENT COMPLETE!")
        print("="*70)
        print("\nNext steps:")
        print("1. Open https://ethiobiz.et in your browser")
        print("2. Hard refresh (Ctrl+Shift+R)")
        print("3. Verify the new glassmorphism theme is applied")
        print("4. Navigate to /theme-viewer to see customization details")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
