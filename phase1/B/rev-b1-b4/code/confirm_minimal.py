"""Independent confirmation (own code my_level0.py): re-run the level-0 DP with ONLY axes + exact face normals + the
directions used by an incumbent mechanism (from a b4-DP result json). The incumbent is in this grammar, so the own
bound must be >= the incumbent bound (up to float), and must stay <= L (validity). FLOAT."""
import sys, os, json, math
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import my_level0 as M
U = 4.675530093604550951634
B = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b2-chain-census/data/basins_all_copy.json'))
B.sort(key=lambda r: r['L'])
def norm(P):
    V = M.verts(P); mn = V.reshape(-1, 2).min(0); mx = V.reshape(-1, 2).max(0)
    P = P.copy(); P[:, 0] -= mn[0]; P[:, 1] -= mn[1]
    return P, float(max(mx - mn))
r = json.load(open(sys.argv[1])); idq = r['id']
P, L = norm(np.array(B[int(idq[1:])]['sq'], float))
used = {round(r['dir'] % 180.0, 9)}
for t in r['turns']:
    for x in t[1:4]:
        used.add(round(float(x) % 180.0, 9))
degs = M.dirset(P, None, extra=sorted(used))
lv = M.Level0(P, degs)
bb, gL = lv.best_bound(L)
incumbent = r.get('bound', L - r.get('slack', 0))
res = dict(src=sys.argv[1], id=idq, L=L, margin=L - U, used_dirs=sorted(used), K=len(degs), own_bound=bb, own_slack=L - bb,
           incumbent_slack=L - incumbent, G_at_L=gL)
print(res)
json.dump(res, open(os.path.join(HERE, '..', 'runs', 'confirm_%s.json' % os.path.basename(sys.argv[1]).replace('.json', '')), 'w'), indent=1)
