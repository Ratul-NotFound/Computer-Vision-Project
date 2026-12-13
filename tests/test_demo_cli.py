import subprocess
import sys


def test_demo_cli_help_exits_zero():
    res = subprocess.run(
        [sys.executable, "scripts/demo_cli.py", "--help"],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0
    assert "--video" in res.stdout
    assert "--line" in res.stdout
