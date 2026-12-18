#!/usr/bin/env python3
"""Start the bridge with a prepared environment and a real log.

pythonw has no console. A print during startup would kill it. Stdout and
stderr go to the log file before the bridge is loaded.
"""
from __future__ import annotations

import json
import os
import runpy
import sys
import traceback


def main() -> None:
    target = sys.argv[1]
    env_path = sys.argv[2]
    log_path = sys.argv[3] if len(sys.argv) > 3 else ""
    log = None
    if log_path:
        log = open(log_path, "a", encoding="utf-8", buffering=1)
        sys.stdout = log
        sys.stderr = log
        log.write("--- serve ---\n")
        log.flush()
    try:
        with open(env_path, encoding="utf-8") as handle:
            incoming = json.load(handle)
        if isinstance(incoming, dict):
            for key, value in incoming.items():
                if value is None:
                    continue
                os.environ[str(key)] = str(value)
        sys.argv = [target]
        runpy.run_path(target, run_name="__main__")
    except BaseException:
        traceback.print_exc(file=log or sys.stderr)
        raise


if __name__ == "__main__":
    main()
