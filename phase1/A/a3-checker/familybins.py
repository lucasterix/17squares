"""a3 FLOAT control: E1-family poses of the non-core squares must lie in a4b's FINAL bins of their label (closed boxes).
Family (A4, FLOAT ranges): square 2 slid +x by s in [0, 0.11124]; squares 4 / 13 slid along u_B by s in
[-0.048052, +0.023161] / [-0.024052, +0.047161]; square 9 at its E1 pose (rotations ~[-7.6,+5.9] deg need a coupled
translation, not tested). Angles in the cell frame: t = theta (2, 9), t = theta_B - pi/2 (4, 13)."""
import json, math, sys
import numpy as np
A4B = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact/'
E1 = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'))
P = {s['i']: s['float'] for s in E1['squares']}
thB = math.atan2(P[4][3], P[4][2]); uB = (math.cos(thB), math.sin(thB))
RES = {'2': 2 ** -7, '4': 2 ** -7, '13': 2 ** -7, '9': 2 ** -6}
out = {}
for tag in ['rho0.005_L4', 'rho0.008_L4', 'rho0.01_L5']:
    fb = np.load(A4B + 'final_bins_%s.npz' % tag)
    res = {}
    def inbins(lab, x, y, t, eps=1e-12):
        b = RES[lab]; B = fb['b' + lab]
        lo = np.stack([B[:, 0] * b, B[:, 1] * b, B[:, 2] * b - 1], 1); hi = lo + b
        p = np.array([x, y, t]); return bool(np.any(np.all((lo - eps <= p) & (p <= hi + eps), axis=1)))
    miss = []
    for s in np.linspace(0, 0.11124, 60):
        if not inbins('2', P[2][0] + s, P[2][1], 0.0): miss.append(('2', float(s)))
    for lab, rng in (('4', (-0.048052, 0.023161)), ('13', (-0.024052, 0.047161))):
        i = int(lab)
        for s in np.linspace(rng[0], rng[1], 60):
            if not inbins(lab, P[i][0] + s * uB[0], P[i][1] + s * uB[1], thB - math.pi / 2): miss.append((lab, float(s)))
    if not inbins('9', P[9][0], P[9][1], 0.0): miss.append(('9', 0.0))
    res['tested'] = 60 * 3 + 1; res['missing'] = miss[:20]; res['n_missing'] = len(miss)
    out[tag] = res
print(json.dumps(out))
sys.exit(0 if all(v['n_missing'] == 0 for v in out.values()) else 1)
