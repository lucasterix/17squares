"""tslib.py -- exact (fractions.Fraction) helpers for Lemma TS2 (rigid token sandwich).

Own code, worker `interaction`, Team A run 20260924-08.  Standard library only.  All evidence is computed
with Fractions.  The line grid is a search heuristic only: a reported violation is an exact statement at
the reported rational lines; a reported "no violation on the grid" is NOT a proof of anything.

Squares are closed unit squares Q = z + R_theta [-1/2,1/2]^2 with EXACT rational (cos theta, sin theta),
cos^2 + sin^2 = 1 asserted.  A chord is the OPEN intersection of an axis-parallel line with int Q.

Two independent chord routines are provided:
  chord         -- solves |u| < 1/2, |v| < 1/2 along the line (interval arithmetic in the local frame);
  chord_vertex  -- intersects the line with the four closed edges of the polygon (vertex method).
check_chords() compares them.
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
S = Fr(3937, 4000)          # core side s
D = V - 4 * S               # d = 3693/5000
GAM = V - 4                 # gamma = 1689/2500
HALF = Fr(1, 2)
TAN_EPS_UB = Fr(1, 63)      # tan(1/64) <= 128/8191 < 1/63 (ts_proofcheck.py)


class Sq:
    """Closed unit square with centre (x, y) and exact rotation (c, sn)."""

    def __init__(self, x, y, c, sn, name=""):
        self.x, self.y, self.c, self.sn = Fr(x), Fr(y), Fr(c), Fr(sn)
        assert self.c * self.c + self.sn * self.sn == 1, "rotation not exact"
        self.name = name

    @staticmethod
    def from_m(x, y, m, sign, name=""):
        m = Fr(m)
        c = (1 - m * m) / (1 + m * m)
        a = 2 * m / (1 + m * m)
        return Sq(x, y, c, sign * a, name)

    def vertices(self):
        out = []
        for a, b in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF)):
            out.append((self.x + self.c * a - self.sn * b, self.y + self.sn * a + self.c * b))
        return out


def _interval_from(coef, const):
    """{t : |coef*t + const| < 1/2} as an open interval; None if empty; (None, None) if all t."""
    if coef == 0:
        return (None, None) if abs(const) < HALF else None
    lo = (-HALF - const) / coef
    hi = (HALF - const) / coef
    if lo > hi:
        lo, hi = hi, lo
    return (lo, hi)


def _meet(i1, i2):
    if i1 is None or i2 is None:
        return None
    lo = i1[0] if i2[0] is None else (i2[0] if i1[0] is None else max(i1[0], i2[0]))
    hi = i1[1] if i2[1] is None else (i2[1] if i1[1] is None else min(i1[1], i2[1]))
    if lo is not None and hi is not None and lo >= hi:
        return None
    return (lo, hi)


def chord(q, axis, t0):
    """Open chord of int q on {x = t0} (axis 'v'; returns a y-interval) or {y = t0} (axis 'h'; x-interval)."""
    t0 = Fr(t0)
    if axis == 'v':
        dx = t0 - q.x          # P = (t0, y): u = dx c + (y-y0) sn ; v = -dx sn + (y-y0) c
        r = _meet(_interval_from(q.sn, dx * q.c), _interval_from(q.c, -dx * q.sn))
        return None if r is None else (r[0] + q.y, r[1] + q.y)
    dy = t0 - q.y              # P = (x, t0): u = (x-x0) c + dy sn ; v = -(x-x0) sn + dy c
    r = _meet(_interval_from(q.c, dy * q.sn), _interval_from(-q.sn, dy * q.c))
    return None if r is None else (r[0] + q.x, r[1] + q.x)


def chord_vertex(q, axis, t0):
    """Independent routine: intersect the line with the polygon boundary; the open chord is the open
    segment between the extreme intersection parameters, empty if the line only touches."""
    t0 = Fr(t0)
    P = q.vertices()
    pts = []
    for i in range(4):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % 4]
        a1, b1 = (x1, y1) if axis == 'v' else (y1, x1)
        a2, b2 = (x2, y2) if axis == 'v' else (y2, x2)
        if (a1 - t0) * (a2 - t0) > 0:
            continue
        if a1 == a2:
            if a1 == t0:
                pts += [b1, b2]
            continue
        lam = (t0 - a1) / (a2 - a1)
        pts.append(b1 + lam * (b2 - b1))
    if len(pts) < 2:
        return None
    lo, hi = min(pts), max(pts)
    if lo == hi:
        return None
    # the line meets the interior iff it is strictly between the extreme vertex abscissae
    av = [(v[0] if axis == 'v' else v[1]) for v in P]
    if not (min(av) < t0 < max(av)):
        return None
    return (lo, hi)


def check_chords(q, axis, t0):
    a = chord(q, axis, t0)
    b = chord_vertex(q, axis, t0)
    assert a == b, ("chord mismatch", q.name, axis, t0, a, b)
    return a


# ---------------------------------------------------------------- token core ranges (C14 conventions)
def fixed_range(k):
    return (k * S, k * S + D)            # Fix: p in [ks, ks+d]


def slider_range(k):
    return (k * S + D, (k + 1) * S)      # Lemma M: slider coordinate in the closure of the band C_k


def token_ranges(tok):
    """tok = (kind_x, k, kind_y, l) as in w14_patterns.json; ((P0,P1),(Q0,Q1)) for the core corner (p,q)."""
    kx, k, ky, l = tok
    px = fixed_range(k) if kx == 'F' else slider_range(k)
    qy = fixed_range(l) if ky == 'F' else slider_range(l)
    return px, qy


def strips_for_token(px, qy):
    """Guaranteed coverage and thresholds (Lemma TS2-R).
    'v': vertical lines x in (P1, P0+s) meet the open core for every admissible p.  A chord point
         y < Q0+s lies below the top of the core for every admissible q; a point y > Q1 lies above its
         bottom.  'h' is the transpose."""
    (P0, P1), (Q0, Q1) = px, qy
    out = []
    if P1 < P0 + S:
        out.append(('v', (P1, P0 + S), (Q0 + S, Q1)))
    if Q1 < Q0 + S:
        out.append(('h', (Q1, Q0 + S), (P0 + S, P1)))
    return out


def line_grid(lo, hi, n):
    pts = [lo + (hi - lo) * Fr(r, n) for r in range(1, n)]
    pts += [lo + (hi - lo) / (1000 * n), hi - (hi - lo) / (1000 * n)]
    return sorted(set(pts))


def ts2_margin(axis, t, tp, thr, T, Tp, chordf=chord):
    """Exact Lemma TS2 margin for (T below/left on line t, Tp above/right on line tp); None if the
    hypotheses fail.  margin = inf chord(Tp,tp) - sup chord(T,t) - 1 + |t-tp|/63 (>= 0 in every packing)."""
    cT = chordf(T, axis, t)
    cP = chordf(Tp, axis, tp)
    if cT is None or cP is None:
        return None
    below_thr, above_thr = thr
    if not (cT[0] < below_thr and cP[1] > above_thr):
        return None
    return (cP[0] - cT[1] - 1 + abs(Fr(t) - Fr(tp)) * TAN_EPS_UB, cT, cP)


def straddle(axis, t, thr, T, chordf=chord):
    """Single-square violation: T's chord on a guaranteed line meets the guaranteed core interval."""
    c = chordf(T, axis, t)
    if c is None:
        return None
    below_thr, above_thr = thr
    return c if (c[0] < below_thr and c[1] > above_thr) else None


