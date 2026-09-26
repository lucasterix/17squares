"""Kick-adjacency of basins from C's MBH path records, LOOSE labelling validated against polished ground truth (FLOAT).
Raw MBH records are squeezed but not polished: their tilts can be 1-2 deg away from the basin's.  Loose label: among the
catalogued levels ell with ell <= Lsq + 1e-7 and Lsq - ell < TOL, those whose stressed tilted multiset embeds into the
record's tilts within TT deg (greedy on sorted lists); choose the smallest mean deviation.  Records with Lsq < L_Burns are labelled E1 (the only catalogued level below Burns).
Validation: S5's pathpolish.log lists (polished L, Lsq to 1e-7) for the records it polished; records with that Lsq are
compared with their loose label (accuracy reported).  Output runs/barriers2.json and log."""
import sys, json, glob, math, time
import numpy as np
from collections import defaultdict

WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
ME = WS + '/phase2/G/g4a-atlas-m2'
U = 4.675530093604550951634
TOL, TT = 0.004, 2.5
n = 17
t0 = time.process_time()
levels = {}
for b in json.load(open(ME + '/data/basins_all.json')):
    if b['L'] > 4.7005:
        continue
    levels.setdefault('%.6f' % b['L'], []).append(sorted(abs(float(t)) for t in b['tau_stressed'] if abs(float(t)) >= 2.0))
for line in open(ME + '/data/atlas_configs.jsonl'):
    d = json.loads(line)
    k = '%.6f' % d['L']
    if k not in levels:
        levels[k] = [sorted(abs(g[0]) for g in d['groups'] for _ in g[1] if abs(g[0]) >= 2.0)]
LV = sorted(levels, key=float)
LVf = np.array([float(k) for k in LV])


def embed_cost(small, big):
    used = [False] * len(big); tot = 0.0
    for s in small:
        best, bk = None, None
        for k in range(len(big)):
            if not used[k]:
                d = abs(big[k] - s)
                if d <= TT and (best is None or d < best):
                    best, bk = d, k
        if bk is None:
            return None
        used[bk] = True; tot += best
    return tot / max(1, len(small))


def label(Lsq, tilts):
    if Lsq < 4.6776482949 - 1e-7:
        return '4.675530'          # only E1 is catalogued below Burns: any state below L_B lies in E1's basin (FLOAT, catalogue)
    cands = []
    for k, lk in zip(LV, LVf):
        if lk <= Lsq + 1e-7 and Lsq - lk < TOL:
            costs = [embed_cost(ts, tilts) for ts in levels[k]]
            costs = [c for c in costs if c is not None]
            if costs:
                cands.append((min(costs), -lk, k))
    if not cands:
        return 'other'
    return sorted(cands)[0][2]


def tilt_list(X):
    a = np.degrees(np.asarray(X[2 * n:3 * n])) % 90.0
    a = np.where(a > 45.0, a - 90.0, a)
    return sorted(abs(float(v)) for v in a if abs(v) >= 1.0)


truth = {}
for line in open(WS + '/phase2/S5/pathpolish.log'):
    p = line.split()
    if len(p) >= 3 and p[1] == 'Lsq':
        truth.setdefault(p[2], set()).add('%.6f' % float(p[0]))
chains = defaultdict(list)
OTH = defaultdict(int); OTHX = defaultdict(list)
nrec = 0; val_ok = val_n = 0; conf = defaultdict(int)
for f in sorted(glob.glob(WS + '/phase1/C/runs/camp17*_path.jsonl')):
    w = f.split('/')[-1].replace('_path.jsonl', '')
    for line in open(f):
        d = json.loads(line)
        nrec += 1
        lab = label(d['Lsq'], tilt_list(d['X']))
        chains[(w, d['seed'])].append((d['Lsq'], lab))
        if d['Lsq'] <= U + 0.0205:
            band = 't1' if d['Lsq'] <= U + 0.01 else 't2'
            OTH[band + ('_other' if lab == 'other' else '_labelled')] += 1
            if lab == 'other' and len(OTHX[band]) < 40:
                OTHX[band].append(round(d['Lsq'], 6))
        key = '%.7f' % d['Lsq']
        if key in truth and len(truth[key]) == 1:
            tl = next(iter(truth[key]))
            val_n += 1; val_ok += (tl == lab)
            if tl != lab:
                conf[(tl, lab)] += 1
print('records', nrec, 'chains', len(chains), 'validation: %d/%d loose labels equal the polished level' % (val_ok, val_n),
      'cpu %.1f' % (time.process_time() - t0), flush=True)
print('most frequent confusions (polished -> loose):', sorted(conf.items(), key=lambda kv: -kv[1])[:8])
trans = defaultdict(lambda: dict(count=0, gaps=[]))
visits = defaultdict(int); ends = defaultdict(int)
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
        t = trans[(a, b)]; t['count'] += 1
        if a != 'other':
            t['gaps'].append(ha - float(a))
print('records with Lsq <= U+0.0205 by band (labelled / other):', dict(OTH), 'examples of other:', dict(OTHX))
out = dict(unlabelled_low=dict(OTH), unlabelled_examples=dict(OTHX), records=nrec, chains=len(chains), validation=[val_ok, val_n], confusions=[[k[0], k[1], v] for k, v in conf.items()],
           visits=dict(visits), ends=dict(ends), transitions=[])
for (a, b), t in sorted(trans.items(), key=lambda kv: -kv[1]['count']):
    g = sorted(t['gaps'])
    out['transitions'].append(dict(A=a, B=b, count=t['count'], hop_gap_min=(g[0] if g else None), hop_gap_median=(g[len(g) // 2] if g else None)))
json.dump(out, open(ME + '/runs/barriers2.json', 'w'), indent=1)
print('visits (<= U+0.02):', {k: v for k, v in sorted(visits.items(), key=lambda kv: (kv[0] == 'other', kv[0])) if k == 'other' or float(k) <= U + 0.0205})
print('chain ends:', dict(sorted(ends.items(), key=lambda kv: -kv[1])[:8]))
for tr in out['transitions']:
    if tr['A'] == 'other' or tr['B'] == 'other' or tr['count'] < 3:
        continue
    if float(tr['A']) > U + 0.0205:
        continue
    print('%-9s -> %-9s n=%5d  gap(h-L_A) min=%s median=%s' % (tr['A'], tr['B'], tr['count'],
          ('%.1e' % tr['hop_gap_min']) if tr['hop_gap_min'] is not None else '-', ('%.1e' % tr['hop_gap_median']) if tr['hop_gap_median'] is not None else '-'))
print('cpu %.1f s' % (time.process_time() - t0))
