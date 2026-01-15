"""
Bismillah - Explore the current EthioBiz Theme App structure on the server
This script is READ-ONLY and will not modify any running systems
"""
import paramiko

HOST = "128.140.82.215"
USER = "root"
PASSWORD = "bizTECHNOLOGY@123"
BACKEND_CONTAINER = "bismallah_ethiobiz_inshaallah-backend-1"

def run_cmd(client, cmd, timeout=30):
    print(f"\n>>> {cmd[:100]}...")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
    stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    if err:
        print(f"STDERR: {err}")
    return out

def main():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        print("="*70)
        print("ETHIOBIZ THEME APP EXPLORATION (READ-ONLY)")
        print("="*70)
        
        # 1. Check if bismillah_ethiobiz app exists
        print("\n[1] APP DIRECTORY STRUCTURE:")
        app_path = "/home/frappe/frappe-bench/apps/bismillah_ethiobiz"
        out = run_cmd(client, f"docker exec {BACKEND_CONTAINER} ls -la {app_path}/bismillah_ethiobiz/")
        print(out)
        
        # 2. Check hooks.py content
        print("\n[2] HOOKS.PY CONTENT:")
        hooks_path = f"{app_path}/bismillah_ethiobiz/hooks.py"
        out = run_cmd(client, f"docker exec {BACKEND_CONTAINER} cat {hooks_path}")
        print(out)
        
        # 3. Check public directory structure
        print("\n[3] PUBLIC ASSETS STRUCTURE:")
        out = run_cmd(client, f"docker exec {BACKEND_CONTAINER} find {app_path}/bismillah_ethiobiz/public -type f 2>/dev/null || echo 'No public directory'")
        print(out)
        
        # 4. Check CSS files
        print("\n[4] CSS FILES CONTENT:")
        css_path = f"{app_path}/bismillah_ethiobiz/public/css"
        out = run_cmd(client, f"docker exec {BACKEND_CONTAINER} ls -la {css_path} 2>/dev/null || echo 'No CSS directory'")
        print(out)
        
        css_files = run_cmd(client, f"docker exec {BACKEND_CONTAINER} find {css_path} -name '*.css' -type f 2>/dev/null || echo ''")
        if css_files and 'No' not in css_files:
            for css_file in css_files.split('\n'):
                if css_file.strip():
                    print(f"\n--- Content of {css_file} ---")
                    out = run_cmd(client, f"docker exec {BACKEND_CONTAINER} cat {css_file}")
                    print(out[:3000] if len(out) > 3000 else out)  # Limit output
        
        # 5. Check JS files
        print("\n[5] JS FILES:")
        js_path = f"{app_path}/bismillah_ethiobiz/public/js"
        out = run_cmd(client, f"docker exec {BACKEND_CONTAINER} ls -la {js_path} 2>/dev/null || echo 'No JS directory'")
        print(out)
        
        js_files = run_cmd(client, f"docker exec {BACKEND_CONTAINER} find {js_path} -name '*.js' -type f 2>/dev/null || echo ''")
        if js_files and 'No' not in js_files:
            for js_file in js_files.split('\n'):
                if js_file.strip():
                    print(f"\n--- Content of {js_file} ---")
                    out = run_cmd(client, f"docker exec {BACKEND_CONTAINER} cat {js_file}")
                    print(out[:3000] if len(out) > 3000 else out)
        
        # 6. Check DocType definitions
        print("\n[6] DOCTYPE DEFINITIONS:")
        doctype_path = f"{app_path}/bismillah_ethiobiz/ethiobiz_theme"
        out = run_cmd(client, f"docker exec {BACKEND_CONTAINER} ls -la {doctype_path} 2>/dev/null || echo 'No DocType directory'")
        print(out)
        
        # 7. Check site_config.json for installed_apps
        print("\n[7] SITE CONFIG (installed_apps):")
        out = run_cmd(client, f"docker exec {BACKEND_CONTAINER} cat /home/frappe/frappe-bench/sites/ethiobiz.et/site_config.json")
        print(out)
        
        # 8. Check templates
        print("\n[8] TEMPLATES:")
        templates_path = f"{app_path}/bismillah_ethiobiz/templates"
        out = run_cmd(client, f"docker exec {BACKEND_CONTAINER} find {templates_path} -type f 2>/dev/null || echo 'No templates'")
        print(out)
        
        # 9. Check www folder for pages
        print("\n[9] WWW PAGES:")
        www_path = f"{app_path}/bismillah_ethiobiz/www"
        out = run_cmd(client, f"docker exec {BACKEND_CONTAINER} find {www_path} -type f 2>/dev/null || echo 'No www pages'")
        print(out)
        
        # 10. Check current assets in frontend container
        print("\n[10] FRONTEND ASSET BUILD STATUS:")
        out = run_cmd(client, f"docker exec bismallah_ethiobiz_inshaallah-frontend-1 ls -la /home/frappe/frappe-bench/sites/assets/bismillah_ethiobiz/ 2>/dev/null || echo 'No built assets'")
        print(out)
        
        print("\n" + "="*70)
        print("EXPLORATION COMPLETE - NO CHANGES MADE")
        print("="*70)
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        client.close()

if __name__ == "__main__":
    main()
