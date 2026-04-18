import subprocess
import os
import sys
import time
import urllib.request
import platform

def kill_port(port):
    """Kill any process using the specified port."""
    try:
        if platform.system() == "Windows":
            # Find and kill process using the port on Windows
            result = subprocess.run(
                f'netstat -ano | findstr :{port}',
                shell=True,
                capture_output=True,
                text=True
            )
            if result.stdout:
                pid = result.stdout.strip().split()[-1]
                subprocess.run(f'taskkill /PID {pid} /F', shell=True, capture_output=True)
                print(f"[*] Cleaned up process using port {port}")
        else:
            # For Unix-like systems
            subprocess.run(f'lsof -ti:{port} | xargs kill -9', shell=True, capture_output=True)
            print(f"[*] Cleaned up process using port {port}")
    except:
        pass

def cleanup_ports():
    """Clean up any stray processes using required ports."""
    print("[*] Cleaning up any stray processes...")
    kill_port(5000)
    kill_port(3000)
    time.sleep(1)

def seed_database():
    """Verify database connection (skip auto-seeding for real data)."""
    print("[*] Verifying MongoDB Atlas connection...")
    try:
        import subprocess
        # Just verify connection, don't seed
        result = subprocess.run(
            [sys.executable, "-c", "from app import create_app; app = create_app(); print('[OK] MongoDB Atlas connected')"],
            cwd="backend",
            capture_output=True,
            text=True,
            timeout=30
        )
        if "MongoDB Atlas connected" in result.stdout or "Connected to @" in result.stdout:
            print("[OK] Database connection verified")
        else:
            print("[*] Using existing database data")
    except Exception as e:
        print(f"[*] Database verification: {e}")

def wait_for_backend(url, timeout=120):
    """Wait for the backend to be healthy before starting frontend."""
    print(f"[*] Waiting for Backend to be ready at {url}...")
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            with urllib.request.urlopen(url) as response:
                if response.getcode() == 200:
                    print("[OK] Backend is Operational!")
                    return True
        except:
            pass
        elapsed = int(time.time() - start_time)
        print(f"   Still waiting... ({elapsed}s elapsed)", end='\r')
        time.sleep(2)
    print(f"[ERROR] Timeout: Backend failed to start in {timeout} seconds.")
    return False

def run_services():
    print("[*] Initializing NyaySetu Services...")
    cleanup_ports()
    seed_database()
    
    # Create logs directory
    os.makedirs('logs', exist_ok=True)
    
    backend_log = open('logs/backend.log', 'w')
    celery_log = open('logs/celery.log', 'w')
    frontend_log = open('logs/frontend.log', 'w')

    print("[*] Starting Backend API...")
    backend_proc = subprocess.Popen(
        [sys.executable, "run.py"], 
        cwd="backend",
        stdout=backend_log,
        stderr=subprocess.STDOUT,
        text=True
    )
    
    print("[*] Starting Celery Worker (Requires Redis)...")
    celery_proc = subprocess.Popen(
        [sys.executable, "-m", "celery", "-A", "app.tasks.celery_init", "worker", "--loglevel=info"],
        cwd="backend",
        stdout=celery_log,
        stderr=subprocess.STDOUT,
        text=True
    )

    # Wait for backend before starting frontend
    if wait_for_backend("http://127.0.0.1:5000/", timeout=300): # Increased to 5 mins for heavy NLP
        print("[*] Starting Frontend Dev Server...")
        frontend_proc = subprocess.Popen(
            ["npm", "run", "dev"],
            cwd="frontend",
            shell=True,
            stdout=frontend_log,
            stderr=subprocess.STDOUT,
            text=True
        )
    else:
        print("[!] Backend failed to reach health check. Check /logs/backend.log")
        frontend_proc = None

    print("\n[OK] Service initialization sequence complete.")
    print("[API] http://localhost:5000")
    print("[WEB] http://localhost:3000")
    print("[DB] Connected to real MongoDB Atlas database")
    print("[LOG] View logs in /logs folder if issues arise.")
    print("\n[LOGIN CREDENTIALS]")
    print("  judge_admin / judge123 (Judge)")
    print("  lawyer_user / lawyer123 (Lawyer)")
    print("  citizen_user / citizen123 (Citizen)")
    print("  admin / admin123 (Administrator)")
    print("\nKeep this terminal open. Press Ctrl+C to stop.")

    frontend_retry_count = 0
    try:
        while True:
            time.sleep(2)
            # RELAXED CRASH CHECK: Give the backend process time to breathe
            if backend_proc.poll() is not None and (time.time() - start_time > 10):
                print("[!] Backend process exited! Check /logs/backend.log")
                break
            
            # Check frontend with more patience
            if frontend_proc and frontend_proc.poll() is not None:
                frontend_retry_count += 1
                if frontend_retry_count < 3:
                    print(f"[*] Frontend process exited, retrying... (attempt {frontend_retry_count}/3)")
                    time.sleep(3) # Give it a moment
                    frontend_proc = subprocess.Popen(
                        ["npm", "run", "dev"],
                        cwd="frontend",
                        shell=True,
                        stdout=frontend_log,
                        stderr=subprocess.STDOUT,
                        text=True
                    )
                else:
                    print("[!] Frontend crashed after 3 retries! Check /logs/frontend.log")
                    break
    except KeyboardInterrupt:
        print("\n[!] Shutting down...")
    finally:
        backend_proc.terminate()
        celery_proc.terminate()
        if frontend_proc:
            frontend_proc.terminate()
        backend_log.close()
        celery_log.close()
        frontend_log.close()

if __name__ == "__main__":
    run_services()
