"""Independent exact audit of E1V (and variants E1V-5, E1V-78) from
teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json.

Auditor: struct-adv (Team B, round 20260922-01).  Written from scratch; does not
import or read the producer's code.  Fraction arithmetic only for every verdict;
floats appear only in lines explicitly labelled "(float display)".

Model: square i is Q_i = c_i + R_i [-1/2,1/2]^2 with R_i the rotation whose
half-angle tangent is r_i:  cos = (1-r^2)/(1+r^2), sin = 2r/(1+r^2)  (exact
rational unit vector).  Admissible in [0,V]^2 iff every vertex lies in [0,V]^2
(squares are convex) and every pair has disjoint interiors.  For two convex
polygons, disjoint interiors <=> weak separation along some edge normal
(separating axis theorem; for two squares the candidate axes are u_i, v_i,
u_j, v_j).  We report, per pair, the best-axis gap
  g_ij = max_axis max(min_j - max_i, min_i - max_j)
(g_ij > 0: strictly separated, no contact; g_ij = 0: weakly separated, touching
iff the closed squares intersect, which is checked exactly).

Replay:  python teams/team-b/runs/20260922-01/struct-adv/adv_e1v_check.py
Expected last line:  VERDICT: PASS
"""
from fractions import Fraction as Fr
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
CERT = os.path.join(REPO, 'teams', 'team-b', 'runs', '20260922-01',
                    'struct-extremal', 'e1v_certificate.json')
E1 = os.path.join(REPO, 'archive', 'legacy_workspace', 'candidate_data.json')

V = Fr(11689, 2500)
HALF = Fr(1, 2)


def rot(r):
    r = Fr(r)
    d = 1 + r * r
    return (1 - r * r) / d, 2 * r / d


def square(cx, cy, r):
    c, s = rot(r)
    u = (c, s)
    v = (-s, c)
    verts = []
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):   # counter-clockwise
        verts.append((cx + a * HALF * u[0] + b * HALF * v[0],
                      cy + a * HALF * u[1] + b * HALF * v[1]))
    return {'c': (cx, cy), 'u': u, 'v': v, 'V': verts, 'cs': (c, s)}


def proj(P, ax):
    vals = [p[0] * ax[0] + p[1] * ax[1] for p in P['V']]
    return min(vals), max(vals)


def pair_gap(A, B):
    best = None
    best_ax = None
    for ax in (A['u'], A['v'], B['u'], B['v']):
        a0, a1 = proj(A, ax)
        b0, b1 = proj(B, ax)
        g = max(b0 - a1, a0 - b1)
        if best is None or g > best:
            best, best_ax = g, ax
    return best, best_ax


def wall_margin(P, L):
    xs = [p[0] for p in P['V']]
    ys = [p[1] for p in P['V']]
    return min(min(xs), min(ys), L - max(xs), L - max(ys))


def on_segment(p, a, b):
    """exact: is point p on the closed segment [a,b]?"""
    cross = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    if cross != 0:
        return False
    dot = (p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])
    ll = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
    return 0 <= dot <= ll


def closed_touch(A, B):
    """exact: do closed squares A, B intersect, given they are weakly separated?
    Two weakly separated convex polygons intersect iff some vertex of one lies on
    an edge of the other, or two edges cross/overlap; when interiors are disjoint
    and they intersect, a vertex of one lies on the boundary of the other
    (vertex-edge or vertex-vertex) or edges overlap collinearly, which again puts
    an endpoint of one edge on the other edge.  So vertex-on-edge suffices."""
    for P, Qq in ((A, B), (B, A)):
        for p in P['V']:
            for k in range(4):
                if on_segment(p, Qq['V'][k], Qq['V'][(k + 1) % 4]):
                    return True
    return False


