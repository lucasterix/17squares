"""xa_witness.py -- adversary's own exact checks of the witnesses and of the E1 negative control
(xaudit-c13-residual; imports only xk.py; the producer's JSON files are read as DATA).

1. W-RS (rs_witnesses.json): for each hard profile, four unit squares of rotation 2 atan(1/10) at
   the given rational heights.  Chords are computed from the exact polygon (not from the trapezoid
   formula); the chord sum is piecewise linear in the line height with breaks at vertex heights,
   so checking every vertex height inside a CLOSED band plus both band ends checks the band.
   Also: container, and that 2 atan(1/10) lies in every tilt interval of B12.
2. W-H (witness_H_levelA.json): exact pairwise interior-disjointness (separating axes), containment
   in [0,V]^2, interiors disjoint from the 13 occupied open band boxes of holes (0,0),(1,1),(2,2),
   tilts; the RS / label violations are recomputed exactly (information).
3. E1 control: Team B's exact rational E1 at L = V (git 49d4f23, read-only) satisfies Lemma RS on
   every horizontal and vertical line (exact, continuum: piecewise linear chord sums against the
   piecewise constant V - N(c), checked on every open piece at both ends).
prints XA_WITNESS PASS
"""
from fractions import Fraction as Fr
import json, math, os, subprocess
from xk import V, s, d, h, gamma, band, square_poly, interiors_meet, tau_below, tau_above, cs

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, '..', 'c13-residual')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'

def hchord(P, c):
    """length of the intersection of the horizontal line y = c with the closed convex polygon P
    (equals the open chord length of the interior when the line meets the interior)."""
    xs = []
    n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        if (y1 - c) * (y2 - c) < 0:
            xs.append(x1 + (c - y1) * (x2 - x1) / (y2 - y1))
        elif y1 == c:
            xs.append(x1)
    if len(xs) < 2:
        return Fr(0)
    return max(xs) - min(xs)

def transpose(P):
    return [(y, x) for (x, y) in P]

def rs_band_slack(polys, m, closed=True):
    """min over l and c in [ls+d,(l+1)s] of gamma + m_l - sum chords (exact, piecewise linear)."""
    best = None
    for l in range(4):
        a, b = band(l)
        pts = {a, b} | {p[1] for P in polys for p in P if a < p[1] < b}
        for c in sorted(pts):
            sl = gamma + m[l] - sum((hchord(P, c) for P in polys), Fr(0))
            best = sl if best is None else min(best, sl)
    return best

def check_wrs():
    D = json.load(open(os.path.join(PROD, 'rs_witnesses.json')))
    tau = Fr(1, 10)
    # 2 atan(1/10) in (11.18, 12) degrees, exactly verified through the tau bounds
    assert tau_above(Fr(559, 50)) <= tau <= tau_below(12)
    c, sn = cs(tau)
    w = c + sn
    out = {}
    for key, rec in D.items():
        m = tuple(int(ch) for ch in key)
        assert Fr(rec['tau']) == tau
        ys = [Fr(y) for y in rec['heights']]
        for y in ys:
            assert w / 2 <= y <= V - w / 2
        polys = [square_poly(Fr(0), y, c, sn) for y in ys]
        sl = rs_band_slack(polys, m)
        assert sl > 0, (key, sl)
        out[key] = float(sl)
    return out

def occupied_boxes(holes):
    B = []
    for k in range(4):
        for l in range(4):
            if (k, l) not in holes:
                x0, x1 = band(k); y0, y1 = band(l)
                B.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    return B

