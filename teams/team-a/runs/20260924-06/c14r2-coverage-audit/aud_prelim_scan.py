#!/usr/bin/env python3
"""aud_prelim_scan.py -- item 4: reconstruct kernel-A-only closure states DURING the fresh kc run.
The fresh kc records (seed_from absent) are appended to kc/kc_out/merged/coupled.jsonl in completion order.
For every prefix length p of the fresh records, kernel A's coupled/triple verdicts are the seeded ones superseded
by the first p fresh ones; kA_out pair verdicts are final (kA phase 1 finished 12:44 before kc).  Prints the
prefixes at which the kernel-A closure equals the quoted prelim state AC {4:10, 138:15}, AD open {4,111,120,138,185}.
Own code; reads only the merge's verdict files and summaries.  Run from the worktree root."""
import itertools, json, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import aud_structs as ST
M = 'teams/team-a/runs/20260923-03/c14r2-merge'
def norm(r):
    r = tuple(r); return (r[0], '*', r[1], '*') if len(r) == 2 else r
jobs = {}
for lv in ['msingles', 'mpairs', 'mtriples', 'mcpairs', 'mctriples']:
    for r in json.load(open(os.path.join(M, 'certs', lv + '_summary.json'))):
        jobs[r['job']] = (lv, r['si'], tuple(sorted(zip([norm(x) for x in r['regions']], r['signs']))))
kA = {}
for lv in ('msingles', 'mpairs'):
    for line in open(os.path.join(M, 'kA_out', lv + '.jsonl')):
        r = json.loads(line); kA[r['job']] = bool(r.get('checked')) and bool(r.get('complete')) and 'FAIL' not in r
recs = [json.loads(l) for l in open(os.path.join(M, 'kc', 'kc_out', 'merged', 'coupled.jsonl'))]
seeded = [r for r in recs if r.get('seed_from') is not None]
fresh = [r for r in recs if r.get('seed_from') is None]
keys, _, _ = ST.moving_patterns()
SIS = [4, 111, 120, 138, 185]
cells = {si: [tuple(c) for c in ST.moving_cells(keys[si])[0]] for si in SIS}
def state(p):
    v = {}
    for r in seeded + fresh[:p]:
        v[r['job']] = r['verdict'] == 'PASS'
    comp = {m: set() for m in 'DC'}
    for j, (lv, si, key) in jobs.items():
        if si not in cells: continue
        ok = kA.get(j, False) if lv in ('msingles', 'mpairs') else v.get(j, False)
        if not ok: continue
        comp['C'].add((si, key))
        if lv not in ('mcpairs', 'mctriples'): comp['D'].add((si, key))
    out = {}
    for m in 'DC':
        o = {}
        for si in SIS:
            n = 0
            for ms in itertools.combinations_with_replacement(cells[si], 3):
                for sg in itertools.product((1, -1), repeat=3):
                    el = list(zip(ms, sg))
                    if not any((si, tuple(sorted(el[i] for i in I))) in comp[m] for k in (1, 2, 3) for I in itertools.combinations(range(3), k)):
                        n += 1; break
            if n: o[si] = n
        out[m] = o
    return out
prev = None
hits = []
for p in range(len(fresh) + 1):
    st = state(p)
    if st != prev:
        print(p, fresh[p - 1]['job'] if p else '-', 'AD', st['D'], 'AC', st['C'])
        prev = st
    if st['C'] == {4: 10, 138: 15} and set(st['D']) == {4, 111, 120, 138, 185}:
        hits.append(p)
print('fresh records', len(fresh), 'prefixes matching the quoted prelim (AC {4:10,138:15}, AD {4,111,120,138,185}):',
      (min(hits), max(hits)) if hits else None)
