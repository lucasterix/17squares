"""Line capacities of the six witnesses in directions OTHER than 0/45/90/135 degrees
(adversary cm9-evade-adv).  Tests the wording "the witnesses violate ... not any line capacity".

Family (a,b) (integers, gcd 1): lines a*x + b*y = s, parametrised z(t) = P0 + t*(b,-a).
Interior chords and container section are both measured in t units (true length = |(a,b)| * t),
exact Fractions; infimum of section - sum over s via one-sided limits between breakpoints
(f-values of all square vertices and container corners), as in adv_kernel.family_check.
Also tests the families normal to the edges of the wide square.

Replay: python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_more_dirs.py
"""
import json
import math
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from adv_kernel import load_witness, Sq, W, ichord

WDIR = os.path.join(HERE, '..', 'cm9-evade')
NAMES = ['R4D_m1_L466', 'R4D_m1_V', 'R4_m1_L466', 'R4_m1_V', 'R3diag_m1_caseC_L462', 'R3diag_m1_caseA_V']


def fam_funcs(a, b, L):
    a, b = F(a), F(b)
    d = (b, -a)

    def P0(s):
        return (F(0), s / b) if b != 0 else (s / a, F(0))

    def section(s):
        p = P0(s)
        lo, hi = None, None
        for comp, dc in ((p[0], d[0]), (p[1], d[1])):
            if dc == 0:
                if not (0 <= comp <= L):
                    return F(0)
                continue
            t1, t2 = (0 - comp) / dc, (L - comp) / dc
            t1, t2 = min(t1, t2), max(t1, t2)
            lo = t1 if lo is None else max(lo, t1)
            hi = t2 if hi is None else min(hi, t2)
        return max(F(0), hi - lo)

    return (lambda z: a * z[0] + b * z[1]), P0, d, section


def check_dir(sqs, a, b, L):
    f, P0, d, section = fam_funcs(a, b, L)
    corners = [(F(0), F(0)), (L, F(0)), (F(0), L), (L, L)]
    bps = sorted({f(z) for z in corners} | {f(z) for q in sqs for z in q.verts})

    def tot(s):
        p = P0(s)
        return sum((ichord(q, p, d) for q in sqs), F(0))
    best, arg = None, None
    for x, y in zip(bps, bps[1:]):
        t1, t2, tm = x + (y - x) / 3, x + 2 * (y - x) / 3, (x + y) / 2
        S1, S2, Sm = tot(t1), tot(t2), tot(tm)
        C1, C2, Cm = section(t1), section(t2), section(tm)
        assert 2 * Sm == S1 + S2 and 2 * Cm == C1 + C2
        for sl, where in (((2 * C1 - C2) - (2 * S1 - S2), x), ((2 * C2 - C1) - (2 * S2 - S1), y)):
            if best is None or sl < best:
                best, arg = sl, where
    for x in bps:
        sl = section(x) - tot(x)
        if sl < best:
            best, arg = sl, x
    return best, arg


def main():
    dirs = []
    for a in range(0, 6):
        for b in range(-5, 6):
            if (a, b) == (0, 0) or math.gcd(a, abs(b)) != 1 or (a == 0 and b < 0):
                continue
            dirs.append((a, b))
    out = {}
    for name in NAMES:
        dd = load_witness(name)
        L = F(dd['L'])
        sqs = [Sq(s['tau'], s['cx'], s['cy'], 1, i) for i, s in enumerate(dd['squares'])]
        wide = [q for q in sqs if q.w > W][0]
        cand = list(dirs)
        # normals of the wide square's edges (scaled to integers)
        for g in (wide.u, wide.v):
            den = g[0].denominator * g[1].denominator
            ai, bi = int(g[0] * den), int(g[1] * den)
            gg = math.gcd(abs(ai), abs(bi))
            cand.append((ai // gg, bi // gg))
        viol = []
        worst = None
        for a, b in cand:
            sl, where = check_dir(sqs, a, b, L)
            norm = math.hypot(a, b)
            true_sl = float(sl) * norm  # true length units
            if worst is None or true_sl < worst[0]:
                worst = (true_sl, (a, b), float(where))
            if sl < 0:
                viol.append(((a, b), round(true_sl, 5)))
        out[name] = {'n_dirs': len(cand), 'violations': [(list(k), v) for k, v in viol], 'worst': worst}
        print(f"{name:22s} dirs={len(cand)} violated={len(viol)} worst true slack {worst[0]:.5f} at (a,b)={worst[1]}")
        print('   violated (a,b): ' + ', '.join(f'{k}:{v}' for k, v in viol[:14]))
    with open(os.path.join(HERE, 'adv_more_dirs.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(out, fh, indent=1)


if __name__ == '__main__':
    main()
