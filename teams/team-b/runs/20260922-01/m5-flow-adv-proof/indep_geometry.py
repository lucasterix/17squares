"""Exact spot checks (NOT a proof; a falsification attempt) of the analytic lemmas of
M5_THEOREM.tex against actual squares with rational (Pythagorean) tilts, chords computed by
exact polygon clipping (independent of the chord formula of Lemma 'profile').
Adversary m5-flow-adv-proof.  Stdlib only.  Row F1 constants from indep_rows.py (own kernel).

Tests (random + wall-targeted, fixed seed):
  T1 Lemma profile: chord(u) = min(1/c, (w/2-u)/(cs)) for u < w/2, 0 otherwise.
  T2 Lemma g: chord >= g(W,u) for every W >= w (W random in [w, 1.6]).
  T3 Lemma wall: phase c in the F1 window, Y with q0 in K_R(Y), y >= w/2: chord on r3 >= Y_min.
  T4 Lemma mono(i) as used in Step 5: offset u <= 1/2: chord >= min(1, psi_beta(u)) (psi
     evaluated with the UPPER enclosure, i.e. the stronger inequality).
  T5 producer's lb_chord (certify_m6.lb_chord, imported read-only) on random boxes near both
     walls and in the middle, for line intervals of the eight lines AND degenerate probe
     'lines' [s,s] (the certify_dense2 usage), with inJ only when the sampled line position is
     inside K_R of the sampled square: actual chord >= lb_chord.
Replay: python indep_geometry.py  -> 'INDEP GEOMETRY OK ...'
"""
import random
import sys
from fractions import Fraction as F
from pathlib import Path
import indep_rows as IR

V = IR.V
row = IR.T.splitlines()[0]
_, ok, Ymin, ustar, _, cm, cp = IR.check_row(row)
f = row.split(); S, b = F(f[5]), F(f[7])
H = F(1); R = V - 4 * H
(cdl, cdh), (sdl, sdh) = IR.cs_bounds(F(1, 64), 'rad')
(cbl, cbh), (sbl, sbh) = IR.cs_bounds(F('8.28'), 'deg')
wbl, wbh = cbl + sbl, cbh + sbh

# Pythagorean tilts certainly in (delta, beta]
TILTS = []
for m in range(2, 400):
    for n in range(1, m):
        c, s = F(m * m - n * n, m * m + n * n), F(2 * m * n, m * m + n * n)
        if s < c and s * cdl > c * sdh and s * cbh <= c * sbl:
            TILTS.append((c, s))
assert len(TILTS) > 100


def chord(cx, c, s, X):
    """exact length of the intersection of the vertical line x = X with the closed square of
    centre (cx, 0), edge directions (c, s), (-s, c); open chord has the same length."""
    vs = []
    for ex, ey in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        vs.append((cx + (ex * c - ey * s) / 2, (ex * s + ey * c) / 2))
    ys = []
    for i in range(4):
        (x1, y1), (x2, y2) = vs[i], vs[(i + 1) % 4]
        if (x1 - X) * (x2 - X) <= 0 and x1 != x2:
            t = (X - x1) / (x2 - x1)
            ys.append(y1 + t * (y2 - y1))
        elif x1 == x2 == X:
            ys += [y1, y2]
    return max(ys) - min(ys) if ys else F(0)


def g(W, u):
    if u >= F(1, 2):
        return F(0)
    return min(F(1), max(F(0), (W - 2 * u) / (W * W - 1)))


def ellR(w):
    return w - R * (w * w - 1)


rnd = random.Random(20260923)


def rq(lo, hi, den=10 ** 6):
    return lo + (hi - lo) * F(rnd.randrange(den + 1), den)


n = {k: 0 for k in ('T1', 'T2', 'T3', 'T4', 'T5')}
for _ in range(3000):
    c, s = rnd.choice(TILTS); w = c + s
    cx = rq(w / 2, V - w / 2)
    u = rq(F(0), w / 2 + F(1, 10))
    X = cx + u if rnd.random() < 0.5 else cx - u
    ch = chord(cx, c, s, X)
    formula = min(1 / c, (w / 2 - u) / (c * s)) if u < w / 2 else F(0)
    assert ch == formula, ('T1', c, s, u)
    n['T1'] += 1
    W = rq(w, F(16, 10))
    assert ch >= g(W, u), ('T2', c, s, u, W)
    n['T2'] += 1

for _ in range(3000):
    cph = rq(cm, cp)
    q0, r3 = cph, V - cph - 3 * S
    c, s = rnd.choice(TILTS); w = c + s
    half = ellR(w) / 2
    lo, hi = max(w / 2, q0 - half), min(V - w / 2, q0 + half)
    if not lo < hi:
        continue
    y = rq(lo, hi)
    if not abs(y - q0) < half:
        continue
    if rnd.random() < 0.3:                      # wall-targeted
        y = w / 2 if abs(w / 2 - q0) < half else y
    assert chord(y, c, s, r3) >= Ymin, ('T3', c, s, y)
    n['T3'] += 1

for _ in range(3000):
    c, s = rnd.choice(TILTS); w = c + s
    u = rq(F(0), F(1, 2))
    psi_hi = (wbh / 2 - u) / (cbl * sbl)
    assert chord(F(2), c, s, 2 + u) >= min(F(1), psi_hi), ('T4', c, s, u)
    n['T4'] += 1

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'm5-flow'))
import certify_m6 as E                     # producer code, read-only use
K = E.row_constants('F1')
for _ in range(6000):
    K2 = dict(K); K2['LINT'] = list(K['LINT'])
    kind = rnd.random()
    if kind < 0.5:
        L = rnd.randrange(8)
    else:                                      # degenerate probe line strictly inside a gap
        k = rnd.randrange(7)
        s0 = rq(K['LINT'][k][1], K['LINT'][k + 1][0])
        K2['LINT'].append((s0, s0)); L = len(K2['LINT']) - 1
    llo, lhi = K2['LINT'][L]
    c, s = rnd.choice(TILTS); w = c + s
    zone = rnd.random()
    if zone < 0.4:
        xlo = rq(K['wd_lo'] / 2, F(7, 10)); xhi = xlo + rq(F(0), F(1, 5))
    elif zone < 0.8:
        xhi = rq(V - F(7, 10), V - K['wd_lo'] / 2); xlo = xhi - rq(F(0), F(1, 5))
    else:
        xlo = rq(F(1), V - 2); xhi = xlo + rq(F(0), F(1, 2))
    x = rq(max(xlo, w / 2), min(xhi, V - w / 2)) if max(xlo, w / 2) <= min(xhi, V - w / 2) else None
    if x is None:
        continue
    lpos = rq(llo, lhi)
    inJ = abs(x - lpos) < ellR(w) / 2
    if inJ and L < 8:
        # inJ refers to the pattern; the actual line position must then lie in K_R: it does here
        pass
    lb = E.lb_chord(K2, (xlo, xhi), inJ and rnd.random() < 0.7, L)
    ch = chord(x, c, s, lpos)
    assert ch >= lb, ('T5', L, (xlo, xhi), x, (c, s), lpos, inJ, lb, ch)
    n['T5'] += 1
print('INDEP GEOMETRY OK', n, 'Ymin=%.5f' % float(Ymin))