def audit(sqs, L, tag):
    n = len(sqs)
    ok = True
    for P in sqs:
        c, s = P['cs']
        if c * c + s * s != 1:
            ok = False
    margins = [wall_margin(P, L) for P in sqs]
    min_margin = min(margins)
    if min_margin < 0:
        ok = False
    touching_wall = [i for i in range(n) if margins[i] == 0]
    gaps = {}
    touching = []
    for i in range(n):
        for j in range(i + 1, n):
            g, ax = pair_gap(sqs[i], sqs[j])
            gaps[(i, j)] = (g, ax)
            if g < 0:
                ok = False
            elif g == 0 and closed_touch(sqs[i], sqs[j]):
                touching.append((i, j))
    min_gap = min(g for g, _ in gaps.values())
    print(f'[{tag}] L = {L}: unit-rotation exact {ok and True}; pairs {len(gaps)}; '
          f'min wall margin = {float(min_margin):.6e}; min best-axis pair gap = '
          f'{float(min_gap):.6e} (float display of exact values)')
    print(f'[{tag}] admissible (exact): {ok}; squares touching boundary {touching_wall}; '
          f'touching pairs {touching}')
    return ok, min_margin, min_gap, touching_wall, touching, gaps


def tilt_deg(P):
    c, s = P['cs']
    th = math.degrees(math.atan2(float(s), float(c))) % 90.0
    return min(th, 90.0 - th)


