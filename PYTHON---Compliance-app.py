import subprocess
import os
import sys
from datetime import datetime

# --- Configuration ---

# Path to your project's requirements file.
# Change this to 'requirements.txt' if you have one, or a path to any file listing your dependencies.
REQUIREMENTS_FILE = "requirements.txt" 

# Directory for saving the compliance report.
REPORT_DIR = "compliance_reports"

# --- Main Functions ---

def run_safety_check(requirements_file):
    """
    Executes the 'safety check' command against the requirements file.
    Returns the raw output and the return code of the command.
    """
    print(f"🔬 Starting dependency security scan on {requirements_file}...")
    try:
        # The 'safety check' command will scan the packages in the requirements file
        # and compare them against the known vulnerability database.
        # --json flag ensures machine-readable output.
        result = subprocess.run(
            ['safety', 'check', '-r', requirements_file, '--json'],
            capture_output=True,
            text=True,
            check=False # Do not raise an exception on non-zero exit code (Safety uses non-zero for vulnerabilities)
        )
        print("✅ Scan complete.")
        return result.stdout, result.returncode
    except FileNotFoundError:
        print(f"❌ Error: 'safety' command not found. Ensure it is installed (`pip install safety`).")
        sys.exit(1)
    except Exception as e:
        print(f"❌ An unexpected error occurred during scan: {e}")
        sys.exit(1)

def generate_report(report_data, exit_code):
    """
    Generates a timestamped text report of the compliance check.
    """
    os.makedirs(REPORT_DIR, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_filename = os.path.join(REPORT_DIR, f"compliance_report_{timestamp}.txt")
    
    # Determine the compliance status based on the exit code
    status = "NON-COMPLIANT (Vulnerabilities Found)" if exit_code != 0 else "COMPLIANT (No Vulnerabilities)"
    
    report_content = f"""
*** Compliance Check Report ***
Generated: {timestamp}
Status: {status}
Requirements File Scanned: {REQUIREMENTS_FILE}
--------------------------------------------------

Raw Safety Check Output (JSON):
{report_data}
    """
    
    with open(report_filename, 'w') as f:
        f.write(report_content.strip())
        
    return report_filename, status

def main():
    """
    Main execution function.
    """
    # 1. Input Validation
    if not os.path.exists(REQUIREMENTS_FILE):
        print(f"❌ Error: Requirements file '{REQUIREMENTS_FILE}' not found.")
        print("Please create this file and list your Python dependencies (one per line) or update the 'REQUIREMENTS_FILE' variable.")
        sys.exit(1)
        
    # 2. Run Compliance Check
    json_output, exit_code = run_safety_check(REQUIREMENTS_FILE)
    
    # 3. Generate and Save Report
    report_path, status = generate_report(json_output, exit_code)
    
    # 4. Display Summary
    print("-" * 50)
    print("📋 Compliance Check Summary")
    print(f"Final Status: **{status}**")
    print(f"Report saved to: **{report_path}**")
    
    if exit_code != 0:
        print("\n**ACTION REQUIRED:** One or more vulnerable dependencies were found. Check the report for details and update your packages.")

if __name__ == "__main__":
    main()
