"""Duale (fraktionale Konfiguration) eines entarteten Knoten-LP (F/schranke, 05.10.2026).  NUMERISCH, nur lesend.
Baut das LP eines gespeicherten Zustands (alle Spalten, alle gespeicherten Zeilen, CAP/WMAX wie in den Runden), löst es
mit dem Simplex und gibt aus: need, Klassen, G_k, M, Kosten, die gewichtigsten Spalten und je Klasse die Zeilen mit
positiver Dualer (x, y, theta, Masse).  Die Dualen sind die fraktionale Konfiguration, die das LP nicht ausschließen kann.
usage: degen_dual.py STATE.pkl [OUT.json]"""
import os, sys, pickle, json, math
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import tbnb, sysbuild
from tied_lp import TiedCappedLP
st = pickle.load(open(sys.argv[1], 'rb'))
tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + st['meta']['fam']))
classes, order, width = st['classes'], st['order'], st['width']
fcs = [tbnb.fclass(classes[i], width) for i in order]; need = fcs[0]['n']
pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
S, rob, _ = sysbuild.build_system(tbnb.G['S'], pts, rules)
rows = list(st['placements'])
lp = TiedCappedLP(S, tbnb.LF, fcs, cap=120.0, wmax=2.0)
lp.add_rows(rows)
M = lp.solve()
w = np.asarray(lp.w); G = np.asarray(lp.G)
names = [classes[i]['name'] for i in order]
out = dict(state=os.path.basename(sys.argv[1]), need=need, M=float(M), status=lp.status, cost=float(S.cost @ w),
           classes=[dict(name=names[j], n=fcs[j]['n'], box=[float(v) for v in fcs[j]['box']], G=(1.0 if j == 0 else float(G[j])))
                    for j in range(len(fcs))])
nz = np.nonzero(w > 1e-9)[0]
cols = []
for o in sorted(nz, key=lambda o: -w[o] * S.cost[o])[:40]:
    ob = S.orbits[o]
    ims = ob['images'] if isinstance(ob, dict) else None
    pts_ = []
    if ims is not None:
        for im in ims[:8]:
            pts_.append([[round(float(S.xy[s][0]), 4), round(float(S.xy[s][1]), 4)] for s in im])
    cols.append(dict(o=int(o), w=float(w[o]), cost=float(S.cost[o]), kind=(ob.get('kind') if isinstance(ob, dict) else None),
                     k=(ob.get('k') if isinstance(ob, dict) else None), nimg=(len(ims) if ims is not None else None), img=pts_[:4]))
out['n_cols'] = int(S.K) if hasattr(S, 'K') else len(S.orbits); out['n_nonzero'] = int(len(nz)); out['top_cols'] = cols
mu = np.asarray(lp.mu)
byc = {}
for r, (ci, p, b) in enumerate(lp.placements):
    if r < len(mu) and mu[r] > 1e-7:
        byc.setdefault(ci, []).append((float(mu[r]), round(float(p[0]), 4), round(float(p[1]), 4), round(math.degrees(float(p[2])), 3)))
out['dual'] = {}
for ci in sorted(byc):
    lst = sorted(byc[ci], reverse=True)
    out['dual'][names[ci]] = dict(mass=round(sum(t[0] for t in lst), 6), n=len(lst), top=lst[:25])
s = json.dumps(out, indent=1)
if len(sys.argv) > 2:
    open(sys.argv[2], 'w').write(s)
print(json.dumps({k: out[k] for k in ('state', 'need', 'M', 'status', 'cost', 'n_cols', 'n_nonzero')}))
for c in out['classes']:
    print('class', c)
for k, v in out['dual'].items():
    print('dual', k, 'mass', v['mass'], 'rows', v['n'])
    for t in v['top'][:12]:
        print('    mu %.4f  x %.4f y %.4f th %.3f' % t)
for c in cols[:25]:
    print('col', c)
