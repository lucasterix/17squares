#!/bin/sh
# Replay of every exact check of the shared-dependency audit (about 1 minute; Fraction arithmetic; no -O).
cd "$(dirname "$0")" || exit 1
PY=/opt/homebrew/bin/python3
$PY -B check_constants.py   | tail -1
$PY -B check_kappa_types.py | tail -1
$PY -B check_geometry.py    | tail -1
$PY -B check_versions.py    | tail -1
