"""chord_geometry_check.py -- exact validation of lem:chord (CHORD_CORE_THEOREM.tex)
by polygon-line intersection with rational Pythagorean rotations.

Conventions (as in the theorem): closed unit square Q = p + Rot(sigma t) [-1/2,1/2]^2,
Rot = [[c, -sigma q],[sigma q, c]] with c = cos t >= q = sin t >= 0 (tilt t in [0,pi/4]),
sigma = +1/-1 the orientation sign.  A "perpendicular line" to the first
coordinate axis is a vertical line x = X; its INTERIOR chord is the open segment
{x = X} intersect int(Q); its length is 0 when the line does not meet int(Q)
(in particular on a supporting line, e.g. an edge line when t = 0: STATUS
correction 9).  Horizontal lines and the second coordinate are checked too.

Claims of lem:chord checked exactly (rational arithmetic):
 (i)   chord(X) = 1/c            for u <= (c-q)/2,
       chord(X) = (w/2-u)/(c q)  for (c-q)/2 <= u <  w/2,
       chord(X) = 0              for u >= w/2,     with u = |X - p_x|, w = c+q, t>0;
       and chord = 1 for u < 1/2, 0 for u >= 1/2 when t = 0.
       Both chord(.) and the formula are piecewise linear in u with the same
       breakpoints {0,(c-q)/2,w/2} (chord length of a convex polygon against
       the offset of a parallel line is piecewise linear, with breaks exactly at
       the projections of vertices), so agreement at all breakpoints and one
       interior point of every piece proves the identity for ALL u.  We check
       breakpoints, midpoints and many further rational offsets.
 (ii)  for t in {H, R} of every certificate row and 0<t<=1:  chord >= H  iff  u <= ell_H(w)/2
       (t>0) with equality of chord and H at u = ell_H(w)/2;  chord > R iff u < ell_R(w)/2;
       at t = 0, chord >= H iff u < 1/2 = ell_H(1)/2, so K is exactly the superlevel set
       and is open.  (Requires the threshold to lie in the sloped piece: H <= 1 <= 1/c.)
 (iii) 0 < ell_t(w) <= w for all rotations and thresholds used (so K subset [0,V] for a square in [0,V]^2);
 (iv)  wall inset identity  V - w/2 - ell_t(w)/2 == V - 1 + e_t(w)  (exact rational identity).

Output: chord_geometry_check.json, and a short summary.
"""
from fractions import Fraction as F
from math import gcd, atan2, degrees
from pathlib import Path
import json, random

HERE = Path(__file__).resolve().parent
V = F(11689, 2500)
random.seed(20260922)

# thresholds (H, R=V-4H) of all 25 rows (distinct H values)
H_VALUES = sorted({F(x) for x in ['1', '249/250', '9857/10000', '4879/5000', '9663/10000', '9567/10000',
                                  '947/1000', '1249/1250', '9967/10000', '9943/10000', '4959/5000',
                                  '4947/5000', '9869/10000', '1969/2000', '9759/10000']}, reverse=True)
THRESHOLDS = []
for H in H_VALUES:
    THRESHOLDS.append(('H', H)); THRESHOLDS.append(('R', V - 4 * H))

def ell(t, w): return w - t * (w * w - 1)
def e(t, w):   return 1 - w + t * (w * w - 1) / 2

def pythagorean_rotations():
    """(c, q) rational with c^2+q^2=1, c >= q >= 0, from primitive triples; spread 0.5..45 deg."""
    rots = {}
    pairs = [(2, 1), (3, 1), (3, 2), (4, 1), (4, 3), (5, 2), (5, 4), (6, 1), (7, 2), (7, 4), (8, 1), (8, 5),
             (9, 2), (10, 3), (12, 1), (13, 2), (15, 2), (16, 1), (20, 1), (25, 2), (32, 1), (40, 1), (50, 1),
             (64, 1), (80, 1), (100, 1), (128, 1), (160, 1), (229, 1), (7, 6), (11, 10), (12, 11), (41, 40),
             (13, 4), (17, 4), (19, 6), (21, 4), (23, 4), (29, 8)]
    for m, n in pairs:
        if gcd(m, n) != 1: continue   # non-primitive (m,n both odd) triples are still exact rational rotations
        d = m * m + n * n
        c, q = F(m * m - n * n, d), F(2 * m * n, d)
        if c < q: c, q = q, c
        assert c * c + q * q == 1
        rots[(c, q)] = degrees(atan2(q, c))   # float degrees: DISPLAY ONLY
    return sorted(rots.items(), key=lambda kv: kv[1])

def corners(px, py, c, q, sigma):
    out = []
    for sx in (F(-1, 2), F(1, 2)):
        for sy in (F(-1, 2), F(1, 2)):
            x = px + c * sx - sigma * q * sy
            y = py + sigma * q * sx + c * sy
            out.append((x, y))
    # order corners counter-clockwise around the centre
    cx = sum(p[0] for p in out) / 4; cy = sum(p[1] for p in out) / 4
    out.sort(key=lambda p: atan2(float(p[1] - cy), float(p[0] - cx)))  # float used only for ORDERING vertices
    return out

def interior_chord_vertical(poly, X):
    """Exact length of {x=X} intersect int(polygon) for a convex polygon."""
    xs = [p[0] for p in poly]
    if not (min(xs) < X < max(xs)):
        return F(0)
    ys = []
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if x1 == x2:
            if x1 == X: ys += [y1, y2]
            continue
        lo, hi = min(x1, x2), max(x1, x2)
        if lo <= X <= hi:
            ys.append(y1 + (y2 - y1) * (X - x1) / (x2 - x1))
    assert ys, 'line crosses the projection but met no edge'
    return max(ys) - min(ys)

