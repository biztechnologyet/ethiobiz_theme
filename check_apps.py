"""
EthioBiz Theme - Final App Check
Bismillah Ar-Rahman Ar-Rahim

Checks apps.txt to ensure bismillah_ethiobiz is listed.

"""
import paramiko
import sys

# Windows console fix
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

HOST = "128.140.82.215"
USER = "root"
PASSWORD = "bizTECHNOLOGY@123"
BACKEND = "bismallah_ethiobiz_inshaallah-backend-1"

def main():
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(HOST, 22, USER, PASSWORD)
        
        cmd = f"docker exec {BACKEND} cat /home/frappe/frappe-bench/sites/apps.txt"
        print(f">>> {cmd}")
        stdin, stdout, stderr = client.exec_command(cmd)
        out = stdout.read().decode().strip()
        print(out)
        
        if "bismillah_ethiobiz" in out:
            print("SUCCESS: App found in apps.txt")
        else:
            print("ERROR: App missing from apps.txt")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
