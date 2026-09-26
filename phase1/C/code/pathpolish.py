"""Batch-polish MBH path records (accepted configurations with squeezed L < 4.70) into the catalogue.

usage: pathpolish.py [--skipnear L1,L2 --skiptol t --coarse d --K k] <path.jsonl> [<path.jsonl> ...]
Pre-dedup by (Lsq to 1e-5, coarse tilt multiset); each distinct record: polish_robust + descent_filter(K=4),
then dedup (L 1e-7, tilt multiset 0.1 deg, WL contact graph) against C/catalogue.jsonl and append new ones with
source='path'.  Rule-8 check on every polished result.  CPU time is booked to C/budget/pathpolish_w0.json.
"""
import sys
import os
import json
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worker  # noqa: E402
from polish import polish_robust, descent_filter, key, tilts  # noqa: E402

n = 17
budf = os.path.join(worker.CDIR, 'budget', 'pathpolish_w0.json')
st = json.load(open(budf)) if os.path.exists(budf) else dict(n=17, chains=0, hits=0, best=None, cpu_s=0.0, state='idle', tag='pathpolish')
p0 = time.process_time()
cpu0 = st['cpu_s']
cat = worker.Catalogue(os.path.join(worker.CDIR, 'catalogue.jsonl'))
import argparse
ap = argparse.ArgumentParser()
ap.add_argument('--skipnear', default='')
ap.add_argument('--skiptol', type=float, default=2e-4)
ap.add_argument('--coarse', type=int, default=5)
ap.add_argument('--K', type=int, default=4)
ap.add_argument('files', nargs='+')
a = ap.parse_args()
skip = [float(x) for x in a.skipnear.split(',') if x]
seen = set()
newc = 0
done = 0
for fpath in a.files:
    for line in open(fpath):
        if worker.total_cpu_s() >= worker.BUDGET_H * 3600 or os.path.exists(worker.STOPF):
            break
        d = json.loads(line)
        X = np.array(d['X'])
        tau, _ = tilts(X, n)
        if any(abs(d['Lsq'] - q) < a.skiptol for q in skip):
            continue
        ck = ('%.' + str(a.coarse) + 'f|') % d['Lsq'] + ','.join('%d' % round(x) for x in sorted(tau) if x > 2.0)
        if ck in seen:
            continue
        seen.add(ck)
        out, nimp, stable = descent_filter(X, n, np.random.default_rng(d['seed'] + 999), K=a.K)
        done += 1
        if out['maxover'] >= 1e-11:
            continue
        Lp = out['L']
        okf, Z, Lz = worker.strict_float_feasible(out['X'], n, 1e-9)
        if Lz < worker.U - 1e-9 and okf:
            worker.alert(Z, n, Lz, dict(seed=d['seed'], source='pathpolish'))
            break
        kk = key(out['X'], n, Lp)
        dd = '%.7f|%s|%s' % (Lp, ','.join('%.1f' % x for x in kk['tilt_multiset']), kk['graph'])
        entry = dict(L=Lp, dedup=dd, basin=worker.basin_id(out['X'], n, Lp), tilt_multiset=kk['tilt_multiset'], graph=kk['graph'],
                     ncontact=kk['ncontact'], nwall=kk['nwall'], seed=d['seed'], mode=d.get('mode'), worker='pathpolish',
                     source='path', stable=bool(stable), nimp=nimp, X=np.asarray(out['X']).tolist())
        if Lp < 4.75 and cat.add(entry):
            newc += 1
        print('%.9f  Lsq %.7f nimp %d %s' % (Lp, d['Lsq'], nimp, ','.join('%.1f' % x for x in kk['tilt_multiset'] if x > 2)), flush=True)
st['cpu_s'] = cpu0 + time.process_time() - p0
st['chains'] = st.get('chains', 0) + done
st['state'] = 'batch done %s' % time.strftime('%H:%M:%S')
worker.atomic_write(budf, json.dumps(st))
print('polished', done, 'new catalogue entries', newc)
