#!/usr/bin/env python3
"""xaudit-ext461-indep: controls with the adversary's own code (exact).

C1  sensitivity (replicates ext461-indep T6 with own sweep): row 6237 with one
    site-orbit weight (orbit 21) or one triple-orbit weight (orbit 0) lowered
    by 1000 units -> own minimum must drop to Gamma-1000 / Gamma-2000.
C2  USC at the closure of the row-6237 argmin cell: exact vertices of
    closure(cell) cap D and edge midpoints; charge there >= Gamma, and the
    captured set contains that of the cell's interior witness.
C3  end-to-end pipeline on ACTUAL packings of 16 parents of side A in [0,L]^2
    (4x4 grid, rational half-angle tangents incl. folded ones > pi/4 and
    orientation 0): fold, row lookup, strict containment (vertex test),
    folded-frame charge = original-frame charge (D4 invariance), each
    charge >= Gamma, cores pairwise disjoint, and sum <= M (counting
    inequality, relaxation direction: packing => sum <= M).
C4  E1 negative control: U (60-digit decimal, exact rational) > L/A.
Usage: xcontrols.py CERT OUT.json
"""
import json
import random
import sys
from fractions import Fraction as Fr

sys.path.insert(0, __import__('os').path.dirname(__file__))
import xsweep  # noqa: E402
from xcommon import load, need, row_of, half_domain, direct_charge  # noqa: E402


def c1(cert):
    out = {}
    base = xsweep.check_row(cert, 6237, random.Random(1), 0)['min']
    out['base'] = base
    # site orbit 21: indices of its sites
    c = cert['c']
    start = 0
    orbit_sites = []
    from xcommon import images
    for oi, (x, y, wt) in enumerate(c['point_orbits']):
        n = len(images(x, y, cert['N']))
        if oi == 21:
            orbit_sites = list(range(start, start + n))
            w21 = wt
        start += n
    m1 = dict(cert)
    m1['w'] = list(cert['w'])
    for i in orbit_sites:
        m1['w'][i] -= 1000
    out['M1'] = {'orbit21_weight': w21, 'min': xsweep.check_row(m1, 6237, random.Random(1), 0)['min']}
    m2 = dict(cert)
    m2['tw'] = list(cert['tw'])
    ntri0 = len(c['threshold_orbits'][0]['triples'])
    for i in range(ntri0):
        m2['tw'][i] -= 1000
    out['M2'] = {'triple_orbit0_size': ntri0, 'min': xsweep.check_row(m2, 6237, random.Random(1), 0)['min']}
    out['pass'] = out['M1']['min'] == base - 1000 and out['M2']['min'] == base - 2000
    return out


def c2(cert):
    calls = []
    orig = xsweep.cell_point

    def spy(x0, x1, y0, y1, C, S, G):
        calls.append((x0, x1, y0, y1))
        return orig(x0, x1, y0, y1, C, S, G)
    xsweep.cell_point = spy
    try:
        res = xsweep.check_row(cert, 6237, random.Random(1), 0)
    finally:
        xsweep.cell_point = orig
    x0, x1, y0, y1 = calls[0]
    a, b, t, B, C, S, R = row_of(cert, 6237)
    D = cert['D']
    H = half_domain(cert, 6237)
    M = 2 * D * R * B.denominator
    G = H * M * R
    # closed polygon: clip closed rectangle
    poly = [(Fr(x0), Fr(y0)), (Fr(x1), Fr(y0)), (Fr(x1), Fr(y1)), (Fr(x0), Fr(y1))]
    for (p, q, r) in ((C, -S, G), (-C, S, G), (S, C, G), (-S, -C, G)):
        out = []
        for k in range(len(poly)):
            P, Q = poly[k], poly[(k + 1) % len(poly)]
            fP = p * P[0] + q * P[1] - r
            fQ = p * Q[0] + q * Q[1] - r
            if fP <= 0:
                out.append(P)
            if (fP < 0 < fQ) or (fQ < 0 < fP):
                lam = fP / (fP - fQ)
                out.append((P[0] + lam * (Q[0] - P[0]), P[1] + lam * (Q[1] - P[1])))
        poly = out
    pts = list(poly) + [((poly[k][0] + poly[(k + 1) % len(poly)][0]) / 2,
                         (poly[k][1] + poly[(k + 1) % len(poly)][1]) / 2) for k in range(len(poly))]
    cen = (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))

    def phys(p):
        return (C * p[0] - S * p[1]) / (R * M), (S * p[0] + C * p[1]) / (R * M)
    X, Y = phys(cen)
    v0, cap0 = direct_charge(cert, B, C, S, R, X, Y, want_detail=True)
    vals = []
    ok = v0 == res['min']
    for p in pts:
        X, Y = phys(p)
        need(abs(X) <= H and abs(Y) <= H, 'closure point in D')
        v, cap = direct_charge(cert, B, C, S, R, X, Y, want_detail=True)
        vals.append(v)
        ok = ok and v >= res['min'] and all(cap[i] for i in range(len(cap)) if cap0[i])
    return {'row': 6237, 'sweep_min': res['min'], 'interior_charge': v0,
            'closure_points': len(pts), 'closure_min': min(vals), 'closure_max': max(vals),
            'pass': ok}


