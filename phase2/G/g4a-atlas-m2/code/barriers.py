"""Kick-connectivity of basins from campaign C's MBH path records (FLOAT).
Each path record is an accepted MBH state (squeezed side Lsq < 4.70).  A record is labelled with the highest catalogued
level ell <= Lsq + 1e-7 with Lsq - ell < TOL whose STRESSED tilted multiset (|signed tilt| >= 2 deg) is contained in the
record's tilt multiset within 0.35 deg; otherwise 'other'.  Along each chain consecutive equal labels are merged; a
transition A -> B at hop level h = last Lsq recorded in A means: from a state of A at side h, one MBH kick
(perturbation + overlap minimisation at side h - 1e-5 + squeeze) reached B.  For each ordered pair we report the count and
the minimal hop level, and h - L_A (how close to A's bottom the kick started).
Output runs/barriers.json, runs/barriers.log."""
import sys, json, glob, math, time
import numpy as np
from collections import defaultdict

WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
ME = WS + '/phase2/G/g4a-atlas-m2'
U = 4.675530093604550951634
TOL = 0.004
n = 17
t0 = time.process_time()

# ---- catalogued levels with stressed tilted multisets
levels = {}
for b in json.load(open(ME + '/data/basins_all.json')):
    if b['L'] > 4.7005:
        continue
    k = '%.6f' % b['L']
    ts = sorted(abs(float(t)) for t in b['tau_stressed'] if abs(float(t)) >= 2.0)
    levels.setdefault(k, []).append(ts)
for line in open(ME + '/data/atlas_configs.jsonl'):
    d = json.loads(line)
    k = '%.6f' % d['L']
    if k in levels:
        continue
    P = np.array(d['P'])
    # stressed squares unknown here -> use all tilted squares except obvious rattlers is not possible; use groups
    ts = sorted(abs(g[0]) for g in d['groups'] for _ in g[1] if abs(g[0]) >= 2.0)
    levels.setdefault(k, []).append(ts)
LV = sorted(levels, key=float)
print('levels used:', len(LV))


def contained(small, big, tol=0.35):
    """multiset inclusion with tolerance (greedy on sorted lists)."""
    j = 0
    used = [False] * len(big)
    for s in small:
        ok = False
        for k in range(len(big)):
            if not used[k] and abs(big[k] - s) <= tol:
                used[k] = True; ok = True; break
        if not ok:
            return False
    return True


def label(Lsq, tilts):
    best = None
    for k in reversed(LV):
        lk = float(k)
        if lk > Lsq + 1e-7:
            continue
        if Lsq - lk > TOL:
            break
        if any(contained(ts, tilts) for ts in levels[k]):
            return k
    return 'other'


def tilt_list(X):
    a = np.degrees(np.asarray(X[2 * n:3 * n])) % 90.0
    a = np.where(a > 45.0, a - 90.0, a)
    return sorted(abs(float(v)) for v in a if abs(v) >= 1.0)


chains = defaultdict(list)
nrec = 0
for f in sorted(glob.glob(WS + '/phase1/C/runs/camp17*_path.jsonl')):
    w = f.split('/')[-1].replace('_path.jsonl', '')
    for line in open(f):
        d = json.loads(line)
        nrec += 1
        chains[(w, d['seed'])].append((d['Lsq'], label(d['Lsq'], tilt_list(d['X']))))
print('records', nrec, 'chains', len(chains), 'cpu %.1f' % (time.process_time() - t0), flush=True)

trans = defaultdict(lambda: dict(count=0, hmin=math.inf, gaps=[]))
visits = defaultdict(int)
ends = defaultdict(int)
for key, seq in chains.items():
    comp = []
    for (L, lab) in seq:
        if comp and comp[-1][0] == lab:
            comp[-1][1] = L
        else:
            comp.append([lab, L])
    for (lab, L) in comp:
        visits[lab] += 1
    ends[comp[-1][0]] += 1
    for i in range(len(comp) - 1):
        a, ha = comp[i]; b = comp[i + 1][0]
        t = trans[(a, b)]
        t['count'] += 1
        t['hmin'] = min(t['hmin'], ha)
        if a != 'other':
            t['gaps'].append(ha - float(a))
out = dict(levels=len(LV), records=nrec, chains=len(chains), visits=dict(visits), ends=dict(ends), transitions=[])
for (a, b), t in sorted(trans.items(), key=lambda kv: -kv[1]['count']):
    g = sorted(t['gaps'])
    out['transitions'].append(dict(A=a, B=b, count=t['count'], hop_level_min=t['hmin'],
                                   hop_gap_min=(g[0] if g else None), hop_gap_median=(g[len(g) // 2] if g else None)))
json.dump(out, open(ME + '/runs/barriers.json', 'w'), indent=1)
print('visits (<= U+0.02):', {k: v for k, v in sorted(visits.items()) if k == 'other' or float(k) <= U + 0.0205})
print('chain ends:', {k: v for k, v in sorted(ends.items(), key=lambda kv: -kv[1])[:12]})
for tr in out['transitions'][:60]:
    if tr['A'] != 'other' and float(tr['A']) > U + 0.0205 and tr['B'] != 'other' and float(tr['B']) > U + 0.0205:
        continue
    print('%-9s -> %-9s  n=%5d  hop level min=%.6f  gap min=%s  median=%s' % (tr['A'], tr['B'], tr['count'], tr['hop_level_min'],
          ('%.2e' % tr['hop_gap_min']) if tr['hop_gap_min'] is not None else '-', ('%.2e' % tr['hop_gap_median']) if tr['hop_gap_median'] is not None else '-'))
print('cpu %.1f s' % (time.process_time() - t0))