def scan_ts2(token_list, Ts, n=64, rigid=True):
    """Search for the smallest TS2 margin over a grid of rational lines (t, t') in each guaranteed strip.
    Returns records dicts sorted by exact margin; includes 'straddle' records with margin None."""
    recs = []
    for (lab, px, qy) in token_list:
        for (axis, (lo, hi), thr) in strips_for_token(px, qy):
            lines = line_grid(lo, hi, n)
            ch = {i: [chord(T, axis, t) for t in lines] for i, T in enumerate(Ts)}
            below_thr, above_thr = thr
            for i in range(len(Ts)):
                for a, t in enumerate(lines):
                    c = ch[i][a]
                    if c is not None and c[0] < below_thr and c[1] > above_thr:
                        recs.append({'kind': 'straddle', 'margin': None, 'token': lab, 'px': px, 'qy': qy,
                                     'axis': axis, 'i': i, 'j': i, 't': t, 'tp': t})
                        break
            for i in range(len(Ts)):
                for j in range(len(Ts)):
                    if i == j:
                        continue
                    best = None
                    for a, t in enumerate(lines):
                        cT = ch[i][a]
                        if cT is None or not (cT[0] < below_thr):
                            continue
                        for b, tp in enumerate(lines):
                            if not rigid and b != a:
                                continue
                            cP = ch[j][b]
                            if cP is None or not (cP[1] > above_thr):
                                continue
                            mg = cP[0] - cT[1] - 1 + abs(t - tp) * TAN_EPS_UB
                            if best is None or mg < best[0]:
                                best = (mg, t, tp)
                    if best is not None:
                        recs.append({'kind': 'sandwich', 'margin': best[0], 'token': lab, 'px': px, 'qy': qy,
                                     'axis': axis, 'i': i, 'j': j, 't': best[1], 'tp': best[2]})
    recs.sort(key=lambda r: (-10**9 if r['margin'] is None else r['margin']))
    return recs


