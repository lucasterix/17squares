"""sa_geom.py -- si20-closure-audit (own code): exact geometry helpers shared by sa_s2.py and
sa_controls.py.  Standard library only; Fractions throughout.  No producer/auditor import."""
from fractions import Fraction as Q

V = Q(11689, 2500); s = Q(3937, 4000); d = V - 4 * s; gam = V - 4
EPS = Q(1, 64)
MMIN, MMAX = Q(1, 128), Q(41422, 100000)


def cm(m):
    return (1 - m * m) / (1 + m * m)


def am(m):
    return 2 * m / (1 + m * m)


def wm(m):
    return cm(m) + am(m)


def W_s2(m0, m1):
    """Lemma S2 lower bound on min over t in box, |tau| <= EPS of wt(t - tau):
    W = w_lo (1 - EPS^2/2) - |c-a|_hi EPS.  w is unimodal on [0,1] (max at sqrt2-1), so its minimum on a
    box is at an endpoint; c - a is decreasing on [0,1], so |c-a| is maximal at an endpoint."""
    m0, m1 = Q(m0), Q(m1)
    assert 0 <= m0 <= m1 <= 1
    wlo = min(wm(m0), wm(m1))
    cah = max(abs(cm(m0) - am(m0)), abs(cm(m1) - am(m1)))
    return wlo * (1 - EPS * EPS / 2) - cah * EPS


def reduce_rot(C, S):
    """rotation (cos th, sin th) of a square -> (c, a, sigma) with c = cos t, a = sin t, t in [0, pi/4]
    the unsigned tilt, and th = sigma t mod pi/2 (sigma = +1 when a = 0)."""
    C, S = Q(C), Q(S)
    for (x, y) in ((C, S), (-S, C), (-C, -S), (S, -C)):      # rotations by 0, pi/2, pi, 3pi/2
        if x >= abs(y) and x > 0:
            return x, abs(y), (1 if y >= 0 else -1)
    raise AssertionError("no representative")


def tilt_gt_eps(a):
    """exact decision t > 1/64 from a = sin t (t in [0,pi/4]); None if undecided."""
    if a > EPS:
        return True                                   # t >= sin t = a > 1/64
    if a < EPS - EPS ** 3 / 6:
        return False                                  # a < sin(1/64) (sin x >= x - x^3/6), sin increasing
    return None


def s2_options(c, a, sg, z, C, m0=None, m1=None):
    """values (lhs - K) of the 12 options of Lemma S2 for a T square (c, a, sign sg, centre z) and an
    A square centred at C, with K = (1 + W)/2 and W = W_s2 over the tilt box [m0, m1] (degenerate box
    at the true m when not given).  Returns dict option -> slack."""
    m = a / (1 + c)
    if m0 is None:
        m0 = m1 = m
    K = (1 + W_s2(m0, m1)) / 2
    Dx, Dy = Q(C[0]) - Q(z[0]), Q(C[1]) - Q(z[1])
    u = (c, sg * a); v = (-sg * a, c)
    out = {}
    for nm, n in (("u", u), ("v", v)):
        dot = n[0] * Dx + n[1] * Dy
        out[nm + "+"] = dot - K
        out[nm + "-"] = -dot - K
    for s1 in (1, -1):
        for s2 in (1, -1):
            out["x%s%s" % ("+" if s1 > 0 else "-", "+" if s2 > 0 else "-")] = s1 * Dx + s2 * EPS * Dy - K
            out["y%s%s" % ("+" if s1 > 0 else "-", "+" if s2 > 0 else "-")] = s1 * Dy + s2 * EPS * Dx - K
    return out


def s1_value(CA, CB):
    """Lemma S1: max(|dx| + eps|dy|, |dy| + eps|dx|) - 1 for two near-axis squares (>= 0 required)."""
    dx, dy = abs(Q(CB[0]) - Q(CA[0])), abs(Q(CB[1]) - Q(CA[1]))
    return max(dx + EPS * dy, dy + EPS * dx) - 1


def square_frame(C, S):
    return (Q(C), Q(S)), (-Q(S), Q(C))


def halfwidth(frame, n):
    e1, e2 = frame
    return (abs(n[0] * e1[0] + n[1] * e1[1]) + abs(n[0] * e2[0] + n[1] * e2[1])) / 2


def interiors_disjoint(zA, fA, zB, fB):
    """exact SAT for two unit squares (centres, frames): True iff some edge normal separates weakly."""
    D = (Q(zB[0]) - Q(zA[0]), Q(zB[1]) - Q(zA[1]))
    for n in (fA[0], fA[1], fB[0], fB[1]):
        if abs(n[0] * D[0] + n[1] * D[1]) >= halfwidth(fA, n) + halfwidth(fB, n):
            return True
    return False
