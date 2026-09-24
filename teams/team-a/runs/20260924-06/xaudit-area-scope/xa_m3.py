"""xa_m3.py -- auditor's independent replay of M3-MARGINS (area-scope).  Own code (xa_kernel, xa_geom).
 (a) 4 + sqrt2 + 4s - 2V in [1.350e-5, 1.360e-5]  (exact sqrt2 bracket); identity 4 + sqrt2 - d - V = 4 + sqrt2 + 4s - 2V;
     diamond chord at distance d/2 from its centre on a horizontal line = sqrt2 - d.
 (b) square tan(t/2) = 13/250 centred (o, 2s - 46/100): B_01 in int Q, other 15 band cells disjoint, inside [0,V]^2,
     exact open chord on y = 2s (rational), |chord - 0.864317| < 5e-7.
 (c) f(w) = 4 + 5w - 4w^2 (= 2A + 3l with A = (1+2w-w^2)/2, l = 1+w-w^2, checked symbolically on 3 points):
     f(5479/5000) - V = 1809/6250000; f decreasing for w > 5/8; w(5.8 deg) >= own lower bound > 5/8 and
     f(lower bound) - V < -2.26e-4 (exact)."""
import sys
from fractions import Fraction as Fr
from xa_kernel import V, R2LO, R2HI, w_deg
from xa_geom import sq, rect_in_open, rect_int_disjoint, in_box, chord_h

S = Fr(3937, 4000); D = V - 4 * S; H = S - D; O = D + H / 2
BAND = {(k, l): ((D + k * S, S + k * S), (D + l * S, S + l * S)) for k in range(4) for l in range(4)}


def main():
    ok = True
    lo, hi = 4 + R2LO + 4 * S - 2 * V, 4 + R2HI + 4 * S - 2 * V
    a1 = Fr(1350, 10 ** 8) <= lo and hi <= Fr(1360, 10 ** 8)
    ident = all((4 + r - D - V) == (4 + r + 4 * S - 2 * V) for r in (R2LO, R2HI))
    # diamond |x|+|y| < 1/sqrt2, horizontal line at height d/2 < 1/sqrt2: chord = 2(1/sqrt2 - d/2) = sqrt2 - d
    dia = D / 2 < R2LO / 2
    print(f'(a) 4+sqrt2+4s-2V in [{float(lo):.6e}, {float(hi):.6e}] within [1.350e-5, 1.360e-5]: {a1}; identity: {ident}; d/2 < 1/sqrt2: {dia}')
    ok &= a1 and ident and dia
    Q = sq(O, 2 * S - Fr(46, 100), Fr(13, 250))
    cov = rect_in_open(Q, BAND[(0, 1)]) and all(rect_int_disjoint(Q, BAND[k]) for k in BAND if k != (0, 1))
    ib = in_box(Q, V)
    ch = chord_h(Q, 2 * S)
    near = abs(ch - Fr(864317, 10 ** 6)) < Fr(5, 10 ** 7)
    below = ch < 1 - hi
    print(f'(b) B_01 covered once at every band phase: {cov}; inside [0,V]^2: {ib}; open chord on y = 2s = {float(ch):.9f} '
          f'(= {ch}); matches 0.864317: {near}; < 1 - margin: {below}')
    ok &= cov and ib and near and below
    f = lambda w: 4 + 5 * w - 4 * w * w
    A = lambda w: (1 + 2 * w - w * w) / 2
    l = lambda w: 1 + w - w * w
    sym = all(2 * A(w) + 3 * l(w) == f(w) for w in (Fr(1), Fr(11, 10), Fr(7, 3)))
    w0 = Fr(5479, 5000)
    m0 = f(w0) - V
    wl58 = w_deg(Fr(29, 5))[0]
    m58 = f(wl58) - V
    c = m0 == Fr(1809, 6250000) and wl58 > Fr(5, 8) and m58 < Fr(-226, 10 ** 6)
    print(f'(c) 2A+3l == 4+5w-4w^2: {sym}; f(w0)-V = {m0}; w(5.8 deg) >= {float(wl58):.12f} > 5/8; '
          f'f(w_lo(5.8))-V = {float(m58):.6e} < -2.26e-4: {c}')
    ok &= sym and c
    print('XA M3 CHECK PASS' if ok else 'XA M3 CHECK FAIL')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