def verify_record(rec, Ts):
    """Independent exact re-verification of one violation record with the vertex chord routine."""
    px, qy = rec['px'], rec['qy']
    strips = {ax: (iv, thr) for (ax, iv, thr) in strips_for_token(px, qy)}
    iv, thr = strips[rec['axis']]
    lo, hi = iv
    t, tp = Fr(rec['t']), Fr(rec['tp'])
    assert lo < t < hi and lo < tp < hi, "line not strictly inside the guaranteed strip"
    if rec['kind'] == 'straddle':
        return straddle(rec['axis'], t, thr, Ts[rec['i']], chordf=chord_vertex) is not None
    r = ts2_margin(rec['axis'], t, tp, thr, Ts[rec['i']], Ts[rec['j']], chordf=chord_vertex)
    return r is not None and r[0] < 0 and r[0] == rec['margin']


# ---------------------------------------------------------------- Lemma APL (anchored line packing), one line
def apl_line(token_list, Ts, axis, t0, chordf=chord):
    """Exact feasibility of the anchored line packing on the single line {x=t0} ('v') / {y=t0} ('h'):
    every token whose guaranteed strip contains t0 needs an interval J of length >= 1 inside [0,V] that
    contains the closure of its guaranteed core interval G and is disjoint from the open T chords; the J
    are pairwise interior-disjoint.  Greedy leftmost placement in the order of G (exact).
    Returns (feasible, detail) where detail names the first token that cannot be placed."""
    t0 = Fr(t0)
    Gs = []
    for (lab, px, qy) in token_list:
        for (ax, (lo, hi), thr) in strips_for_token(px, qy):
            if ax == axis and lo < t0 < hi:
                below_thr, above_thr = thr
                Gs.append((above_thr, below_thr, lab))
    chords = [c for c in (chordf(T, axis, t0) for T in Ts) if c is not None]
    Gs.sort()
    prev_end = Fr(0)
    for (gl, gh, lab) in Gs:
        start = max(prev_end, gh - 1)
        changed = True
        while changed:
            changed = False
            for (a, b) in chords:
                if start < b and start + 1 > a:
                    start = b
                    changed = True
        if start > gl or start + 1 > V:
            return False, (lab, str(start), [(str(a), str(b)) for (a, b) in chords])
        prev_end = start + 1
    return True, None


def scan_apl(token_list, Ts, n=400):
    """Grid of rational lines over [0,V] in both directions; returns the list of violating lines (exact)."""
    bad = []
    for axis in ('v', 'h'):
        for r in range(1, n):
            t0 = V * Fr(r, n)
            ok, det = apl_line(token_list, Ts, axis, t0)
            if not ok:
                bad.append((axis, t0, det))
    return bad
