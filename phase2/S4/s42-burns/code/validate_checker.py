"""FLOAT validation of the second checker's enclosures by sampling: for random node certificates of a certificate
file, sample points p in the node box and verify (float, same basis) lambda(p) in the checker's Lambda enclosure and
g(p) >= the checker's lower bound of g (bound without penalty).  Any violation would indicate an unsound checker."""
import sys, json, subprocess, os, random, math
from fractions import Fraction as F
import numpy as np
sys.path.insert(0, '.')
import geom, bb, flp
D2R = math.pi/180
fn = sys.argv[1]; ncert = int(sys.argv[2]); nsamp = int(sys.argv[3])
rng = random.Random(5)
lines = open(fn).read().splitlines()
viol = 0; checked = 0; worst_lam = 0.0; worst_g = math.inf
certs = []
for line in rng.sample(lines, min(len(lines), ncert)):
    d = json.loads(line)
    sub = d['sub']; params = geom.SUB[sub]['params']
    lo, hi = bb.root_box(sub, d['slab'], d['orth'])
    pos = 0
    boxes = []
    def rec(lo, hi):
        global pos
        e = d['tree'][pos]; pos += 1
        for c in e[1]:
            boxes.append((dict(lo), dict(hi), c[0], c[1]))
        if e[0] >= 0:
            nm = params[e[0]]; mid = (lo[nm] + hi[nm])/2
            hi1 = dict(hi); hi1[nm] = mid; lo2 = dict(lo); lo2[nm] = mid
            rec(lo, hi1); rec(lo2, hi)
    rec(lo, hi)
    certs.append((sub, rng.choice(boxes)))
for sub, (lo, hi, bi, basis) in certs:
    params = geom.SUB[sub]['params']
    args = ['../checker/check', '--single', sub, str(bi)]
    for nm in params:
        args += [repr(float(lo[nm])), repr(float(hi[nm]))]
    args += ['--'] + basis
    p = subprocess.run(args, capture_output=True, text=True, env=dict(os.environ, S42_DEBUG='2'))
    LAM = {}; GLOW = None
    for l in p.stderr.splitlines():
        if l.startswith('LAM '):
            _, i, a, b = l.split(); LAM[int(i)] = (float(a), float(b))
        if l.startswith('GLOW '):
            GLOW = float(l.split()[1])
    br = geom.branch_of_index(sub, bi)
    n = geom.nvars(sub)
    for s in range(nsamp):
        pt = {nm: float(lo[nm]) + rng.random()*float(hi[nm] - lo[nm]) for nm in params}
        if s < 4:
            pt = {nm: float(lo[nm] if rng.random() < 0.5 else hi[nm]) for nm in params}
        rows = {nm: (co, rhs) for (nm, co, rhs) in flp.float_rows(sub, br, {k: v*D2R for k, v in pt.items()})}
        B = np.zeros((n, n)); r = np.zeros(n)
        for i, nm in enumerate(basis):
            for j, v in rows[nm][0].items(): B[i, j] = v
            r[i] = rows[nm][1]
        x = np.linalg.solve(B, r); e = np.zeros(n); e[-1] = 1
        lam = -np.linalg.solve(B.T, e)
        checked += 1
        for i in range(n):
            a, b = LAM[i]
            ex = max(a - lam[i], lam[i] - b, 0.0)
            worst_lam = max(worst_lam, ex)
            if ex > 1e-11:
                viol += 1
        worst_g = min(worst_g, x[-1] - GLOW)
        if x[-1] < GLOW - 1e-11:
            viol += 1
print(json.dumps(dict(file=fn, certificates=len(certs), samples=checked, violations=viol,
                      max_lambda_excess=worst_lam, min_g_minus_lower=worst_g)))