def main():
    cert = json.load(open(CERT))
    assert Fr(cert['V']) == V
    raw = cert['squares_E1V']
    assert [q['i'] for q in raw] == list(range(17))
    sqs = [square(Fr(q['cx']), Fr(q['cy']), Fr(q['half_angle_tangent'])) for q in raw]
    PASS = True

    # ---- E1V ----
    ok, mm, mg, tw, tp, gaps = audit(sqs, V, 'E1V')
    PASS &= ok and mm > 0 and mg > 0 and tw == [] and tp == []
    same_margin = (mm == Fr(cert['results']['E1V']['min_wall_margin']))
    same_gap = (mg == Fr(cert['results']['E1V']['min_pair_gap']))
    print(f'[E1V] exact equality with certificate: min wall margin {same_margin}, '
          f'min pair gap {same_gap}')
    PASS &= same_margin and same_gap
    axis_exact = [i for i, P in enumerate(sqs) if P['cs'][0] * P['cs'][1] == 0]
    print(f'[E1V] exactly axis-parallel squares (c*s == 0): {axis_exact}  '
          f'(empty => kills L-E)')
    PASS &= axis_exact == []
    print('[E1V] tilts (float display, deg): ' +
          ', '.join(f'{i}:{tilt_deg(P):.6g}' for i, P in enumerate(sqs)))
    # s_17 <= V < 5 unconditionally (used by MINRED (4a) remark)
    print(f'[E1V] consequence: s_17 <= V = {float(V)} < 5 : {V < 5}')

    # ---- HALFVOID negative control on E1V: a square meeting F_{h0} with sin(tilt) < h0
    h0 = V * (V * V - 17) / 34
    wit = []
    for i, P in enumerate(sqs):
        c, s = P['cs']
        sin_t = min(abs(c), abs(s))
        if wall_margin(P, V) < h0 and sin_t < h0:
            wit.append(i)
    print(f'[E1V] HALFVOID control: squares with dist(Q,boundary) < h0 and sin(tilt) < h0: {wit} '
          f'(nonempty => E1V outside the HALFVOID domain for every h in (h0,1/sqrt2])')
    PASS &= len(wit) > 0

    # ---- float comparison with E1 scaled by V/U (discovery only)
    try:
        e1 = json.load(open(E1))
        U = float(e1['L'])
        dmax = 0.0
        for q, P in zip(e1['squares'], sqs):
            dx = float(q['x']) * float(V) / U - float(P['c'][0])
            dy = float(q['y']) * float(V) / U - float(P['c'][1])
            th1 = math.atan2(float(q['sin']), float(q['cos']))
            th2 = math.atan2(float(P['cs'][1]), float(P['cs'][0]))
            dth = abs((th1 - th2 + math.pi / 4) % (math.pi / 2) - math.pi / 4)
            dmax = max(dmax, abs(dx), abs(dy), dth)
        print(f'[E1V vs E1*(V/U)] max |centre diff|, |angle diff mod 90deg| = {dmax:.3e} '
              f'(float display; provenance only, not needed for admissibility)')
    except OSError:
        print('[E1V vs E1] archive not found; skipped (provenance only)')

    # ---- E1V-5: square 5 shifted right by dx
    dx5 = Fr(cert['variants']['E1V-5']['dx'])
    s5 = list(sqs)
    P = sqs[5]
    s5[5] = square(P['c'][0] + dx5, P['c'][1], Fr(raw[5]['half_angle_tangent']))
    ok5, mm5, mg5, tw5, tp5, _ = audit(s5, V, 'E1V-5')
    maxx = max(p[0] for p in s5[5]['V'])
    print(f'[E1V-5] square 5 max x == V exactly: {maxx == V}; tilt {tilt_deg(s5[5]):.4f} deg (float display)')
    PASS &= ok5 and tw5 == [5] and maxx == V and mg5 > 0

    # ---- E1V-78: square 7 moved along the best separating axis of pair (7,8)
    d78 = Fr(cert['variants']['E1V-78']['displacement_along_normal'])
    g78, ax = gaps[(7, 8)]
    print(f'[E1V-78] best-axis gap of (7,8) in E1V equals certificate displacement: {g78 == d78}')
    a0, a1 = proj(sqs[7], ax)
    b0, b1 = proj(sqs[8], ax)
    sgn = 1 if a1 <= b0 else -1          # move 7 towards 8
    P = sqs[7]
    s78 = list(sqs)
    s78[7] = square(P['c'][0] + sgn * d78 * ax[0], P['c'][1] + sgn * d78 * ax[1],
                    Fr(raw[7]['half_angle_tangent']))
    ok78, mm78, mg78, tw78, tp78, gaps78 = audit(s78, V, 'E1V-78')
    rel = abs(math.degrees(math.atan2(float(s78[7]['cs'][1]), float(s78[7]['cs'][0])) -
                           math.atan2(float(s78[8]['cs'][1]), float(s78[8]['cs'][0])))) % 90.0
    rel = min(rel, 90.0 - rel)
    others = min(g for (i, j), (g, _) in gaps78.items() if (i, j) != (7, 8))
    print(f'[E1V-78] relative angle of 7,8 mod 90 = {rel:.5f} deg (float display); '
          f'min gap over other pairs {float(others):.3e} > 0: {others > 0}')
    PASS &= ok78 and tp78 == [(7, 8)] and others > 0 and mm78 > 0

    # exact versions of the angle facts used by the L-C / L-D kills
    c5, s5_ = s5[5]['cs']
    lc = min(abs(c5), abs(s5_)) >= HALF          # sin(tilt) >= 1/2  =>  tilt >= 30 deg > 7.45 deg
    (c7, s7), (c8, s8) = s78[7]['cs'], s78[8]['cs']
    C, S = c7 * c8 + s7 * s8, s8 * c7 - c8 * s7   # cos, sin of the relative rotation
    m = min(abs(C), abs(S))                      # = sin(relative angle folded to [0,45 deg])
    # sin^2(15 deg) = (2 - sqrt3)/4 > 1/16  <=>  sqrt3 < 7/4  <=>  48 < 49
    ld = 0 < m < Fr(1, 4) and 3 * 16 < 49
    print(f'[exact] E1V-5 square 5 has sin(tilt) >= 1/2 (tilt >= 30 deg): {lc}; '
          f'E1V-78 relative angle folded: 0 < sin < 1/4 < sin 15 deg: {ld}')
    PASS &= lc and ld

    # ---- E1 (60-digit archive data, read as exact decimals) controls
    try:
        e1 = json.load(open(E1))
        sq = {q['i']: q for q in e1['squares']}
        q2 = sq[2]
        corner = (Fr(q2['x']) == HALF and Fr(q2['y']) == HALF and Fr(q2['cos']) == 1
                  and Fr(q2['sin']) == 0)
        print(f'[E1] square 2 is exactly [0,1]^2 (axis-parallel, touches two walls): {corner} '
              f'=> E1 is outside the HALFVOID domain for every h > 0')
        on_y1 = sorted(i for i, q in sq.items() if Fr(q['cos']) == 1 and Fr(q['sin']) == 0
                       and Fr(q['y']) in (HALF, Fr(3, 2)))
        print(f'[E1] axis squares with a horizontal edge on y = 1: {on_y1} (closed-chord sum '
              f'{len(on_y1)} > U; confirms the producer\'s erratum to archived Lemma 1)')
        PASS &= corner and on_y1 == [2, 6, 9, 11, 12, 16]
    except OSError:
        print('[E1] archive not found; E1 controls skipped')
        PASS = False

    print('VERDICT: PASS' if PASS else 'VERDICT: FAIL')


if __name__ == '__main__':
    main()
