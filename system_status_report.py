import paramiko

HOST = "128.140.82.215"
USER = "root"
PASSWORD = "bizTECHNOLOGY@123"

def run_cmd(client, cmd):
    print(f"\n>>> {cmd[:80]}...")
    stdin, stdout, stderr = client.exec_command(cmd, timeout=30)
    stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    return out

def main():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        client.connect(HOST, 22, USER, PASSWORD)
        
        print("="*60)
        print("COMPREHENSIVE SERVER STATUS REPORT")
        print("="*60)
        
        # 1. Docker Containers
        print("\n[1] Docker Container Status:")
        print(run_cmd(client, "docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'"))
        
        # 2. Host Network Ports
        print("\n[2] Host Listening Ports:")
        print(run_cmd(client, "netstat -tuln | grep LISTEN"))
        
        # 3. Installed Apps on Site
        print("\n[3] Apps Installed on ethiobiz.et:")
        print(run_cmd(client, "docker exec -u frappe bismallah_ethiobiz_inshaallah-backend-1 bench --site ethiobiz.et list-apps"))
        
        # 4. Frontend Asset Check (Internal)
        print("\n[4] Internal Asset Access Check (Frontend Container):")
        # We try to get headers. if curl fails, we use wget or cat
        cmd = "docker exec bismallah_ethiobiz_inshaallah-frontend-1 curl -I http://localhost:8080/assets/bismillah_ethiobiz/css/ethiobiz_theme.css"
        out = run_cmd(client, cmd)
        print(f"Port 8080 Test: {out}")
        
        cmd = "docker exec bismallah_ethiobiz_inshaallah-frontend-1 curl -I http://localhost:80/assets/bismillah_ethiobiz/css/ethiobiz_theme.css"
        out = run_cmd(client, cmd)
        print(f"Port 80 Test: {out}")
        
        # 5. Check what Frappe Nginx is ACTUALLY using as config
        print("\n[5] Nginx Configuration Check:")
        # It's usually generated in sites/common_site_config.json or frappe-bench/config/nginx.conf
        # Let's check the generated nginx.conf content
        print("Checking /home/frappe/frappe-bench/config/nginx.conf inside container:")
        run_cmd(client, "docker exec bismallah_ethiobiz_inshaallah-frontend-1 cat /home/frappe/frappe-bench/config/nginx.conf | grep -A 5 'server {'")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
