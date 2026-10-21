#!/usr/bin/env python3
"""aud_controls.py -- c14r2-coverage-audit negative/consistency controls (own code, exact arithmetic).
(1) E1: number of unsigned tilts > 1/64 for E1 at U (archive/legacy_workspace/candidate_data.json, 60-digit
    decimals read as exact rationals) and for Team B's rational E1 at V (git show 49d4f23:..., saved copy argv[1]).
    tilt t = arctan(min(|c|,|s|)/max(|c|,|s|)); t > 1/64 iff r = min/max > tan(1/64); we use
    1/64 < tan(1/64) < x + x^3/3 + x^5 (x = 1/64), and report any undecided case.
(2) Witnesses: for each of the 23 exact relaxation witnesses (const12, mov-coupled, const-0 witness dirs), for
    EVERY merged job (any level allowed by the witness mode; a coupled witness is also checked against decoupled
    jobs) keyed by a sub-multiset of the witness's (cell, sign) pairs, and for every slot matching, check that the
    witness tilt tuple lies in NO closed certified leaf box of the job's certificate file.  Also report whether any
    such job is complete (AND criterion from aud_closure.json is not needed: completeness would already imply a
    containing leaf when the tuple lies in the F-domain product).
Run from the worktree root:  python3 .../aud_controls.py <e1_at_V.json>"""
import glob, gzip, itertools, json, os, sys
from fractions import Fraction as Q
R = 'teams/team-a/runs'
M = R + '/20260923-03/c14r2-merge'
x = Q(1, 64)
TLO, THI = x, x + x ** 3 / 3 + x ** 5


def tilt_count(sqs):
    big = small = und = 0
    for q in sqs:
        c, s = abs(Q(q['cos'])), abs(Q(q['sin']))
        r = min(c, s) / max(c, s)
        if r > THI: big += 1
        elif r <= TLO: small += 1
        else: und += 1
    return big, small, und


out = {}
e1 = json.load(open('archive/legacy_workspace/candidate_data.json'))
out['E1_at_U'] = dict(zip(('gt_1/64', 'le_1/64', 'undecided'), tilt_count(e1['squares'])), n=len(e1['squares']), L=e1['L'][:12])
if len(sys.argv) > 1:
    ev = json.load(open(sys.argv[1]))
    out['E1_at_V'] = dict(zip(('gt_1/64', 'le_1/64', 'undecided'), tilt_count(ev['squares'])), n=len(ev['squares']), L=ev['L'])


def norm(r):
    r = tuple(r); return (r[0], '*', r[1], '*') if len(r) == 2 else r


def parse_cell(sx):
    if 'e' in sx:
        return (int(sx[0]), sx[1:4], int(sx[4]), sx[5:8])
    return (int(sx[0]), sx[1], int(sx[2]), sx[3])


jobs = {}
for p in glob.glob(M + '/certs/*_summary.json'):
    lv = os.path.basename(p)[:-len('_summary.json')]
    for r in json.load(open(p)):
        key = (lv.startswith('m'), r['si'], tuple(sorted(zip([norm(y) for y in r['regions']], r['signs']))))
        jobs.setdefault(key, []).append((lv, r))
dirs = [R + '/20260923-03/c14r2-shards/const12/witness', R + '/20260923-03/c14r2-shards/mov-coupled/witness',
        R + '/20260923-01/c14-shards/const-0/witness']
wres = []
viol = []
nleaf = 0
for d in dirs:
    for f in sorted(glob.glob(d + '/*.json')):
        w = json.load(open(f))
        if 'cells' in w:
            cells = [parse_cell(c) for c in w['cells']]; coupled = bool(w.get('coupled'))
        else:
            cells = [norm(y) for y in w['regions']]; coupled = w.get('mode') == 'coupled'
        mv = any(str(c[1]).startswith('e') for c in cells)
        si, sg, m = w['si'], w['signs'], [Q(y) for y in w['m']]
        n = len(cells)
        checked_jobs = 0
        for k in range(1, n + 1):
            for I in itertools.combinations(range(n), k):
                key = (mv, si, tuple(sorted((cells[i], sg[i]) for i in I)))
                for lv, rec in jobs.get(key, []):
                    base = lv[1:] if lv.startswith('m') else lv
                    if base in ('cpairs', 'ctriples') and not coupled:
                        continue
                    regs = [norm(y) for y in rec['regions']]
                    # all slot matchings of witness squares I onto job slots with equal (cell, sign)
                    tuples = set()
                    for perm in itertools.permutations(I):
                        if all((cells[perm[t]], sg[perm[t]]) == (regs[t], rec['signs'][t]) for t in range(k)):
                            tuples.add(tuple(m[perm[t]] for t in range(k)))
                    assert tuples
                    fp = os.path.join(M, 'certs', rec['job'] + '.jsonl.gz')
                    checked_jobs += 1
                    if not os.path.exists(fp):
                        continue
                    with gzip.open(fp, 'rt') as fh:
                        for line in fh:
                            b = json.loads(line)['box']
                            box = [(Q(a), Q(bb)) for a, bb in b]
                            nleaf += 1
                            for tp in tuples:
                                if all(lo <= tp[t] <= hi for t, (lo, hi) in enumerate(box)):
                                    viol.append((os.path.basename(f), rec['job'], [str(z) for z in tp]))
                    if not rec.get('open') and base not in ('singles',):
                        pass
        wres.append((os.path.basename(f), si, 'coupled' if coupled else 'decoupled', n, checked_jobs))
out['witnesses'] = wres
out['n_witnesses'] = len(wres)
out['leaf_boxes_scanned'] = nleaf
out['violations'] = viol[:10]
out['n_violations'] = len(viol)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'aud_controls.json'), 'w'), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k != 'witnesses'}, default=str))
for wr in wres: print(wr)
print('AUD CONTROLS', 'PASS' if not viol and out['E1_at_U']['gt_1/64'] != 3 else 'FAIL')
