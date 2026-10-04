"""disc_e1_at_U.py -- DISCOVERY / NUMERICAL EVIDENCE ONLY (not a certificate).

Question: is the "E1 is TI-tight (slack 0 up to inflation)" reading of TI.tex Prop. 7(ii)/Sec. 3.2
supported at E1 itself (L = U) rather than at the inflated E1V (L = V)?

Input: archive/legacy_workspace/candidate_data.json (60-digit decimals of the algebraic packing E1).
The decimals are read as exact rationals; the phi-class orientation is built from the 60-digit half-angle
tangent t0 (exact rational unit vector shared by the six squares), square 7 from tau = sin/(1+cos)
truncated to 60 digits, axis squares exactly (1,0).  The resulting rational configuration is within
~1e-58 of E1 but is NOT exactly admissible (contacts become overlaps/gaps of that size).  The capacities
below are computed exactly for that rational configuration; they approximate E1's values only up to the
(unquantified here) sensitivity of the capacity to 1e-58 perturbations, so they are evidence, not proof.

Replay: python teams/team-b/runs/20260923-01/void-couple-adv/disc_e1_at_U.py
"""
import json
import os
import sys
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adv_kernel as K
from adv_kernel import verts, axes, dot, proj, same_or, translate, ti

ROOT = K.ROOT
D = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json'), encoding='utf-8'))
U = Fr(D['L'])
t0 = Fr(D['t0'])
PHI = ((1 - t0 * t0) / (1 + t0 * t0), 2 * t0 / (1 + t0 * t0))
sq = []
for q in D['squares']:
    c, s = Fr(q['cos']), Fr(q['sin'])
    if abs(c - PHI[0]) < Fr(1, 10 ** 50) and abs(s - PHI[1]) < Fr(1, 10 ** 50):
        c, s = PHI
    elif c == 1 and s == 0:
        pass
    else:
        tau = Fr(round(s / (1 + c) * 10 ** 60), 10 ** 60)
        c, s = (1 - tau * tau) / (1 + tau * tau), 2 * tau / (1 + tau * tau)
    sq.append((Fr(q['x']), Fr(q['y']), c, s))


def sep(qa, qb):
    """signed separation: max over the 4 axes of the projection gap (negative = overlap depth)."""
    PA, PB = verts(qa), verts(qb)
    best = None
    for a in axes(qa) + axes(qb):
        a0, a1 = proj(PA, a)
        b0, b1 = proj(PB, a)
        g = max(b0 - a1, a0 - b1)
        best = g if best is None else max(best, g)
    return best


def f(x, k=8):
    return f'{float(x):.{k}e}'


print('E1 at U =', float(U))
worst = min(sep(sq[i], sq[j]) for i in range(17) for j in range(i + 1, 17))
wall = min(min(x, y, U - x, U - y) for q in sq for x, y in verts(q))
print(f'most negative pair separation {f(worst)}; most negative wall margin {f(wall)}')
for k in (13, 4):
    near = [(j, float(sep(sq[k], sq[j]))) for j in range(17) if j != k and sep(sq[k], sq[j]) < Fr(1, 10 ** 30)]
    print(f'square {k}: contacts (|separation| < 1e-30): {[j for j, _ in near]}')

axis = [k for k in range(17) if same_or(sq[k], 1, 0)]
tilted = [k for k in range(17) if k not in axis]
obs = [sq[k] for k in tilted]
d1, d2 = (Fr(1), Fr(0)), (Fr(0), Fr(1))


def caps(S, L):
    o = [S[k] for k in tilted]
    vert = ti(o, L, [], d2)['cap'] - 10
    bottom = [2, 9, 12, 11]
    tb = max(proj(verts(S[k]), d2)[1] for k in bottom)
    rb = min(proj(verts(S[k]), d2)[0] for k in axis if k not in bottom)
    h = (tb + rb) / 2
    band = ti(o, L, [], d1, wrange=(Fr(-100), h))['cap']
    above = ti(o, L, [], d2, cut=(h, 'le'))['cap']
    return vert, band + above - 10, tb, rb


