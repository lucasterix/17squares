"""FLOAT probe of a branch-free relaxation (proposal for cheaper node tests): every parallel-pair link j (normals n_A, n_B
at relative angle r, |r| <= w) is replaced by ONE constraint along the bisector nbar:
    nbar.Delta >= rho/cos(r/2) - |sin(r/2)| * rhobar / cos(r/2)^2
(valid in both branches, using the transverse cells |m_A.Delta|, |m_B.Delta| <= rhobar).  Compares min over branches
of the exact word LP with the single branch-free LP at random deviated points of the pocket words (w = 0.1 deg)."""
import sys, math, random
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from closed import *
from scipy.optimize import linprog
random.seed(9)


def lp_branchfree(W, ang, drop):
    A, b, tags = W.build(ang, branch={}, cells=True, drop=drop)
    A = list(A); b = list(b)
    # replace the separation row of each active pp link
    for li, link in enumerate(W.LINKS):
        name, qa, qb, kind, nom = link
        if name in drop or kind != 'pp':
            continue
        psiA, sepA, rho, axes = W.link_data(link, ang, 0)
        psiB, sepB, _, _ = W.link_data(link, ang, 1)
        r = ((psiB - psiA + math.pi) % (2 * math.pi)) - math.pi
        if abs(r) < 1e-15:
            continue
        pb = psiA + r / 2
        nb = unit(pb)
        rhs = rho / math.cos(r / 2) - abs(math.sin(r / 2)) * rho / math.cos(r / 2) ** 2
        k = tags.index(('sep', name))
        kA, kB = W.IDX[qa], W.IDX[qb]
        row = np.zeros(W.NV); row[2 * kB:2 * kB + 2] = -nb; row[2 * kA:2 * kA + 2] = nb
        A[k] = row; b[k] = -rhs
    c = np.zeros(W.NV); c[W.IL] = 1
    res = linprog(c, A_ub=np.array(A), b_ub=np.array(b), bounds=[(None, None)] * W.NV, method='highs-ds')
    return res.fun if res.status == 0 else math.inf


for nm, W, keep, angf, sqs, p0 in (('C-arch', C_WORD, C_ARCH, lambda p, dv: c_angles(p[0], p[1], dev=dv), [9, 3, 13, 15, 1, 16, 14, 4, 10], (37.046, 37.046)),
                                    ('L3-H', L3_WORD, L3_H, lambda p, dv: l3_angles(p[0], p[1], dev=dv), [0, 1, 2, 3, 4, 6, 8, 11, 13, 14, 16], (49.594, 36.139))):
    drop = sub(W, keep)
    worst = 0
    for _ in range(25):
        dv = {q: random.uniform(-0.1, 0.1) for q in sqs}
        ang = angf(p0, dv)
        g = W.G(ang, drop=drop)
        gb = lp_branchfree(W, ang, drop)
        worst = max(worst, g - gb)
    print('%s: branch-free relaxation loses at most %.2e (25 random points, w=0.1 deg around the basin angles)' % (nm, worst))
