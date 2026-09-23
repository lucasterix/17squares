# DISCOVERY ONLY (floating point). Nothing here is part of a certificate.
# Geometry of the relaxation R_off for fixed signed tilts:
#   pieces of square i (relative to its centre): O = Q cap mirror(Q)  (octagon core, R3)
#                                                Z = Q cap axis box [-rho, rho]^2 (axis offset rules)
#                                                D = Q cap {|x+y| <= rd, |x-y| <= rd} (diagonal offset rules)
#   R_off: all pieces of different squares interior-disjoint; containment; line budgets
#   sum chi <= S on every line with normal (1,0),(0,1),(1,1),(1,-1).
import math, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
SQ2 = math.sqrt(2.0)


def sq_vertices(c, s):
    return [(c * u - s * v, s * u + c * v) for (u, v) in ((.5, .5), (-.5, .5), (-.5, -.5), (.5, -.5))]


def area2(P):
    return sum(P[k][0] * P[(k + 1) % len(P)][1] - P[(k + 1) % len(P)][0] * P[k][1] for k in range(len(P)))


def ccw(P):
    return P if area2(P) > 0 else list(reversed(P))


def clip_half(P, n, off):
    """keep {<p,n> <= off}"""
    out = []
    m = len(P)
    for k in range(m):
        A, B = P[k], P[(k + 1) % m]
        da = A[0] * n[0] + A[1] * n[1] - off
        db = B[0] * n[0] + B[1] * n[1] - off
        if da <= 0:
            out.append(A)
        if (da < 0 < db) or (db < 0 < da):
            t = da / (da - db)
            out.append((A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])))
    return out


def rho_axis(c, s):
    C, S = abs(c), abs(s)
    return (C + S) / 2 - abs(C - S) * C * S


def rho_diag(c, s):
    # in sigma units (sigma = x + y)
    C, S = max(abs(c), abs(s)), min(abs(c), abs(s))
    return C - S * (C * C - S * S)


def pieces(c, s, use_diag=True):
    Q = ccw(sq_vertices(c, s))
    if abs(s) < 1e-15 or abs(c) < 1e-15:
        return {'Q': Q}
    M = ccw(sq_vertices(c, -s))
    O = Q
    for k in range(4):
        A, B = M[k], M[(k + 1) % 4]
        n = (B[1] - A[1], -(B[0] - A[0]))  # outward normal for ccw polygon
        off = n[0] * A[0] + n[1] * A[1]
        O = clip_half(O, n, off)
    r = rho_axis(c, s)
    Z = Q
    for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        Z = clip_half(Z, n, r)
    out = {'Q': Q, 'O': ccw(O), 'Z': ccw(Z)}
    if use_diag:
        rd = rho_diag(c, s)
        D = Q
        for n in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
            D = clip_half(D, n, rd)
        out['D'] = ccw(D)
    return out


def load_json_config(path):
    W = json.load(open(path))
    from fractions import Fraction as F
    L = float(F(W['L']))
    sq = [(float(F(q['x'])), float(F(q['y'])), float(F(q['cos'])), float(F(q['sin']))) for q in W['squares']]
    return L, sq


def load_e1():
    d = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')))
    L = float(d['L'])
    sq = [(float(q['x']), float(q['y']), float(q['cos']), float(q['sin'])) for q in d['squares']]
    return L, sq


if __name__ == '__main__':
    for (c, s) in ((2436 / 3805, 2923 / 3805), (15051 / 18749, 11180 / 18749)):
        P = pieces(c, s)
        print('tilt deg', math.degrees(math.atan2(s, c)), 'rho', rho_axis(c, s), 'rd', rho_diag(c, s))
        for k, v in P.items():
            print('  ', k, len(v), 'area', area2(v) / 2)
