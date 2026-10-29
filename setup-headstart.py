#!/usr/bin/env python3
"""Entry the published setup zip already calls. The installer lives in setup/."""
import os
import sys
from pathlib import Path

target = Path(__file__).resolve().parent / "setup" / "setup-headstart.py"
if not target.is_file():
    raise SystemExit(f"Missing {target}")
os.execv(sys.executable, [sys.executable, str(target), *sys.argv[1:]])
