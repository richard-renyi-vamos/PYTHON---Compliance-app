import subprocess
import os
import sys
import json
from datetime import datetime
from pathlib import Path

# ===============================================================
# 🔧 CONFIGURATION
# ===============================================================
# You can change these paths anytime depending on your setup.
REQUIREMENTS_FILE = "requirements.txt"   # The file that lists your dependencies.
REPORT_DIR = "compliance_reports"        # Folder to save the generated reports.

# ===============================================================
# 🧩 UTILITY FUNCTIONS
# ===============================================================

def print_colored(text, color_code):
    """Prints text in color (just to make the console output easier to spot)."""
    print(f"\033[{color_code}m{text}\033[0m")

def ensure_environment():
    """Checks that Safety CLI is installed, otherwise helps the user install it."""
    try:
        subprocess.run(["safety", "--version"], capture_output=True, text=True, check=True)
    except FileNotFoundError:
        print_colored("❌ The 'safety' tool isn't installed. Let's fix that!", "31")
        print("👉 Run this command first:")
        print_colored("pip install safety", "33")
        sys.exit(1)

# ===============================================================
# 🛡️ MAIN SECURITY SCAN FUNCTION
# ===============================================================

def run_safety_check(requirements_file):
    """
    Runs the 'safety check' command against your requirements file.
    It checks all listed packages for known vulnerabilities.
    Returns the raw JSON output and the command's exit code.
    """
    print_colored(f"🔍 Scanning dependencies from {requirements_file}...", "36")

    try:
        # Run the command quietly and capture everything (no crash on vulnerabilities)
        result = subprocess.run(
            ["safety", "check", "-r", requirements_file, "--json"],
            capture_output=True,
            text=True,
            check=False
        )

        print_colored("✅ Scan completed successfully.", "32")
        return result.stdout, result.returncode

    except Exception as e:
        print_colored(f"❌ Something went wrong while running the scan: {e}", "31")
        sys.exit(1)

# ===============================================================
# 📄 REPORT GENERATION FUNCTION
# ===============================================================

def generate_report(report_data, exit_code, scanned_file):
    """
    Creates a timestamped report containing:
    - Compliance status (OK or not OK)
    - Raw JSON scan results
    """
    Path(REPORT_DIR).mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = Path(REPORT_DIR) / f"compliance_report_{timestamp}.txt"

    # Determine the compliance status
    status = "✅ COMPLIANT (No Vulnerabilities Found)" if exit_code == 0 else "⚠️ NON-COMPLIANT (Vulnerabilities Detected)"

    # Try to pretty print JSON (if valid), otherwise just print raw
    try:
        parsed_json = json.loads(report_data)
        formatted_output = json.dumps(parsed_json, indent=4)
    except json.JSONDecodeError:
        formatted_output = report_data

    # Build the text content for the report
    report_content = f"""
*** COMPLIANCE REPORT ***
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Scanned File: {scanned_file}
Status: {status}
------------------------------------------------------------

Raw Safety Output:
{formatted_output}
"""

    with open(report_path, "w", encoding="utf-8") as file:
        file.write(report_content.strip())

    return report_path, status

# ===============================================================
# 🚀 MAIN ENTRY POINT
# ===============================================================

def main():
    """
    The central function that ties everything together:
    1. Verifies the environment.
    2. Runs the safety check.
    3. Generates and saves the report.
    4. Displays a friendly summary.
    """
    # Step 1: Verify that the requirements file exists
    if not os.path.exists(REQUIREMENTS_FILE):
        print_colored(f"❌ Could not find '{REQUIREMENTS_FILE}'.", "31")
        print("Please create one with your dependencies, or edit REQUIREMENTS_FILE to point to the correct file.")
        sys.exit(1)

    # Step 2: Ensure 'safety' is installed
    ensure_environment()

    # Step 3: Run the scan
    json_output, exit_code = run_safety_check(REQUIREMENTS_FILE)

    # Step 4: Generate report
    report_path, status = generate_report(json_output, exit_code, REQUIREMENTS_FILE)

    # Step 5: Display summary to the user
    print_colored("\n" + "=" * 55, "34")
    print_colored("📊  COMPLIANCE CHECK SUMMARY", "34")
    print_colored(f"Status: {status}", "33")
    print_colored(f"Report saved to: {report_path}", "32")
    print_colored("=" * 55 + "\n", "34")

    if exit_code != 0:
        print_colored("🚨 Action needed: Vulnerabilities found. Please review the report and update your packages.", "31")
    else:
        print_colored("🎉 All clear! Your dependencies look good and safe to use.", "32")

# ===============================================================
# 🏁 SCRIPT EXECUTION
# ===============================================================
if __name__ == "__main__":
    main()
