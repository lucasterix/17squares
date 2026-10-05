"""Entartung eines Knoten-LP untersuchen (F/schranke, 05.10.2026).  NUMERISCH, nur lesend.
1. Normierung auf jede Klasse (Klasse j zuerst, need_j = n_j; dieselben Spalten und Zeilen): M_j - need_j.
2. Lexikografisch: unter den Optima (Standardnormierung) das mit kleinsten Kosten c.w; Klassenwerte, Spalten.
usage: degen_probe.py STATE.pkl"""
import os, sys, pickle, json, math
import numpy as np
import highspy
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import tbnb, sysbuild
from tied_lp import TiedCappedLP
st = pickle.load(open(sys.argv[1], 'rb'))
tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + st['meta']['fam']))
classes, order, width = st['classes'], st['order'], st['width']
fcs = [tbnb.fclass(classes[i], width) for i in order]
names = [classes[i]['name'] for i in order]
pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
S, rob, _ = sysbuild.build_system(tbnb.G['S'], pts, rules)
rows = list(st['placements'])
cap = float(os.environ.get('PROBE_CAP', '120')); wmax = float(os.environ.get('PROBE_WMAX', '2'))
res = dict(state=os.path.basename(sys.argv[1]), classes=[(names[j], fcs[j]['n']) for j in range(len(fcs))])
for j in range(len(fcs)):
    perm = [j] + [i for i in range(len(fcs)) if i != j]
    f2 = [dict(fcs[i]) for i in perm]
    lp = TiedCappedLP(S, tbnb.LF, f2, cap=cap, wmax=wmax)
    lp.add_rows([(perm.index(ci), p, b) for ci, p, b in rows])
    M = lp.solve()
    G = [1.0] + [float(lp.G[i]) for i in range(1, len(f2))]
    res['norm_' + names[j]] = dict(need=f2[0]['n'], M=float(M), gap=float(M) - f2[0]['n'], cost=float(S.cost @ lp.w),
                                    G={names[perm[i]]: round(G[i], 5) for i in range(len(f2))})
    print(json.dumps({'norm': names[j], **res['norm_' + names[j]]}), flush=True)
    if j == 0:
        # lexikografisch: Ziel <= M + 1e-7 als Zeile, dann min c.w
        h = lp.h
        lpm = h.getLp()
        K = lp.K; nG = len(f2) - 1
        cost = np.zeros(K + nG); cost[:K] = S.cost
        obj_old = np.array(lpm.col_cost_)
        idx = np.nonzero(obj_old)[0].astype(np.int32)
        h.addRow(-highspy.kHighsInf, float(M) + 1e-7, len(idx), idx, obj_old[idx])
        h.changeColsCost(K + nG, np.arange(K + nG, dtype=np.int32), cost)
        h.run()
        sol = h.getSolution(); x = np.array(sol.col_value)
        w = np.maximum(x[:K], 0); w[w < 1e-9] = 0
        Gs = x[K:]
        nz = np.nonzero(w)[0]
        lex = dict(status=h.modelStatusToString(h.getModelStatus()), cost=float(S.cost @ w), G=[1.0] + [round(float(g), 5) for g in Gs],
                   n_nonzero=int(len(nz)))
        cols = []
        for o in sorted(nz, key=lambda o: -w[o] * S.cost[o])[:30]:
            ob = S.orbits[o]
            ims = ob['images']
            cols.append(dict(o=int(o), w=round(float(w[o]), 5), cost=float(S.cost[o]), kind=ob.get('kind'), k=ob.get('k'),
                             budget=ob.get('budget'), coeffs=ob.get('coeffs'), nimg=len(ims),
                             img0=[[round(float(S.xy[s][0]), 4), round(float(S.xy[s][1]), 4)] for s in ims[0]]))
        lex['cols'] = cols
        res['lex'] = lex
        print(json.dumps({k: v for k, v in lex.items() if k != 'cols'}), flush=True)
        for c in cols:
            print('  ', json.dumps(c), flush=True)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.path.basename(sys.argv[1]).replace('.pkl', '') + '_probe.json'), 'w').write(json.dumps(res, indent=1))
