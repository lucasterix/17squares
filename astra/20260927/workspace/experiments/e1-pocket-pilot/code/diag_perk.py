import sys, json
from fractions import Fraction as F
import numpy as np
import loc, explore
from testloc import refvec
from boot import container_W
ref = refvec()
a = F(sys.argv[1]); w = F(sys.argv[2])
lo, hi = explore.box_at(F(0), F(0), a, a, w)
res = explore.run_box(lo, hi, ref)
W = res['W']
print('core', float(res['core']))
rows = []
for (bk, j, s), lam in res['certs'].items():
    br = {'b313': int(bk[0]), 'b48': int(bk[1])}
    b, info = loc.rig_bound(br, lo, hi, (j, s), lam, W, ref)
    rows.append((float(b.mid()), bk, j, s, info))
corej = {loc.VI[(q, c)] for q in loc.CORE for c in 'xy'}
rows = [r for r in rows if r[2] in corej]
rows.sort(key=lambda t: -t[0])
agg = np.zeros(len(loc.PARAMS))
seen=set()
for v, bk, j, s, info in rows[:40]:
    if (j,s) in seen: continue
    seen.add((j,s))
    pk = np.array(info['perk']); agg = np.maximum(agg, pk)
    top = sorted([(loc.PARAMS[k], round(x, 5)) for k, x in enumerate(pk)], key=lambda t: -t[1])[:6]
    print('%.5f' % v, bk, j, s, 'Tc %.4f' % info['Tc'], top)
