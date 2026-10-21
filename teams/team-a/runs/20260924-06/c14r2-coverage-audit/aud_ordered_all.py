#!/usr/bin/env python3
"""aud_ordered_all.py -- does any EXCLUDED orbit depend on the order-free job lookup?  Recompute, for all 21 constant
and 190 moving structures, the refined closure with an ORDER-SENSITIVE lookup (the job must list the (cell, sign)
pairs in the multiset's cell-enumeration order; for equal cells, in the order of the sign vector) in modes D, C,
using the AND verdict list aud_and_jobs.txt.  Own code.  Run from the worktree root."""
import itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aud_structs as ST
M = 'teams/team-a/runs/20260923-03/c14r2-merge'
def norm(r):
    r = tuple(r); return (r[0], '*', r[1], '*') if len(r) == 2 else r
AND = set(open(os.path.join(HERE, 'aud_and_jobs.txt')).read().split())
reps, _ = ST.const_orbits(); keys, _, _ = ST.moving_patterns()
cells = {(False, si): [tuple(c) for c in ST.const_cells([tuple(x) for x in r])[0]] for si, r in enumerate(reps)}
cells.update({(True, si): [tuple(c) for c in ST.moving_cells(k)[0]] for si, k in enumerate(keys)})
out = {}
for mode in ('D', 'C'):
    S = set()
    for lv in ['singles', 'pairs', 'cpairs', 'msingles', 'mpairs', 'mtriples', 'mcpairs', 'mctriples']:
        base = lv[1:] if lv.startswith('m') else lv
        if base in ('cpairs', 'ctriples') and mode == 'D':
            continue
        for r in json.load(open(os.path.join(M, 'certs', lv + '_summary.json'))):
            if r['job'] in AND:
                S.add((lv.startswith('m'), r['si'], tuple(zip([norm(x) for x in r['regions']], r['signs']))))
    opened = {}
    for (mv, si), cl in cells.items():
        n = 0
        for ms in itertools.combinations_with_replacement(cl, 3):
            for sg in itertools.product((1, -1), repeat=3):
                el = list(zip(ms, sg))
                if not any((mv, si, tuple(el[i] for i in I)) in S for k in (1, 2, 3) for I in itertools.combinations(range(3), k)):
                    n += 1; break
        if n:
            opened[('m' if mv else 'c') + str(si)] = n
    out[mode] = opened
print(json.dumps(out))
