"""rdz_obstr45.py -- exact obstruction for count-refined statements with an UNRESTRICTED exceptional square
(RD_ZONE2.md Section 8).

Configuration R45 (a relaxation, NOT a packing): 16 axis-parallel unit squares centred at the band-cell
centres (o + kS, o + lS), k,l = 0..3, and one unit square at 45 deg centred at the gap centre
g_11 = (S + D/2, S + D/2).  All 17 lie in [0,V]^2.  Claims, each checked exactly:
 (O1) every axis square has N_p = 1 for every phase p in Pi:  H/2 < 1/2 < S - H/2;
 (O2) the 45-degree square has N_p = 0 for every p in Pi: its interior is the open diamond
      |x|+|y| < sqrt(2)/2 around g_11, and every probe point p + S(a,b) has |x|+|y| >= D relative to
      g_11 (the nearest ones are at offsets in [D/2, S - D/2] per coordinate), with D > sqrt(2)/2,
      i.e. D^2 > 1/2;
 (O3) hence sum_i N_p(Q_i) = 16 for every p in Pi, so Lemma P0 / Theorem WB (for every phase measure)
      hold with equality, no square is a zone square with a deficit, and neither Theorem PC nor any
      weighted budget can exclude it: 16 squares of tilt 0 plus ONE square of any tilt up to 45 deg.
 (O4) containment in [0,V]^2.
The pairwise overlaps (neighbouring axis squares overlap by 1 - S; the 45-degree square overlaps four
axis squares) are exactly the information the area route does not use.
"""
from fractions import Fraction as Fr
from rdz_kernel import V, S, D, H, O

def main():
    o1 = H / 2 < Fr(1, 2) < S - H / 2
    # nearest probe offsets from g_11: p_x - (S + D/2) + a S with p_x in [D, S]; for a = 1 the offset
    # lies in [D/2, S - D/2]; for a = 0 in [D/2 - S, -D/2]; others are farther. So |x| >= D/2 and |y| >= D/2.
    o2 = D * D > Fr(1, 2) and D / 2 > 0 and S - D / 2 > D / 2
    axis_ok = all(O + k * S - Fr(1, 2) >= 0 and O + k * S + Fr(1, 2) <= V for k in range(4))
    g = S + D / 2
    diamond_ok = g - Fr(71, 100) >= 0 and g + Fr(71, 100) <= V          # sqrt(2)/2 < 71/100
    o4 = axis_ok and diamond_ok
    print(f"(O1) axis squares at band centres: N_p = 1 for all p in Pi: {o1}")
    print(f"(O2) 45-degree square at the gap centre: N_p = 0 for all p in Pi (D^2 = {float(D*D):.6f} > 1/2): {o2}")
    print(f"(O3) sum_i N_p = 16 * 1 + 0 = 16 <= 16 for every p: {o1 and o2}")
    print(f"(O4) all 17 squares inside [0,V]^2: {o4}")
    ok = o1 and o2 and o4
    print('OBSTRUCTION R45 CHECK PASS' if ok else 'OBSTRUCTION R45 CHECK FAIL')

if __name__ == '__main__':
    main()