def check_wh():
    D = json.load(open(os.path.join(PROD, 'witness_H_levelA.json')))
    holes = set(tuple(x) for x in D['holes'])
    assert holes == {(0, 0), (1, 1), (2, 2)}
    polys = []; tilts = []
    for q in D['squares']:
        tau = Fr(q['tau']); sg = q['sign']
        c, sn = cs(tau)
        P = square_poly(Fr(q['x']), Fr(q['y']), c, sg * sn)
        for (x, y) in P:
            assert 0 <= x <= V and 0 <= y <= V
        polys.append(P)
        tilts.append(2 * math.degrees(math.atan(float(tau))))
    for i in range(4):
        for j in range(i + 1, 4):
            assert not interiors_meet(polys[i], polys[j]), (i, j)
    for P in polys:
        for B in occupied_boxes(holes):
            assert not interiors_meet(P, B)
    # hole-pattern profiles: rows and columns 0,1,2 carry one hole each -> m = (1,1,1,0)
    m = (1, 1, 1, 0)
    rows = rs_band_slack(polys, m)
    cols = rs_band_slack([transpose(P) for P in polys], m)
    # labels: a full row/column (m_l = 0) caps every single chord at gamma
    lab = None
    for P in polys + [transpose(P) for P in polys]:
        sl = rs_band_slack([P], (0, 0, 0, 0))
        lab = sl if lab is None else min(lab, sl)
    # only the full band (row 3 / column 3) matters for labels: recompute on band 3 alone
    lab3 = None
    for P in polys + [transpose(P) for P in polys]:
        a, b = band(3)
        pts = {a, b} | {p[1] for p in P if a < p[1] < b}
        for cc in pts:
            sl = gamma - hchord(P, cc)
            lab3 = sl if lab3 is None else min(lab3, sl)
    return {'tilts_deg': [round(t, 3) for t in tilts], 'rs_row_slack': float(rows), 'rs_col_slack': float(cols),
            'label_slack_full_band3': float(lab3)}

def e1_squares():
    txt = subprocess.run([GIT, '-C', ROOT, 'show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                         capture_output=True, text=True, check=True).stdout
    D = json.loads(txt)
    assert Fr(D['L']) == V
    out = []
    for q in D['squares']:
        c, sn = Fr(q['cos']), Fr(q['sin'])
        assert c * c + sn * sn == 1
        out.append((Fr(q['x']), Fr(q['y']), c, sn))
    return out

def check_e1():
    sq = e1_squares()
    assert len(sq) == 17
    polys = [square_poly(x, y, c, sn) for (x, y, c, sn) in sq]
    for P in polys:
        for (x, y) in P:
            assert 0 <= x <= V and 0 <= y <= V
    # tilt <= 1/64 rad test: |sin t| small; near-axis iff unsigned tilt <= 1/64: here tilts are 0 or > 30 deg
    near = []; far = []
    for (x, y, c, sn), P in zip(sq, polys):
        t = math.degrees(math.atan2(float(sn), float(c))) % 90
        t = min(t, 90 - t)
        (near if t <= math.degrees(1 / 64) else far).append((x, y, P))
    minsl = None
    for axis in (0, 1):
        FP = [P if axis == 1 else transpose(P) for (_, _, P) in far]
        cores = [((y if axis == 1 else x) - s / 2, (y if axis == 1 else x) + s / 2) for (x, y, _) in near]
        brk = {Fr(0), V} | {p[1] for P in FP for p in P} | {e for cr in cores for e in cr}
        brk = sorted(b for b in brk if 0 <= b <= V)
        for a, b in zip(brk, brk[1:]):
            midp = (a + b) / 2
            N = sum(1 for (lo, hi) in cores if lo < midp < hi)
            for c in (a, b):
                sl = V - N - sum((hchord(P, c) for P in FP), Fr(0))
                minsl = sl if minsl is None else min(minsl, sl)
                assert sl >= 0, (axis, c, sl)
    return len(near), len(far), float(minsl)

if __name__ == '__main__':
    print('W-RS min slack per hard profile (closed bands, exact):', check_wrs())
    print('W-H exact geometry OK:', check_wh())
    n, f, sl = check_e1()
    print('E1 at V (Team B rational, 49d4f23): near-axis %d, tilted %d; Lemma RS holds on all lines, min slack %.6f' % (n, f, sl))
    print('XA_WITNESS PASS')
