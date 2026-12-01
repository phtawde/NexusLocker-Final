# File: run_tests.py
# Description: Run the service test suites in separate Python processes.
# Author: NexusLocker project team (individual author unlisted)

from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
failed = False

for service in ["accounts", "orders"]:
    print(f"\nTesting {service}", flush=True)

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "unittest",
            "discover",
            "-s", "tests",
            "-p", "*_test.py",
            "-v",
        ],
        cwd=root / "services" / service,
    )

    if result.returncode != 0:
        failed = True

sys.exit(1 if failed else 0)