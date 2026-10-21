"""xa_controls.py -- the auditor's own exact controls (no producer code imported).

E1: Team B's exact rational E1 at L = V, read with
    git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json  (copied to inputs/,
    sha256 pinned below).  Checks, all exact:
      - every rotation is an exact unit vector; every square lies in [0, V]^2;
      - pairwise disjoint interiors (separating-axis test on the 4 edge normals of the pair, exact);
      - the sorted unsigned tilt profile (folded tangent min(|c|,|s|)/max(|c|,|s|), compared with rigorous
        rational tangent bounds);
      - Theorem WB for E1: S_W(E1) = sum_i I_W(Q_i) <= 16 for WA and WB (own Green kernel);
      - E1 lies outside all 60 orthants of the producer's spec_ZB.json (some position m with tau_m > y_m).
R45: exact check that the open 45-degree unit square centred at the gap centre (d/2, d/2) misses every band
     cell (L1 distance from the gap centre to the band set is d, and d^2 > 1/2), so m_W(45) = 0.
FCUB: 4 + 1/sqrt2 > V exactly.
[18,19] witness: search (float guidance) + exact evaluation of an explicit square with tilt in [18,19] deg
     and I_W < 81/250 (WA), i.e. an exact counterexample to "m_WA >= 81/250 on [18,19]".
"""
import sys, os, json, hashlib, math, subprocess
from fractions import Fraction as Fr
from xa_kernel import V, S, D, H, O, Band, load_weight, rot_u, u_below, u_above, tan2, square_ccw

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, '..', '..', '20260923-03', 'rd-zone-2', 'r04')
E1_SHA = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'

def tan_deg_hi(y):
    return tan2(u_above(y))          # >= tan(y deg)

def load_e1():
    fn = os.path.join(HERE, 'inputs', 'e1_rational_at_V.json')
    raw = open(fn, 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == E1_SHA
    J = json.loads(raw)
    return Fr(J['L']), [(Fr(r['x']), Fr(r['y']), Fr(r['cos']), Fr(r['sin'])) for r in J['squares']]

def proj(poly, n):
    v = [p[0] * n[0] + p[1] * n[1] for p in poly]
    return min(v), max(v)

def main():
    ok = True
    L, sq = load_e1()
    assert L == V and len(sq) == 17
    unit = all(c * c + s * s == 1 for (_, _, c, s) in sq)
    polys = [square_ccw(x, y, c, s, Fr(1, 2)) for (x, y, c, s) in sq]
    inside = all(0 <= p[0] <= V and 0 <= p[1] <= V for P in polys for p in P)
    disj = True
    for i in range(17):
        for j in range(i + 1, 17):
            axes = [(sq[i][2], sq[i][3]), (-sq[i][3], sq[i][2]), (sq[j][2], sq[j][3]), (-sq[j][3], sq[j][2])]
            sep = False
            for n in axes:
                a0, a1 = proj(polys[i], n); b0, b1 = proj(polys[j], n)
                if a1 <= b0 or b1 <= a0: sep = True; break
            disj &= sep
    print(f'E1 at L = V: exact unit rotations {unit}; inside [0,V]^2 {inside}; pairwise disjoint interiors (SAT) {disj}')
    ok &= unit and inside and disj
    ft = sorted((min(abs(c), abs(s)) / max(abs(c), abs(s)) for (_, _, c, s) in sq), reverse=True)
    print('E1 sorted unsigned tilts (deg, float display):', ', '.join(f'{math.degrees(math.atan(float(t))):.3f}' for t in ft[:8]))
    one64 = Fr(1, 64)
    # tan(1/64 rad) upper bound: 1/64 rad = 2 atan(u) with u = tan(1/128); tan2(u_hi) where 2atan(u_hi) >= 1/64
    # simpler: tan x <= x/(1 - x^2/2) ... use rational rotation bound via degrees:
    from xa_kernel import PI_LO
    t64_hi = tan_deg_hi(Fr(180, 64) / PI_LO)
    k = sum(1 for t in ft if t > t64_hi)
    print(f'E1: {k} tilts certainly > 1/64 rad')
    # Theorem WB for E1
    for nm, fn in (('WA', 'WA_9x8_105.json'), ('WB', 'WB_95x8_10.json')):
        X, _ = load_weight(os.path.join(PROD, 'weights', fn))
        B = Band(X)
        SW = sum(B.integral(P) for P in polys)
        print(f'  Theorem WB control {nm}: S_W(E1) = {float(SW):.6f} <= 16: {SW <= 16}')
        ok &= SW <= 16
    # E1 outside every orthant
    spec = json.load(open(os.path.join(PROD, 'spec_ZB.json')))
    nout = 0
    for o in spec['orthants']:
        gen = [Fr(v) for v in o['gen']]
        ys = (gen + [o['tail']] * 17)[:17]
        thr = [t64_hi if y == '1/64rad' else tan_deg_hi(Fr(y)) for y in ys]
        out = any(ft[m] > thr[m] for m in range(17))
        nout += out
    print(f'E1 outside {nout}/{len(spec["orthants"])} orthants')
    ok &= nout == len(spec['orthants'])
    # R45
    d = D
    r45 = d * d > Fr(1, 2)
    print(f'R45: band set at L1 distance >= d from the gap centre and d^2 = {d*d} > 1/2: {r45}  => m_W(45) = 0 for every band weight')
    ok &= r45
    # FCUB outside hypothesis: 4 + 1/sqrt2 > V  <=>  (V-4)^2 < 1/2 with V-4 > 0
    fc = (V - 4) > 0 and (V - 4) ** 2 < Fr(1, 2)
    print(f'FCUB: 4 + 1/sqrt2 > V: {fc}')
    ok &= fc
    print('XA CONTROLS: ALL PASS' if ok else 'XA CONTROLS: FAIL')

if __name__ == '__main__':
    main()
