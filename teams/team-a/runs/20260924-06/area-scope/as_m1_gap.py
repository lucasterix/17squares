"""as_m1_gap.py -- candidate mechanism M1 (a second weight family supported where band weights vanish).
Setting of RD_ZONE2 (period s = 3937/4000, phase cell Pi = [d,s]^2, band cells B_kl = [d,s]^2 + s(k,l), k,l=0..3).
Checks EXACTLY:
 (G1) the gap-centre phase p* = (d/2,d/2) has 25 lattice points p* + s Z^2 in the open container (0,V)^2,
      and every non-band phase (a coordinate in (0,d) mod s) has >= 20;
 (G2) explicit placements, each inside [0,V]^2:
      A0  tilt 0 centred (3/5,3/5): contains the closed band cell B_00, misses the other 15 -> N_p = 1 for EVERY p in Pi;
          contains exactly one point of p* + sZ^2;
      X6  tilt 2 atan(13/250) (in (5.7912, 6] deg) centred (3/5,3/5): same two properties;
      E45 45-degree square centred at the gap centre g_11 = (s+d/2, s+d/2): misses all 16 band cells (N_p = 0 for
          every p in Pi) and contains exactly one point of p* + sZ^2;
 (G3) the certificate inequality fails for every mixing weight lam in [0,1] (see REPORT):
      per-square values 1 (A0, X6) and lam (E45) sum to 16 + lam <= capacity 16 + 9 lam;
 (G4) general non-band phase measures: kappa = (1 + (1-s)/(s+d-1))^2 < 9/8, which makes the separable count fail on
      (45 ; 0^16) for every phase measure on the period-s torus (proof in REPORT; kappa is the only number used)."""
from fractions import Fraction as Fr
from as_geom import rot_from_u, width, in_int, rect_inside_int, rect_disjoint_int, inside_container, \
    in_diamond, rect_disjoint_diamond, diamond_inside_container
from as_kernel import w_lo_hi_mono

V = Fr(11689, 2500); S = Fr(3937, 4000); D = V - 4 * S; H = S - D
BAND = {(k, l): ((D + k * S, S + k * S), (D + l * S, S + l * S)) for k in range(4) for l in range(4)}

def coset_count_1d(px):
    return sum(1 for k in range(-2, 8) if 0 < px + k * S < V)

def main():
    ok = True
    ps = D / 2
    pts = [(ps + a * S, ps + b * S) for a in range(-2, 8) for b in range(-2, 8)]
    inside = [P for P in pts if 0 < P[0] < V and 0 < P[1] < V]
    g1a = len(inside) == 25
    # non-band phases: p_x in (0,d) gives 5, p_x in [d,s] gives 4 (endpoints of the coordinate ranges checked)
    g1b = all(coset_count_1d(px) == 5 for px in [Fr(1, 10 ** 9), D / 2, D - Fr(1, 10 ** 9)]) and \
          all(coset_count_1d(px) == 4 for px in [D, (D + S) / 2, S])
    # monotone structure: count of p + sZ in (0,V) is 5 on (0,d) since 0 < p, p+4s < d+4s = V, p+5s > V, p-s < 0
    g1c = (4 * S + D == V) and (5 * S > V) and (S > D)
    print(f'(G1) 25 gap-centre lattice points in (0,V)^2: {g1a}; 5 per coordinate on (0,d), 4 on [d,s]: {g1b and g1c}')
    ok &= g1a and g1b and g1c

    def band_exact_one(Q):
        return rect_inside_int(BAND[(0, 0)], Q) and all(rect_disjoint_int(BAND[k], Q) for k in BAND if k != (0, 0))
    def gap_count(Q):
        return sum(1 for P in inside if in_int(P, Q))
    c0 = (Fr(3, 5), Fr(3, 5))
    A0 = (c0, Fr(1), Fr(0))
    cs, sn = rot_from_u(Fr(13, 250)); X6 = (c0, cs, sn)
    w6lo, w6hi = w_lo_hi_mono(6)
    tilt_ok = width(cs, sn) > Fr(5479, 5000) and width(cs, sn) < w6lo
    for name, Q in [('A0', A0), ('X6', X6)]:
        b = band_exact_one(Q); gc = gap_count(Q); inc = inside_container(Q, V)
        print(f'(G2) {name}: band count 1 for every p in Pi: {b}; gap-centre count = {gc}; inside [0,V]^2: {inc}')
        ok &= b and gc == 1 and inc
    print(f'(G2) X6 tilt 2 atan(13/250): width {float(width(cs, sn)):.6f} in (5479/5000, w(6 deg)): {tilt_ok}')
    ok &= tilt_ok
    g = (S + D / 2, S + D / 2)
    e_band0 = all(rect_disjoint_diamond(BAND[k], g) for k in BAND)
    e_gc = sum(1 for P in inside if in_diamond(P, g))
    e_in = diamond_inside_container(g, V)
    print(f'(G2) E45 at g_11: misses all 16 band cells: {e_band0}; gap-centre count = {e_gc}; inside: {e_in}')
    ok &= e_band0 and e_gc == 1 and e_in
    # (G3): for lam in [0,1]: sum = 16*1 + lam ; capacity = 16(1-lam) + 25 lam = 16 + 9 lam. Linear in lam: check ends.
    g3 = all(16 + lam <= 16 * (1 - lam) + 25 * lam for lam in (Fr(0), Fr(1)))
    print(f'(G3) separable count 16 + lam <= capacity 16 + 9 lam on [0,1] (linear, ends checked): {g3}')
    ok &= g3
    kappa = (1 + (1 - S) / (S + D - 1)) ** 2
    g4 = kappa < Fr(9, 8) and S + D - 1 < 2 * S - 1 and S + D - 1 > 0
    print(f'(G4) kappa = {float(kappa):.6f} < 9/8 and window length s+d-1 < 2s-1: {g4}')
    ok &= g4
    print('M1 GAP-FAMILY OBSTRUCTION CHECK PASS' if ok else 'M1 GAP-FAMILY OBSTRUCTION CHECK FAIL')

if __name__ == '__main__':
    main()
