#!/bin/sh
# Replay for the A7 resolution (about 45 s). Run from any directory.
set -e
cd "$(dirname "$0")"
PY=/opt/homebrew/bin/python3
$PY make_dup_files.py        # D1-D5 test files (deterministic; hashes printed)
$PY make_patched.py          # patched copy + repair.patch (hash-checked producer input)
$PY check_a7.py              # parts A-G; last line must be: RESULT: ALL CHECKS PASS
