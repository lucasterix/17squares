"""Tolerance sensitivity (FLOAT): recompute C1/C2 (straight) and C3 (multi) slacks for all basins below 4.70 with
separation tolerance 1e-6 and 1e-8 (census used 1e-7); report class changes."""
import sys, json, numpy as np
sys.dont_write_bytecode = True
from run_census import load_items
from cclib import normalize, best_straight_chain
from multichain import multichain
items = [it for it in load_items(4.70) if it['id'][0] == 'B' and it['id'][1:].isdigit()]
out = []
for it in items:
    P, L, w, h = normalize(np.array(it['P'], float))
    rec = dict(id=it['id'], L=L)
    for tol in (1e-6, 1e-8):
        bc = best_straight_chain(P, L, step_deg=0.02, tol=tol)
        mc = multichain(P, L, tol=tol)
        rec['tol%.0e' % tol] = dict(straight=L - bc['bound'], multi=mc['slack'])
    out.append(rec)
    print(it['id'], '%.7f' % L, {k: {kk: '%.2e' % vv for kk, vv in v.items()} for k, v in rec.items() if k.startswith('tol')}, flush=True)
json.dump(out, open('../out/tolcheck.json', 'w'), indent=1)
