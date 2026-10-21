#!/usr/bin/env python3
"""ext461-analytic negative control with the actual packing E1 (exact rational
version at L = V from Team B, commit 49d4f23).

1. Re-verify exactly that the 17 given unit squares form an admissible packing in
   [0,V]^2 (cos^2+sin^2=1 exactly; all 68 vertices in [0,V]^2; for every pair a
   separating edge-normal axis whose projections overlap at most in one point).
2. Scale by lam = L/V (L = 4613/1000, the certificate's container) and shrink
   each square about its centre by (1 - 10^-9). The 17 closed squares are then
   pairwise DISJOINT closed sets inside [0,L]^2 (each lies in the open scaled
   square). The counting lemma of EXT461 must give sum_i C(Q_i) <= M.
3. Report each C(Q_i) (exact logical charge: point membership in the closed
   rotated square, triple counted iff >= 2 of 3 sites inside) versus Gamma.
Replay:
  git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json > /tmp/e1.json   (any scratch path)
  /opt/homebrew/bin/python3 e1_control.py <global-certificate.json> <e1_rational_at_V.json>
"""
from fractions import Fraction as Fr
import json, sys, hashlib

def d4(x, y, Z):
    s = set()
    for u, v in ((x, y), (y, x)):
        for X in (u, Z - u):
            for Y in (v, Z - v):
                s.add((X, Y))
    return sorted(s)

def main(cpath, epath):
    craw = open(cpath, 'rb').read()
    assert hashlib.sha256(craw).hexdigest() == '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
    c = json.loads(craw); L = Fr(c['L']); D = c['coordinate_denominator']; Z = int(L * D)
    sites = []; ws = []
    for x, y, w in c['point_orbits']:
        for p in d4(x, y, Z):
            sites.append((Fr(p[0], D), Fr(p[1], D))); ws.append(w)
    tri = []
    for g in c['threshold_orbits']:
        for t in g['triples']:
            tri.append((tuple(t), g['weight']))
    M = sum(ws) + sum(w for _, w in tri); G = c['minimum_units']
    e = json.load(open(epath)); V = Fr(e['L'])
    assert V == Fr(11689, 2500)
    sq = [(Fr(s['x']), Fr(s['y']), Fr(s['cos']), Fr(s['sin'])) for s in e['squares']]
    assert len(sq) == 17
    def verts(x, y, co, si, side):
        h = side / 2
        return [(x + co * dx - si * dy, y + si * dx + co * dy) for dx, dy in ((-h, -h), (h, -h), (h, h), (-h, h))]
    # 1. admissibility at V
    for x, y, co, si in sq:
        assert co * co + si * si == 1
        for vx, vy in verts(x, y, co, si, Fr(1)):
            assert 0 <= vx <= V and 0 <= vy <= V
    touching = 0
    for i in range(17):
        for j in range(i + 1, 17):
            Pi = verts(*sq[i], Fr(1)); Pj = verts(*sq[j], Fr(1))
            axes = [(sq[i][2], sq[i][3]), (-sq[i][3], sq[i][2]), (sq[j][2], sq[j][3]), (-sq[j][3], sq[j][2])]
            ok = False; tight = False
            for nx, ny in axes:
                pi = [nx * X + ny * Y for X, Y in Pi]; pj = [nx * X + ny * Y for X, Y in Pj]
                if max(pi) <= min(pj) or max(pj) <= min(pi):
                    ok = True
                    if max(pi) == min(pj) or max(pj) == min(pi): tight = True
                    break
            assert ok, (i, j)
            touching += tight
    # 2./3. scaled, shrunk squares and their exact charges
    lam = L / V; side = lam * (1 - Fr(1, 10**9))
    charges = []
    for x, y, co, si in sq:
        cx, cy = lam * x, lam * y; h = side / 2
        inside = set()
        for k, (px, py) in enumerate(sites):
            dx, dy = px - cx, py - cy
            if abs(co * dx + si * dy) <= h and abs(-si * dx + co * dy) <= h:
                inside.add(k)
        ch = sum(ws[k] for k in inside) + sum(w for t, w in tri if sum(1 for k in t if k in inside) >= 2)
        charges.append(ch)
    total = sum(charges)
    out = {'status': 'PASS' if total <= M else 'FAIL_COUNTING_LEMMA',
           'E1_admissible_at_V_exact': True, 'pairs_with_exact_contact_on_separating_axis': touching,
           'scale_L_over_V': str(lam), 'scaled_side_after_shrink': str(side),
           'budget_M': M, 'sum_of_17_charges': total, 'M_minus_sum': M - total,
           'Gamma': G, 'squares_with_charge_ge_Gamma': sum(1 for x in charges if x >= G),
           'min_charge': min(charges), 'max_charge': max(charges),
           'charges': charges}
    print(json.dumps(out, indent=1))
    if total > M: sys.exit(1)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
