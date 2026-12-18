#!/usr/bin/env python3
"""Start the bridge with a prepared environment and no console window.

Win32_Process.Create does not take an environment block. This loader applies
the env file, then runs calendar-bridge.py as __main__.
"""
from __future__ import annotations

import json
import os
import runpy
import sys


def main() -> None:
    target = sys.argv[1]
    env_path = sys.argv[2]
    with open(env_path, encoding="utf-8") as handle:
        incoming = json.load(handle)
    if isinstance(incoming, dict):
        for key, value in incoming.items():
            if value is None:
                continue
            os.environ[str(key)] = str(value)
    sys.argv = [target]
    runpy.run_path(target, run_name="__main__")


if __name__ == "__main__":
    main()