def c3(cert):
    L, A, D = cert['L'], cert['A'], cert['D']
    M = cert['c']['budget_units']
    gamma = cert['c']['minimum_units']
    ents = [tuple(map(Fr, e[:2])) for e in cert['c']['entries']]
    rng = random.Random(20260924)

    def find_row(u):
        for k, (a, b) in enumerate(ents):
            if a <= u <= b:
                return k
        raise SystemExit('no row')
    # half-angle tangents: phi <= ~9.4 deg (u <= 0.082) or folded phi >= 80.6 deg
    # (u >= 0.8425); fit condition A(cos+sin)/2 <= L/8 checked exactly.
    us = [Fr(0), Fr(1, 10**12), Fr(3, 100), Fr(8, 100), Fr(81, 1000), Fr(1, 20), Fr(2, 100),
          Fr(7, 100), Fr(85, 100), Fr(9, 10), Fr(95, 100), Fr(99, 100), Fr(999999, 10**6),
          Fr(87, 100), Fr(6, 100), Fr(1, 100)]
    total = 0
    recs = []
    cores = []
    ok = True
    for idx, u in enumerate(us):
        i, j = divmod(idx, 4)
        cx, cy = L / 8 + j * L / 4, L / 8 + i * L / 4          # container coords
        cu, su = (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)
        need(su >= 0 and cu >= 0, 'angle range')
        need(A * (cu + su) / 2 <= L / 8, 'parent fits in its grid cell %d' % idx)
        X, Y = cx - L / 2, cy - L / 2
        # fold: phi in (pi/4, pi/2) <=> u > sqrt2-1 <=> u^2+2u > 1: reflect x<->y
        fold = u * u + 2 * u > 1
        if fold:
            uf = (1 - u) / (1 + u)          # tan((pi/2 - phi)/2)
            Xf, Yf = Y, X
        else:
            uf, Xf, Yf = u, X, Y
        k = find_row(uf)
        a, b, t, B, C, S, R = row_of(cert, k)
        H = half_domain(cert, k)
        need(abs(Xf) <= H and abs(Yf) <= H, 'folded centre in D_k')
        vf = direct_charge(cert, B, C, S, R, Xf, Yf)
        if fold:     # core back in the original frame: axes reflected
            v = direct_charge(cert, B, S, C, R, X, Y)
            ax = ((S, C), (-C, S))
        else:
            v = vf
            ax = ((C, S), (-S, C))
        # strict containment: core vertices inside open parent
        verts = []
        for s1 in (1, -1):
            for s2 in (1, -1):
                vx = (s1 * ax[0][0] + s2 * ax[1][0]) * B / (2 * R)
                vy = (s1 * ax[0][1] + s2 * ax[1][1]) * B / (2 * R)
                verts.append((X + vx, Y + vy))
                p1 = vx * cu + vy * su
                p2 = -vx * su + vy * cu
                ok = ok and abs(p1) < A / 2 and abs(p2) < A / 2
        cores.append(verts)
        ok = ok and v == vf and v >= gamma
        total += v
        recs.append({'u': str(u), 'fold': fold, 'row': k, 'charge': v})
    # cores pairwise disjoint: grid cells are disjoint and each core lies in its parent
    # inside its own open cell; verify by separating the cores' bounding boxes by cell lines.
    for idx, verts in enumerate(cores):
        i, j = divmod(idx, 4)
        xl, xh = j * L / 4 - L / 2, (j + 1) * L / 4 - L / 2
        yl, yh = i * L / 4 - L / 2, (i + 1) * L / 4 - L / 2
        ok = ok and all(xl < x < xh and yl < y < yh for x, y in verts)
    ok = ok and total <= M
    return {'parents': len(us), 'folded': sum(r['fold'] for r in recs),
            'min_charge': min(r['charge'] for r in recs), 'sum': total, 'M': M,
            'sum_le_M': total <= M, 'rows_used': sorted(set(r['row'] for r in recs)), 'pass': ok}


def c4(cert):
    d = json.load(open('archive/legacy_workspace/candidate_data.json'))
    U = Fr(d['L'])
    bound = cert['L'] / cert['A']
    return {'U_decimal_prefix': d['L'][:20], 'bound': str(bound), 'U_minus_bound_approx': float(U - bound),
            'E1_not_excluded': U > bound, 'V_gt_U': Fr(11689, 2500) > U, 'pass': U > bound}


def main():
    cert = load(sys.argv[1])
    out = {}
    for name, f in (('C4', c4), ('C3', c3), ('C2', c2), ('C1', c1)):
        out[name] = f(cert)
        print(name, json.dumps(out[name]), flush=True)
    out['status'] = 'PASS' if all(v['pass'] for v in out.values()) else 'FAIL'
    print(out['status'])
    open(sys.argv[2], 'w').write(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
