#!/usr/bin/env python3
"""Guarded, source-hash validating replay of frozen paired pilot artifacts."""
if not __debug__:
 raise RuntimeError('Optimized Python (-O/-OO) is forbidden: all assertions must execute')
import argparse,hashlib,importlib.util,json,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(); ap.add_argument('run',choices=['run1','run_sign','run_quarter']); a=ap.parse_args()
out=ROOT/a.run
for rel,expected in json.loads((out/'sources.json').read_text()).items():
 if hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()!=expected: raise RuntimeError('source hash changed: '+rel)
script={'run1':'pilot.py','run_sign':'pilot_sign.py','run_quarter':'pilot_quarter.py'}[a.run]
spec=importlib.util.spec_from_file_location('frozen_pilot',ROOT/script); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print(json.dumps(m.verify(out),indent=2))
