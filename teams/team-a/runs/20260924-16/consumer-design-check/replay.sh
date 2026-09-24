#!/bin/zsh
# Exact replay for consumer-design-check (Team A run 20260924-16, non-author check).  Own code, Fractions only.
# About 1 CPU-s.  Expected last line: CDC CHECK PASS  (54 PASS lines, 2 INFO lines, 0 FAIL).
cd "$(dirname "$0")"
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 cdc_check.py | tee out/cdc_check.log | tail -1
