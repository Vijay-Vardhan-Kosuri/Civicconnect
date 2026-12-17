#!/usr/bin/env python3
"""Developer 1 PR automation entrypoint for CivicConnect (odd PRs: 001, 003, ..., 119)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pr_automation_core import run_cli  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(run_cli(developer_id=1))
