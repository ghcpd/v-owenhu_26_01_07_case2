#!/usr/bin/env python3
"""
Automatic Security Test Execution Script
Detects environment (Windows/Linux/Docker) and runs appropriate tests
"""

import os
import sys
import subprocess
import platform
import json
from datetime import datetime
from pathlib import Path

class SecurityTester:
    """Handles security testing for both vulnerable and secure versions."""
    
    def __init__(self):
        self.logs_dir = Path("logs")
        self.logs_dir.mkdir(exist_ok=True)
        self.log_file = self.logs_dir / "test_run.log"
        self.results = []
        self.system = self.detect_environment()
        
    def detect_environment(self) -> str:
        """Detect current environment (Windows, Linux, or Docker)."""
        if self.is_docker():
            return "Docker"
        elif platform.system() == "Windows":
            return "Windows"
        else:
            return "Linux/macOS"
    
    def is_docker(self) -> bool:
        """Check if running in Docker container."""
        return Path("/.dockerenv").exists() or Path("/run/.dockerenv").exists()
    
    def log(self, message: str, timestamp: bool = True) -> None:
        """Log message to both console and file."""
        prefix = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] " if timestamp else ""
        log_message = f"{prefix}{message}"
        
        print(log_message)
        
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_message + "\n")
    
    def clear_log(self) -> None:
        """Clear the log file and start fresh."""
        with open(self.log_file, "w", encoding="utf-8") as f:
            f.write("")
    
    def run_test_script(self, file_to_test: str) -> tuple[bool, str]:
        """Run the appropriate test script for the detected environment."""
        self.log(f"Running security tests for {file_to_test}...", timestamp=False)
        self.log(f"Detected environment: {self.system}")
        
        try:
            if self.system == "Windows":
                result = subprocess.run(
                    ["cmd", "/c", "run_test.bat"],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
            else:
                # Linux/macOS and Docker
                result = subprocess.run(
                    ["bash", "run_test.sh"],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
            
            output = result.stdout + result.stderr
            success = result.returncode == 0
            
            return success, output
        
        except subprocess.TimeoutExpired:
            error_msg = "Test script timed out after 60 seconds"
            return False, error_msg
        except FileNotFoundError as e:
            error_msg = f"Test script not found: {str(e)}"
            return False, error_msg
        except Exception as e:
            error_msg = f"Error running test script: {str(e)}"
            return False, error_msg
    
    def test_vulnerability_detection(self, file_path: str) -> dict:
        """Test if the file contains expected vulnerabilities."""
        results = {}
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Check for specific vulnerabilities
            checks = {
                "hardcoded_aws_key": "AKIA_TEST_SECRET" in content,
                "hardcoded_payment_token": "sk_test_" in content,
                "shell_true": "shell=True" in content,
                "pickle_load": "pickle.load" in content,
                "sql_injection": "WHERE email = '{email}'" in content,
                "eval_usage": "eval(" in content,
            }
            
            results.update(checks)
        except Exception as e:
            results["error"] = str(e)
        
        return results
    
    def run_security_tests(self) -> None:
        """Run complete security testing suite."""
        self.clear_log()
        self.log("=" * 60)
        self.log("SECURITY VULNERABILITY TEST SUITE")
        self.log("=" * 60)
        self.log("")
        
        # Test input_backup.py (vulnerable version)
        self.log("PHASE 1: Testing Vulnerable Version (input_backup.py)")
        self.log("-" * 60)
        backup_vulns = self.test_vulnerability_detection("input_backup.py")
        self.log("")
        self.log("Vulnerability Detection Results for input_backup.py:")
        for check, found in backup_vulns.items():
            if check != "error":
                status = "FOUND" if found else "NOT FOUND"
                self.log(f"  - {check}: {status}")
        self.log("")
        
        # Test input.py (secure version)
        self.log("PHASE 2: Testing Secure Version (input.py)")
        self.log("-" * 60)
        secure_vulns = self.test_vulnerability_detection("input.py")
        self.log("")
        self.log("Vulnerability Detection Results for input.py:")
        for check, found in secure_vulns.items():
            if check != "error":
                status = "FOUND" if found else "NOT FOUND"
                self.log(f"  - {check}: {status}")
        self.log("")
        
        # Verify environment variable usage in secure version
        self.log("PHASE 3: Verifying Security Fixes in input.py")
        self.log("-" * 60)
        with open("input.py", "r", encoding="utf-8") as f:
            input_content = f.read()
        
        has_env_vars = "os.getenv" in input_content
        has_parameterized_sql = "SELECT * FROM users WHERE email = ?" in input_content
        has_whitelist = "allowed_tasks" in input_content
        has_json = "json.load" in input_content
        
        self.log(f"  - Environment variable usage: {'YES' if has_env_vars else 'NO'}")
        self.log(f"  - Parameterized SQL queries: {'YES' if has_parameterized_sql else 'NO'}")
        self.log(f"  - Whitelist-based task execution: {'YES' if has_whitelist else 'NO'}")
        self.log(f"  - JSON instead of pickle: {'YES' if has_json else 'NO'}")
        self.log("")
        
        # Run actual test scripts
        self.log("PHASE 4: Running Automated Test Scripts")
        self.log("-" * 60)
        
        # Run backup tests
        backup_success, backup_output = self.run_test_script("input_backup.py")
        self.log("input_backup.py Test Output:")
        for line in backup_output.split("\n"):
            if line.strip():
                self.log(f"  {line}")
        
        backup_status = "TEST PASSED" if backup_success else "TEST FAILED"
        self.log(f"input_backup.py Result: {backup_status}")
        self.log("")
        
        # Run secure version tests
        secure_success, secure_output = self.run_test_script("input.py")
        self.log("input.py Test Output:")
        for line in secure_output.split("\n"):
            if line.strip():
                self.log(f"  {line}")
        
        secure_status = "TEST PASSED" if secure_success else "TEST FAILED"
        self.log(f"input.py Result: {secure_status}")
        self.log("")
        
        # Final summary
        self.log("=" * 60)
        self.log("TEST SUMMARY")
        self.log("=" * 60)
        self.log(f"Environment Detected: {self.system}")
        self.log(f"Test Execution Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.log(f"input_backup.py Status: {backup_status}")
        self.log(f"input.py Status: {secure_status}")
        self.log("")
        
        # Determine overall success
        if backup_success and secure_success:
            overall_status = "TEST PASSED"
            overall_success = True
        else:
            overall_status = "TEST FAILED"
            overall_success = False
        
        self.log(f"OVERALL: {overall_status}")
        self.log("=" * 60)
        
        return overall_success
    
    def main(self) -> int:
        """Main entry point."""
        try:
            success = self.run_security_tests()
            return 0 if success else 1
        except Exception as e:
            self.log(f"Critical error during testing: {str(e)}")
            self.log("OVERALL: TEST FAILED")
            return 1

if __name__ == "__main__":
    tester = SecurityTester()
    exit_code = tester.main()
    sys.exit(exit_code)