u = PHI
v = (-u[1], u[0])


def slide_lo(S, k):
    """most negative t with S[k] + t u not overlapping any other square by more than 1e-40 (discovery)."""
    A = S[k]
    PA = verts(A)
    lo = None
    for (x, y) in PA:
        for coord, uc in ((x, u[0]), (y, u[1])):
            t1 = min((0 - coord) / uc, (U - coord) / uc)
            lo = t1 if lo is None else max(lo, t1)
    blk = 'wall'
    for j, B in enumerate(S):
        if j == k:
            continue
        PB = verts(B)
        I0 = I1 = None
        for a in axes(A) + axes(B):
            a0, a1 = proj(PA, a)
            b0, b1 = proj(PB, a)
            au = dot(a, u)
            if au == 0:
                continue
            p, q = sorted(((b0 - a1) / au, (b1 - a0) / au))
            I0 = p if I0 is None else max(I0, p)
            I1 = q if I1 is None else min(I1, q)
        if I0 is None or I0 >= I1 or I1 - I0 < Fr(1, 10 ** 40):
            continue
        if I1 <= Fr(1, 10 ** 40) and I1 > lo and not (I0 < -Fr(1, 10 ** 3) and I1 > Fr(1, 10 ** 3)):
            lo, blk = I1, j
    return lo, blk


vert0, fault0, tb, rb = caps(sq, U)
print(f'E1 (U): bottom-row tops {f(tb)} next bottoms {f(rb)}')
print(f'E1 (U), unflexed: vertical capacity - 10 = {f(vert0)}; fault-line capacity - 10 = {f(fault0)}')
a13, b13 = slide_lo(sq, 13)
S1 = list(sq)
S1[13] = translate(sq[13], a13, u)
vert1, fault1, _, _ = caps(S1, U)
print(f"E1' (13 slid by {float(a13):.7f} to {b13}): vertical capacity - 10 = {f(vert1)}; fault-line capacity - 10 = {f(fault1)}")
# the same probes as TI.tex C6 but starting from E1 at U
for eps in (Fr(1, 10 ** 6), Fr(1, 10 ** 5), Fr(1, 10 ** 4)):
    L = U - eps
    S = [(q[0] - eps, q[1] - eps, q[2], q[3]) if k in tilted else q for k, q in enumerate(sq)]
    inside = all(-Fr(1, 10 ** 40) <= x <= L + Fr(1, 10 ** 40) and -Fr(1, 10 ** 40) <= y <= L + Fr(1, 10 ** 40)
                 for k in tilted for x, y in verts(S[k]))
    vt, ft, _, _ = caps([q if k in tilted else sq[k] for k, q in enumerate(S)], L)
    print(f'E1 tilted squares shifted by (-eps,-eps), L = U - eps, eps={float(eps):.0e}, inside {inside}: '
          f'vertical cap - 10 = {f(vt)}; fault cap - 10 = {f(ft)}  (fault line from unshifted axis squares)')

# --- flatness of the fault-line capacity along the flex of 13 (and of 4), at U (discovery) and at V (exact)
print('flex scan at U (13 along u, fault-line and vertical capacities - 10):')
for frac in (Fr(-1), Fr(-1, 2), Fr(1, 2), Fr(1)):
    S = list(sq)
    S[13] = translate(sq[13], frac * Fr(24, 1000), u)
    vt, ft, _, _ = caps(S, U)
    print(f'   13 moved by {float(frac * Fr(24, 1000)):+.3f}: vertical {f(vt)}, fault {f(ft)}')
for frac in (Fr(-1), Fr(1, 2)):
    S = list(sq)
    S[4] = translate(sq[4], frac * Fr(23, 1000), u)
    vt, ft, _, _ = caps(S, U)
    print(f'   4 moved by {float(frac * Fr(23, 1000)):+.3f}: vertical {f(vt)}, fault {f(ft)}')
