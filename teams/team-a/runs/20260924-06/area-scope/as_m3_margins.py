"""as_m3_margins.py -- candidate mechanism M3 (couple the exceptional square's footprint with line/chord budgets).
Exact numbers only:
 (M3-a) idealised band-row line budget next to a 45-degree square at a gap centre (period s):
        4 unit chords + chord of the diamond on the band-row edge line at distance d/2 from its centre
        = 4 + sqrt2 - d ; margin over V is 4 + sqrt2 + 4s - 2V, bracketed exactly (tiny positive).
 (M3-b) the premise "each of the four band-row squares has chord >= 1 on that line" fails for a 6-degree square that
        still covers its band cell exactly once at every band phase: explicit square (tan(t/2)=13/250, centre
        (o, 2s - 46/100)) contains the closed band cell B_01, misses the other 15 band cells, lies in [0,V]^2, and its
        open chord on the line y = 2s (top edge of band row 1) is < 1 - (margin of M3-a) by a wide gap.
 (M3-c) H16-R3 grid lemma (Lemma F): needs 2A(w) + 3l(w) > V with A = (1+2w-w^2)/2, l = 1+w-w^2, i.e.
        4 + 5w - 4w^2 > V.  At w0 = 5479/5000 margin 1809/6250000 > 0; at every w >= w(5.8 deg) it is negative
        (the expression is decreasing for w > 5/8), so the line-grid mechanism that handles an arbitrary square
        stops at 5.79 deg exactly where H16-R3 stops."""
from fractions import Fraction as Fr
from as_kernel import w_lo_hi_mono
V = Fr(11689, 2500); S = Fr(3937, 4000); D = V - 4 * S
R2LO, R2HI = Fr(14142135, 10 ** 7), Fr(14142136, 10 ** 7)   # sqrt2 bracket
assert R2LO ** 2 < 2 < R2HI ** 2
def main():
    ok = True
    mlo, mhi = 4 + R2LO + 4 * S - 2 * V, 4 + R2HI + 4 * S - 2 * V
    print(f'(M3-a) margin 4+sqrt2+4s-2V in [{float(mlo):.3e}, {float(mhi):.3e}] (positive: {mlo > 0})')
    ok &= mlo > 0
    from as_geom import rot_from_u, rect_inside_int, rect_disjoint_int, inside_container
    H = S - D; O = D + H / 2
    band = {(k, l): ((D + k * S, S + k * S), (D + l * S, S + l * S)) for k in range(4) for l in range(4)}
    cs, sn = rot_from_u(Fr(13, 250)); cx, cy = O, 2 * S - Fr(46, 100); Q = ((cx, cy), cs, sn)
    y0 = 2 * S
    # chord of int Q on y = y0: |(x-cx)cs + (y0-cy)sn| < 1/2 and |-(x-cx)sn + (y0-cy)cs| < 1/2 (cs, sn > 0)
    a0, b0 = (y0 - cy) * sn, (y0 - cy) * cs
    lo = max(cx + (-Fr(1, 2) - a0) / cs, cx + (b0 - Fr(1, 2)) / sn)
    hi = min(cx + (Fr(1, 2) - a0) / cs, cx + (b0 + Fr(1, 2)) / sn)
    chord = max(Fr(0), hi - lo)
    cover1 = rect_inside_int(band[(0, 1)], Q) and all(rect_disjoint_int(band[k], Q) for k in band if k != (0, 1))
    inc = inside_container(Q, V)
    print(f'(M3-b) 6-deg band-row square: covers B_01 once at every band phase: {cover1}; inside: {inc}; chord on y=2s = {float(chord):.6f} < 1 - margin: {chord < 1 - mhi}')
    ok &= cover1 and inc and chord < 1 - mhi
    f = lambda w: 4 + 5 * w - 4 * w * w
    w0 = Fr(5479, 5000)
    m0 = f(w0) - V
    wlo58, _ = w_lo_hi_mono(Fr(29, 5))
    m58 = f(wlo58) - V
    print(f'(M3-c) 4+5w-4w^2-V at w0: {m0} (= 1809/6250000: {m0 == Fr(1809, 6250000)}); at w >= w(5.8 deg): < {float(m58):.3e} (negative: {m58 < 0})')
    ok &= m0 == Fr(1809, 6250000) and m58 < 0 and wlo58 > Fr(5, 8)
    print('M3 MARGINS CHECK PASS' if ok else 'M3 MARGINS CHECK FAIL')
if __name__ == '__main__':
    main()