def interior_chord_horizontal(poly, Y):
    return interior_chord_vertical([(y, x) for (x, y) in poly], Y)

def formula(c, q, u):
    u = abs(u)
    if q == 0:
        return F(1) if u < F(1, 2) else F(0)
    w = c + q
    if u <= (c - q) / 2: return 1 / c
    if u < w / 2:        return (w / 2 - u) / (c * q)
    return F(0)

def main():
    rots = pythagorean_rotations()
    rots = [((F(1), F(0)), 0.0)] + rots     # t = 0 treated separately but through the same machinery
    report = {'rotations': [], 'n_point_checks': 0, 'n_threshold_checks': 0, 'n_inset_identities': 0,
              'all_formula_checks_pass': True, 'all_threshold_checks_pass': True, 'all_inset_pass': True,
              'all_ell_bounds_pass': True, 'failures': []}
    centres = [(F(2), F(2)), (F(1, 3), F(7, 5)), (F(137, 100), F(9, 2)), (V / 2, V / 2)]
    for (c, q), tdeg in rots:
        w = c + q
        entry = {'cos': str(c), 'sin': str(q), 'tilt_deg_float_display': round(tdeg, 6), 'w': str(w)}
        # (iii) 0 < ell_t(w) <= w for every threshold used, and inset identity (iv)
        for kind, t in THRESHOLDS:
            L = ell(t, w)
            if not (0 < L <= w):
                report['all_ell_bounds_pass'] = False; report['failures'].append(('ell bound', str(c), str(q), kind, str(t)))
            if V - w / 2 - L / 2 != V - 1 + e(t, w):
                report['all_inset_pass'] = False; report['failures'].append(('inset identity', str(c), str(q), kind, str(t)))
            report['n_inset_identities'] += 1
        # offsets: breakpoints, midpoints, threshold endpoints and random rationals
        b1, b2 = (c - q) / 2, w / 2
        offsets = {F(0), b1, b2, b1 / 2, (b1 + b2) / 2, b2 + F(1, 7), b2 * 2, F(1, 2), F(1, 2) - F(1, 10 ** 12), F(1, 2) + F(1, 10 ** 12)}
        for kind, t in THRESHOLDS:
            L2 = ell(t, w) / 2
            offsets |= {L2, L2 - F(1, 10 ** 15), L2 + F(1, 10 ** 15)}
        for _ in range(40):
            offsets.add(F(random.randint(0, 10 ** 9), 10 ** 9) * b2 * F(6, 5))
        n_ok = 0
        for sigma in (1, -1):
            for (px, py) in centres:
                poly = corners(px, py, c, q, sigma)
                for u in sorted(offsets):
                    for sign in (1, -1):
                        X = px + sign * u
                        got = interior_chord_vertical(poly, X)
                        want = formula(c, q, u)
                        Y = py + sign * u
                        got2 = interior_chord_horizontal(poly, Y)
                        report['n_point_checks'] += 2
                        if got != want or got2 != want:
                            report['all_formula_checks_pass'] = False
                            report['failures'].append(('formula', str(c), str(q), sigma, str(u), str(got), str(got2), str(want)))
                        else:
                            n_ok += 2
                    # threshold semantics (ii): only need |u| relation; use the vertical chord
                    got = interior_chord_vertical(poly, px + u)
                    for kind, t in THRESHOLDS:
                        L2 = ell(t, w) / 2
                        report['n_threshold_checks'] += 1
                        if q == 0:
                            ok = ((got >= t) == (u < F(1, 2))) and L2 == F(1, 2)
                        elif kind == 'H':
                            ok = ((got >= t) == (u <= L2)) and (u != L2 or got == t)
                        else:
                            ok = ((got > t) == (u < L2)) and (u != L2 or got == t)
                        if not ok:
                            report['all_threshold_checks_pass'] = False
                            report['failures'].append(('threshold', str(c), str(q), sigma, kind, str(t), str(u), str(got)))
        entry['point_checks_ok'] = n_ok
        report['rotations'].append(entry)
    report['n_rotations_excluding_t0'] = len(rots) - 1
    report['thresholds'] = [(k, str(t)) for k, t in THRESHOLDS]
    report['verdict'] = ('PASS' if report['all_formula_checks_pass'] and report['all_threshold_checks_pass']
                         and report['all_inset_pass'] and report['all_ell_bounds_pass'] else 'FAIL')
    (HERE / 'chord_geometry_check.json').write_text(json.dumps(report, indent=1) + '\n')
    print('rotations (t>0):', report['n_rotations_excluding_t0'], ' tilt range (deg, display):',
          min(r['tilt_deg_float_display'] for r in report['rotations'][1:]), '..', max(r['tilt_deg_float_display'] for r in report['rotations']))
    print('point checks:', report['n_point_checks'], ' threshold checks:', report['n_threshold_checks'],
          ' inset identities:', report['n_inset_identities'])
    print('formula PASS:', report['all_formula_checks_pass'], ' threshold PASS:', report['all_threshold_checks_pass'],
          ' inset PASS:', report['all_inset_pass'], ' ell-bounds PASS:', report['all_ell_bounds_pass'])
    print('failures:', len(report['failures']), report['failures'][:5])
    print('VERDICT', report['verdict'])

if __name__ == '__main__':
    main()
