import paramiko
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOSt = "128.140.82.215"
USER = "root"
PASSWORD = "bizTECHNOLOGY@123"
BACKEND = "bismallah_ethiobiz_inshaallah-backend-1"

def run_cmd(client, cmd):
    print(f"\n>>> {cmd[:100]}...")
    stdin, stdout, stderr = client.exec_command(cmd)
    
    # helper for streaming output
    while True:
        line = stdout.readline()
        if not line:
            break
        print(line.strip())
        
    exit_status = stdout.channel.recv_exit_status()
    err = stderr.read().decode().strip()
    if err:
        print(f"[STDERR] {err}")
        
    return exit_status

def main():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOSt, 22, USER, PASSWORD)
    
    print("Running verbose bench build for Frappe...")
    # Clean first
    run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && rm -rf sites/assets/frappe'")
    
    # Build verbose
    run_cmd(client, f"docker exec -u frappe {BACKEND} bash -c 'cd /home/frappe/frappe-bench && bench build --app frappe --verbose'")
    
    # Verify existence
    print("\nVerifying build output...")
    run_cmd(client, f"docker exec {BACKEND} ls -R /home/frappe/frappe-bench/sites/assets/frappe/dist/css")

    client.close()

if __name__ == "__main__":
    main()
