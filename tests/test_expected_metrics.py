"""Recompute all manuscript checkpoints and fail on any mismatch."""
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
cmd = [sys.executable, str(ROOT / "src" / "report" / "build_expected_metrics.py"), "--check"]
raise SystemExit(subprocess.run(cmd, cwd=ROOT).returncode)
