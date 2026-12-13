import subprocess
import sys


def test_ablation_and_failure_scripts_help():
    r1 = subprocess.run(
        [sys.executable, "scripts/run_ablations.py", "--help"],
        capture_output=True,
        text=True,
    )
    r2 = subprocess.run(
        [sys.executable, "scripts/collect_failures.py", "--help"],
        capture_output=True,
        text=True,
    )
    assert r1.returncode == 0
    assert r2.returncode == 0
