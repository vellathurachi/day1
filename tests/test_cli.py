import subprocess
import sys


def test_atlas_version() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "atlas_copilot.cli", "--version"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "0.1.0" in result.stdout
