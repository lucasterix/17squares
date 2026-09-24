#!/usr/bin/env python3
"""Compare the auditor's own cell lists (aud_structs.py) with the cell lists reported by kernel B in its
verify reports (data only: c14-merge/certs/verify.json and every c14r2-merge/kB_out/*.json), and with the
pattern list kernelB/w14_patterns.json (producer data) where readable.  Run from the worktree root."""
import ast, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import aud_structs as A
R = 'teams/team-a/runs'
reps, sizes = A.const_orbits()
keys, msz, raw = A.moving_patterns()
mine_c = {si: [tuple(c) for c in A.const_cells([tuple(x) for x in r])[0]] for si, r in enumerate(reps)}
mine_m = {si: [tuple(c) for c in A.moving_cells(k)[0]] for si, k in enumerate(keys)}
reports = [R + '/20260923-01/c14-merge/certs/verify.json'] + sorted(glob.glob(R + '/20260923-03/c14r2-merge/kB_out/*.json'))
bad = []
for p in reports:
    v = json.load(open(p))
    for e in v['closure']:
        si = e['si']
        h = tuple(sorted(tuple(x) for x in ast.literal_eval(e['holes'])))
        if h != tuple(reps[si]): bad.append((p, 'c', si, 'holes'))
        if [tuple(c) for c in e['cells']] != mine_c[si]: bad.append((p, 'c', si, 'cells'))
    for e in v.get('closure_moving', []):
        si = e['si']
        k = ast.literal_eval(e['holes'])
        k = (tuple(tuple(tuple(c) for c in g) for g in k[0]), tuple(tuple(c) for c in k[1]))
        if k != keys[si]: bad.append((p, 'm', si, 'key'))
        if [tuple(c) for c in e['cells']] != mine_m[si]:
            bad.append((p, 'm', si, 'cells', len(e['cells']), len(mine_m[si])))
    print(os.path.basename(p), 'const', len(v['closure']), 'moving', len(v.get('closure_moving', [])))
print('differences', len(bad), bad[:10])
# order-insensitive comparison too (cell order does not matter for the closure)
print('one-chain/two-chain', sum(1 for k in keys if len(k[0]) == 1), sum(1 for k in keys if len(k[0]) == 2))
print('orbit sizes const', sizes)
