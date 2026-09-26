"""Tampered copies of an exact certificate (negative controls). Usage: negcert.py CERT.json OUTPREFIX"""
import sys, json, copy
from fractions import Fraction as F
from make_cert_g3 import square
c = json.load(open(sys.argv[1])); pre = sys.argv[2]
outs = []
# (1) shift one square of the tightest contact pair by 1e-3 towards its partner (overlap)
import math, numpy as np
from core_s6 import pair_gaps
t = copy.deepcopy(c)
sq = [[F(a), F(b), F(u)] for a, b, u in t['squares']]
X = np.array([float(q[0]) for q in sq] + [float(q[1]) for q in sq] + [2 * math.atan(float(q[2])) for q in sq])
G = pair_gaps(X, 17)
i, j = np.unravel_index(np.argmin(G), G.shape)
i, j = int(i), int(j)
dx, dy = sq[j][0] - sq[i][0], sq[j][1] - sq[i][1]
nrm = (float(dx) ** 2 + float(dy) ** 2) ** 0.5
sq[i][0] += F(dx) * F(1, 1000) / F(nrm); sq[i][1] += F(dy) * F(1, 1000) / F(nrm)
t['squares'] = [[str(a), str(b), str(u)] for a, b, u in sq]
t['tamper'] = 'square %d shifted 1e-3 towards its tightest contact partner %d' % (i, j)
outs.append(t)
# (2) container shrunk by 1e-6
t = copy.deepcopy(c); t['L'] = str(F(c['L']) - F(1, 10**5)); t['tamper'] = 'L - 1e-5'; outs.append(t)
# (3) Lclaim below L
t = copy.deepcopy(c); t['Lclaim'] = str(F(c['L']) - F(1, 10**9)); t['tamper'] = 'Lclaim < L'; outs.append(t)
# (4) class-specific tamper
t = copy.deepcopy(c)
if c['cls'] == 'band':
    t['k'] = int(c['k']) + 1; t['tamper'] = 'k+1'
elif c['cls'] in ('corner',):
    import math
    tt = float(c['P'][0]) + 1.0
    if tt < 45.0:
        t['rt'] = str(F(math.cos(math.radians(2 * tt))).limit_denominator(10 ** 12)); t['tamper'] = 'tau + 1 deg'
    else:
        t['delta'] = str(F(c['delta']) * 2); t['tamper'] = 'delta x2'
elif c['cls'] == 'afar':
    t['delta'] = str(F(c['delta']) * 3); t['tamper'] = 'delta x3'
elif c['cls'] == 'cpoint':
    import math
    t['rt'] = str(F(math.cos(math.radians(2 * 0.01))).limit_denominator(10 ** 12)); t['tamper'] = 'tau -> 0.01 deg'
elif c['cls'] == 'central':
    t['rho2'] = str(F(c['rho2']) / 100); t['tamper'] = 'rho/10'
else:
    t['k'] = int(c['k']) - 1; t['tamper'] = 'k-1'
outs.append(t)
for k, t in enumerate(outs):
    json.dump(t, open('%s_neg%d.json' % (pre, k + 1), 'w'), indent=1)
print(len(outs), 'tampered certificates written')
