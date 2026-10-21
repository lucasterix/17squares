#!/usr/bin/env python3
"""xaudit-ext461-indep: own exact check of the EXT461 premises and tie census.

Usage: python3 xpremises.py CERT [OUT.json]
Checks (all exact):
  P1 certificate sha256; weights nonnegative; no duplicate sites;
  P2 D4 invariance of the WHOLE weighted family, element by element: for each
     of the 8 symmetries g, w(g s) = w(s) for every site and the multiset of
     (sorted triple, weight) is mapped onto itself;
  P3 budget M = sum w + sum tw equals budget_units; 17*Gamma > M;
  P4 rows chain exactly from 0, a < b, b_last > sqrt2 - 1 (b^2 + 2b > 1),
     0 <= t, B > 0, H_k > 0;
  P5 strict containment for every REAL u in [a_k, b_k]: every vertex of the
     closed core lies in the open parent; derived vertex-by-vertex as 16
     quadratic polynomials in u (own derivation), each proved positive on
     [a,b] by endpoint values and, when the vertex of the parabola is
     interior and k2 > 0, by the discriminant 4 k0 k2 - k1^2 > 0;
  P6 event-tie census (own derivation, see REPORT.txt section 4).
"""
import json
import sys
from fractions import Fraction as Fr
from math import gcd

sys.path.insert(0, __import__('os').path.dirname(__file__))
from xcommon import load, need, row_of, half_domain  # noqa: E402


def d4maps(N):
    return [lambda x, y: (x, y), lambda x, y: (N - x, y), lambda x, y: (x, N - y),
            lambda x, y: (N - x, N - y), lambda x, y: (y, x), lambda x, y: (N - y, x),
            lambda x, y: (y, N - x), lambda x, y: (N - y, N - x)]


def pmul(p, q):
    out = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def padd(p, q):
    n = max(len(p), len(q))
    return [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]


def pscale(p, s):
    return [s * a for a in p]


def peval(p, u):
    return sum(c * u ** i for i, c in enumerate(p))


def positive_on(p, a, b):
    """Exact: p (degree <= 2) > 0 on the closed interval [a,b]."""
    p = p + [0] * (3 - len(p))
    k0, k1, k2 = p
    if not (peval(p, a) > 0 and peval(p, b) > 0):
        return False
    if k2 > 0:
        v = Fr(-k1, 1) / (2 * k2)
        if a < v < b and not (4 * k0 * k2 - k1 * k1 > 0):
            return False
    return True


