"""Bepreisung eines Spaltenpools gegen die physische Duale (F/schranke, 05.10.2026).  NUMERISCH, nur Spaltenauswahl.
Eingabe: physischer Zustand (analysis/phys/state/<tag>.pkl, Zeilen und Duale mu des konvergierten LP), Kandidatenzustand
(gebundener Zustand mit vielen Bahnen, z. B. merge_pool --top 100000), aktueller Pool-Zustand.  Je Kandidatenbahn und Bild:
reduzierte Kosten rc = Budget - sum_r mu_r a_r(Bild) (Kappe nicht bindend).  Die Bahnen mit dem kleinsten rc (Bild-Minimum)
kommen zum Pool hinzu; Ausgabe: neuer Pool-Zustand (wie merge_pool, Gewichte 1e-6).
usage: S=analysis/phys pool_price.py PHYS_STATE.pkl CAND_STATE.pkl POOL_STATE.pkl OUT.pkl [--add 200]"""
import os, sys, pickle, json, argparse
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
ap = argparse.ArgumentParser(); ap.add_argument('phys'); ap.add_argument('cand'); ap.add_argument('pool'); ap.add_argument('out')
ap.add_argument('--add', type=int, default=200)
a = ap.parse_args()
import tbnb, sysbuild
from kopt import OrbitSystem
ph = pickle.load(open(a.phys, 'rb')); cand = pickle.load(open(a.cand, 'rb')); pool = pickle.load(open(a.pool, 'rb'))
tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + cand['meta']['fam']))
pts = list(cand['cg_orbits']) + list(cand.get('new_points', [])); rules = list(cand.get('rules', []))
S, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules)
nb = len(S.orbits) - len(pts) - len(rules)
# nur Zusatzbahnen bepreisen (Basisbahnen sind im physischen LP über --all-base erreichbar)
cols = []; owner = []
for oi in range(nb, len(S.orbits)):
    ob = S.orbits[oi]
    for j, im in enumerate(ob['images']):
        cols.append(dict(kind=ob['kind'], images=[im], k=ob['k'], coeffs=ob['coeffs'], masks=ob['masks'], budget=ob['budget']))
        owner.append(oi)
U = OrbitSystem(S.xy, cols)
mu = np.asarray(ph['vertex']['mu']); pl = ph['placements']
acc = np.zeros(len(cols))
for r, (j, p, b) in enumerate(pl):
    if r < len(mu) and mu[r] > 1e-9:
        idx, v = U.row_sparse(p, b)
        acc[np.asarray(idx, int)] += mu[r] * np.asarray(v, float)
rc = U.cost - acc
best = {}
for c, oi in enumerate(owner):
    if oi not in best or rc[c] < best[oi]:
        best[oi] = rc[c]
order = sorted(best, key=lambda oi: best[oi])
neg = [oi for oi in order if best[oi] < -1e-6]
pick = neg[:a.add]
# Pool erweitern (Duplikate über native Darstellung vermeiden)
def pkey(orb):
    return tuple(sorted((int(x), int(y)) for x, y in orb))
def rkey(spec):
    return json.dumps([spec.get('kind'), sorted([int(x), int(y)] for x, y in spec['native']), spec.get('k'), spec.get('coeffs'), spec.get('masks')], default=str)
have_p = set(pkey(o) for o in pool['cg_orbits']); have_r = set(rkey(s) for s in pool['rules'])
add_p = []; add_r = []
for oi in pick:
    k = oi - nb
    if k < len(pts):
        if pkey(pts[k]) not in have_p:
            add_p.append(pts[k]); have_p.add(pkey(pts[k]))
    else:
        spec = rules[k - len(pts)]
        if rkey(spec) not in have_r:
            add_r.append(spec); have_r.add(rkey(spec))
st2 = dict(pool); st2['cg_orbits'] = list(pool['cg_orbits']) + add_p; st2['rules'] = list(pool['rules']) + add_r
w0 = np.asarray(pool['vertex']['w'])
st2['vertex'] = dict(pool['vertex']); st2['vertex']['w'] = np.concatenate([w0, np.full(len(add_p) + len(add_r), 1e-6)])
# Reihenfolge der Gewichte: Basis | Punkte | Regeln -> neu aufbauen
nb0 = pool.get('nbase') or (len(w0) - len(pool['cg_orbits']) - len(pool.get('new_points', [])) - len(pool['rules']))
st2['vertex']['w'] = np.concatenate([w0[:nb0], np.full(len(st2['cg_orbits']) + len(st2['rules']), 1e-6)])
pickle.dump(st2, open(a.out, 'wb'))
print(json.dumps(dict(candidates=len(best), negative=len(neg), rc_min=float(min(best.values())) if best else None, added_points=len(add_p),
                      added_rules=len(add_r), pool_points=len(st2['cg_orbits']), pool_rules=len(st2['rules']))))
