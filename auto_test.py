import os
import platform
import subprocess
import datetime

def detect_environment():
    system = platform.system()
    if system == 'Windows':
        return 'windows'
    elif system in ['Linux', 'Darwin']:
        return 'unix'
    else:
        return 'unknown'

def run_test(env):
    if env == 'windows':
        cmd = ['run_test.bat']
    elif env == 'unix':
        cmd = ['bash', 'run_test.sh']
    else:
        raise ValueError("Unsupported environment")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0, result.stdout + result.stderr

def main():
    os.makedirs('logs', exist_ok=True)
    log_file = 'logs/test_run.log'
    
    with open(log_file, 'a') as log:
        timestamp = datetime.datetime.now().isoformat()
        log.write(f"[{timestamp}] Starting auto test\n")
        
        env = detect_environment()
        log.write(f"[{timestamp}] Detected environment: {env}\n")
        
        try:
            success, output = run_test(env)
            log.write(f"[{timestamp}] Test output:\n{output}\n")
            status = "TEST PASSED" if success else "TEST FAILED"
            log.write(f"[{timestamp}] {status}\n")
        except Exception as e:
            log.write(f"[{timestamp}] Error: {e}\n")
            log.write(f"[{timestamp}] TEST FAILED\n")

if __name__ == '__main__':
    main()