def main():
    cert = load(sys.argv[1])
    c, N, A, L = cert['c'], cert['N'], cert['A'], cert['L']
    sites, w, triples, tw, pos = cert['sites'], cert['w'], cert['triples'], cert['tw'], cert['pos']
    out = {'certificate_sha256': cert['sha'], 'sites': len(sites),
           'sites_positive_weight': sum(1 for z in w if z > 0),
           'triples': len(triples), 'triple_orbits': len(c['threshold_orbits'])}
    # P2
    from collections import Counter
    tri_ms = Counter((tuple(sorted(g)), wt) for g, wt in zip(triples, tw))
    for g in d4maps(N):
        for i, (x, y) in enumerate(sites):
            j = pos.get(g(x, y))
            need(j is not None and w[j] == w[i], 'site D4 invariance')
        img = Counter((tuple(sorted(pos[g(*sites[i])] for i in tri)), wt)
                      for (tri, wt), m in tri_ms.items() for _ in range(m))
        need(img == tri_ms, 'triple D4 invariance')
    # also: each listed orbit group is exactly one D4 orbit (format claim)
    for ent in c['threshold_orbits']:
        grp = set(tuple(sorted(t)) for t in ent['triples'])
        need(len(grp) == len(ent['triples']), 'dup triple in group')
        orb = set(tuple(sorted(pos[g(*sites[i])] for i in ent['triples'][0])) for g in d4maps(N))
        need(orb == grp, 'group is one D4 orbit')
    out['P2_D4_invariance'] = True
    # P3
    M = sum(w) + sum(tw)
    gamma = c['minimum_units']
    need(M == c['budget_units'] == 16998427356, 'budget')
    need(17 * gamma > M and gamma == 1000020517, '17 Gamma > M')
    out.update(P3_budget=M, point_budget=sum(w), triple_budget=sum(tw), gamma=gamma,
               seventeen_gamma_minus_M=17 * gamma - M,
               least_integer_threshold=M // 17 + 1)
    # P4, P5, P6
    cur = Fr(0)
    minB_over_A = None
    min_end_margin = None
    min_end_rows = []
    tie_max_ratio = None
    rows_same_line = []
    rows_abut = []
    rows_S0 = []
    ncheck = 0
    for k in range(len(c['entries'])):
        a, b, t, B, C, S, R = row_of(cert, k)
        need(a == cur and a < b and t >= 0 and B > 0, 'row %d basic' % k)
        cur = b
        need(half_domain(cert, k) > 0, 'H>0 row %d' % k)
        # P5: vertex v = (B/2)(s1 e_th + s2 e_th_perp); parent axes
        # e_phi = (1-u^2, 2u)/(1+u^2), e_phi_perp = (-2u, 1-u^2)/(1+u^2).
        # |<v, e>| < A/2  <=>  A R (1+u^2) - sg * B * P(u) > 0, where
        # P = 2R(1+u^2)<v,e>/B is a polynomial in u.
        one_m = [1, 0, -1]           # 1 - u^2
        two_u = [0, 2]               # 2u
        ephi = (one_m, two_u)
        ephp = (pscale(two_u, -1), one_m)
        eth = (C, S)
        etp = (-S, C)
        lhs = pscale([1, 0, 1], A * R)
        for s1 in (1, -1):
            for s2 in (1, -1):
                vx = s1 * eth[0] + s2 * etp[0]
                vy = s1 * eth[1] + s2 * etp[1]
                for e in (ephi, ephp):
                    P = padd(pscale(e[0], vx), pscale(e[1], vy))
                    for sg in (1, -1):
                        poly = padd(lhs, pscale(P, -sg * B))
                        need(positive_on(poly, a, b), 'containment row %d' % k)
                        ncheck += 1
        # endpoint margin (information): A - B max_{u in {a,b}} (|cos d|+|sin d|)
        for u in (a, b):
            cu, su = (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)
            cd = (C * cu + S * su) / R
            sd = (S * cu - C * su) / R
            mg = A - B * (abs(cd) + abs(sd))
            if min_end_margin is None or mg < min_end_margin:
                min_end_margin, min_end_rows = mg, [k]
            elif mg == min_end_margin and k not in min_end_rows:
                min_end_rows.append(k)
        # P6 ties
        if S == 0:
            rows_S0.append(k)
        else:
            g = gcd(C, S)
            if abs(C // g) <= N and abs(S // g) <= N:
                rows_same_line.append(k)
            m = max(abs(C // g), abs(S // g))
            tie_max_ratio = m if tie_max_ratio is None else min(tie_max_ratio, m)
        if (B * R * cert['D']).denominator == 1:
            rows_abut.append(k)
    need(cur * cur + 2 * cur > 1, 'coverage beyond sqrt2-1')
    out.update(rows=len(c['entries']), b_last=str(cur), containment_polynomials_checked=ncheck,
               min_endpoint_margin=str(min_end_margin), min_endpoint_margin_rows=min_end_rows[:10],
               tie_min_over_rows_max_abs_C_S_over_g=tie_max_ratio, N=N,
               tie_rows_same_line_possible=rows_same_line, tie_rows_abut_possible=rows_abut,
               tie_rows_S_zero=rows_S0,
               status='PASS' if not (rows_same_line or rows_abut or rows_S0) else 'PASS_WITH_TIES')
    print(json.dumps(out, indent=1))
    if len(sys.argv) > 2:
        open(sys.argv[2], 'w').write(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
