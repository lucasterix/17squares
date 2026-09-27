"""Independent re-check of runs/local_radii_<tag>.json (path 2: mpmath.iv, BURNS frame, S4.2's own link table).

Different code path from local_radii.py: other interval library (mpmath iv, 30 digits), the configuration is first mapped
by the anti-diagonal reflection sigma(x, y) = (-y, -x) (+const) to Burns's frame, labels M2 -> Burns
(X,A1,A2,A3,Y,B,Z,W) -> (16,10,11,14,3,4,9,13), and the type conditions are those of S4.2 Definition 3.1/3.3 for the
POCKET sub-word, written from S4.2's table: links L1 3->14 bf, L6 14->11 bb, L7 11->10 bb, L8 4->10 bb, L9 9->4 bf,
L10 13->9 ff, L11 10->16 bf with candidate normals N_j and transverse axes T_j in terms of (q,0) = u(phi_q),
(q,1) = u(phi_q + pi/2); hub phi_4 in [90 - I_hi, 90 - I_lo]; |r| <= w on L6, L7, L8; |phi_q| <= w for q in {3,9,13,16}.
Exit 0 iff every basin in the json verifies at its (rp, ra) AND the negative control (1.5 rp + 0.005) fails for each.
"""
import sys, json, math
from fractions import Fraction as Fr
import numpy as np
from mpmath import iv, mpf

iv.dps = 30
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
ROLE2B = {'X': 16, 'A1': 10, 'A2': 11, 'A3': 14, 'Y': 3, 'B': 4, 'Z': 9, 'W': 13}
BLOCK_B, FRAME_B = (14, 11, 10, 4), (3, 9, 13, 16)
# S4.2 Definition 3.1 (pocket links): (name, A, B, N list, T list); axis (q, k)
TABLE = [('L1', 3, 14, [(14, 0)], [(14, 1), (3, 0), (3, 1)]),
         ('L6', 14, 11, [(14, 0), (11, 0)], [(14, 1), (11, 1)]),
         ('L7', 11, 10, [(11, 0), (10, 0)], [(11, 1), (10, 1)]),
         ('L8', 4, 10, [(4, 1), (10, 1)], [(4, 0), (10, 0)]),
         ('L9', 9, 4, [(4, 1)], [(4, 0), (9, 0), (9, 1)]),
         ('L10', 13, 9, [(13, 1), (9, 1)], [(13, 0), (9, 0)]),
         ('L11', 10, 16, [(16, 1)], [(16, 0), (10, 0), (10, 1)])]


def fr2iv(x):
    x = Fr(x)
    return iv.mpf(x.numerator) / x.denominator


def pm(c, r):
    return c + iv.mpf([-r.b, r.b])


def load(level, variant, d4k, d4m):
    for line in open(ME + '/data/atlas_configs.jsonl'):
        d = json.loads(line)
        if d['ids'][0] == variant:
            P = np.array(d['P'], float); L = d['L']
            # D4 image, written independently of hword_ident.d4 but with the same convention:
            # k quarter turns (x, y, t) -> (L - y, x, t + pi/2), then optional mirror (x, y, t) -> (L - x, y, -t)
            for _ in range(d4k):
                P = np.stack([L - P[:, 1], P[:, 0], P[:, 2] + math.pi / 2], axis=1)
            if d4m:
                P = np.stack([L - P[:, 0], P[:, 1], -P[:, 2]], axis=1)
            return P
    raise KeyError(variant)


def verify(P, ident, w, I, ra, rp):
    D = iv.pi / 180
    ra_i = fr2iv(ra) * D; rp_i = fr2iv(rp); w_i = fr2iv(w) * D
    hubB_c = 90.0 - ident['b_deg']
    phi, z = {}, {}
    for role, qb in ROLE2B.items():
        q = ident[role]
        th = -P[q, 2]                      # sigma: angle -> -angle (mod pi/2)
        nom = hubB_c if qb in BLOCK_B else 0.0
        k = round((nom - math.degrees(th)) / 90.0)
        c = iv.mpf(float(th)) + k * iv.pi / 2
        phi[qb] = pm(c, ra_i)
        # sigma on positions, up to the constant L: (x, y) -> (-y, -x); the box |dz|_inf <= rp is invariant
        z[qb] = (pm(iv.mpf(-float(P[q, 1])), rp_i), pm(iv.mpf(-float(P[q, 0])), rp_i))
    conds = []
    conds.append(('T1lo', phi[4] - (90 - fr2iv(I[1])) * D))
    conds.append(('T1hi', (90 - fr2iv(I[0])) * D - phi[4]))
    for (a, b) in ((14, 11), (11, 10), (4, 10)):
        conds.append(('T2 %d-%d' % (a, b), w_i - abs(phi[b] - phi[a])))
    for q in FRAME_B:
        conds.append(('T3 %d' % q, w_i - abs(phi[q])))

    def axis(q, k):
        t = phi[q] + k * iv.pi / 2
        return iv.cos(t), iv.sin(t)
    for (name, A, B, N, T) in TABLE:
        rho = (1 + abs(iv.cos(phi[A] - phi[B])) + abs(iv.sin(phi[A] - phi[B]))) / 2
        dx, dy = z[B][0] - z[A][0], z[B][1] - z[A][1]
        for (q, k) in T:
            c, s = axis(q, k)
            conds.append(('%s T(%d,%d)' % (name, q, k), rho - abs(c * dx + s * dy)))
        for (q, k) in N:
            c, s = axis(q, k)
            conds.append(('%s N(%d,%d)' % (name, q, k), c * dx + s * dy + rho))
    ok = all(v.a > 0 for _, v in conds)
    worst = min(conds, key=lambda nv: nv[1].a)
    return ok, float(worst[1].a), worst[0]


if __name__ == '__main__':
    J = json.load(open(sys.argv[1]))
    w, I, ra = Fr(J['w']), (Fr(J['I'][0]), Fr(J['I'][1])), Fr(J['ra'])
    H = json.load(open(ME + '/runs/hword_ident.json'))
    n_ok = n_nc = 0
    for r in J['results']:
        h = H[r['level']]
        P = load(r['level'], h['variant'], h['d4'][0], h['d4'][1])
        rp = Fr(r['rp'])
        ok, m, which = verify(P, h['ident'], w, I, ra, rp)
        okn, mn, whichn = verify(P, h['ident'], w, I, ra, rp * Fr(3, 2) + Fr(5, 1000))
        n_ok += ok; n_nc += (not okn)
        print('%s rp %s ra %s: %s (min lower %.3e at %s); NC %s (%.3e at %s)' % (
            r['level'], rp, ra, 'VERIFIED' if ok else 'FAIL', m, which, 'rejected' if not okn else 'ACCEPTED(!)', mn, whichn))
    print('path2: %d/%d verified, %d/%d negative controls rejected' % (n_ok, len(J['results']), n_nc, len(J['results'])))
    sys.exit(0 if (n_ok == len(J['results']) and n_nc == len(J['results'])) else 1)
