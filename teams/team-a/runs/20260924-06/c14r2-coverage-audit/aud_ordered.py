#!/usr/bin/env python3
"""aud_ordered.py -- item 3/4 side check: closure of constant si 12 and si 20 with an ORDER-SENSITIVE job lookup
(slot order = cell-enumeration order of the multiset; the job must list exactly those (cell, sign) in that order),
versus the order-free lookup.  Uses AND verdicts from aud_closure.py's inputs recomputed here minimally (kernel
verdicts: kA_out + kc for A, verify.json/kB_out for B; both complete).  Own code.  Run from the worktree root."""
import glob, itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aud_structs as ST
M = 'teams/team-a/runs/20260923-03/c14r2-merge'; BM = 'teams/team-a/runs/20260923-01/c14-merge'
def norm(r):
    r = tuple(r); return (r[0], '*', r[1], '*') if len(r) == 2 else r
d = json.load(open(os.path.join(HERE, 'aud_closure.json')))
assert d['log']['n_job_level_one_kernel_only'] == 0
# with zero one-kernel-only jobs, AND == kernel B verdicts; read kernel B (unchanged -> base, else views)
vb = json.load(open(BM + '/certs/verify.json'))['jobs']
newB = {}
for p in glob.glob(M + '/kB_out/*.json'):
    newB.update(json.load(open(p))['jobs'])
base = {}
for lv in ('singles', 'pairs', 'cpairs'):
    for r in json.load(open(f'{BM}/certs/{lv}_summary.json')):
        base[r['job']] = r
reps, _ = ST.const_orbits()
out = {}
for mode in ('D', 'C'):
    ordered, free = set(), set()
    for lv in ('singles', 'pairs', 'cpairs'):
        if lv == 'cpairs' and mode == 'D':
            continue
        for r in json.load(open(f'{M}/certs/{lv}_summary.json')):
            if r['si'] not in (12, 20):
                continue
            unch = base.get(r['job']) == r
            rec = vb.get(r['job']) if unch else newB.get(r['job'])
            if rec is None: rec = newB.get(r['job'])
            if not (rec and rec['checked'] and rec['complete']):
                continue
            el = tuple(zip([norm(x) for x in r['regions']], r['signs']))
            ordered.add((r['si'], el)); free.add((r['si'], tuple(sorted(el))))
    for si in (12, 20):
        cells = [tuple(c) for c in ST.const_cells([tuple(x) for x in reps[si]])[0]]
        for tag, S, key in (('ordered', ordered, lambda e: e), ('orderfree', free, lambda e: tuple(sorted(e)))):
            n = 0
            for ms in itertools.combinations_with_replacement(cells, 3):
                for sg in itertools.product((1, -1), repeat=3):
                    el = list(zip(ms, sg))
                    if not any((si, key(tuple(el[i] for i in I))) in S for k in (1, 2, 3) for I in itertools.combinations(range(3), k)):
                        n += 1; break
            out[f'{mode}_si{si}_{tag}'] = n
            # std rule (C14X s4 / closure_of style): some sub-multiset S (in enumeration order) closed for ALL its
            # sign vectors (a job, or for |S|>=2 a complete single of one member)
            def closed(Sm):
                for sg in itertools.product((1, -1), repeat=len(Sm)):
                    el = tuple(zip(Sm, sg))
                    if (si, key(el)) in S: continue
                    if len(Sm) >= 2 and any((si, key((e,))) in S for e in el): continue
                    return False
                return True
            n2 = sum(1 for ms in itertools.combinations_with_replacement(cells, 3)
                     if not any(closed(tuple(ms[i] for i in I)) for k in (1, 2, 3) for I in itertools.combinations(range(3), k)))
            out[f'{mode}_si{si}_{tag}_std'] = n2
print(json.dumps(out))
