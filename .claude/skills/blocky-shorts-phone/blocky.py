#!/usr/bin/env python3
"""blocky-shorts-phone launcher: python blocky.py <command> <project> [options]  (python blocky.py --help)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(errors='backslashreplace')
    except Exception:
        pass
from blockyphone.cli import main

if __name__ == '__main__':
    sys.exit(main())
