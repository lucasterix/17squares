"""Independent exact re-check of the M5 hypotheses (H), (N1)-(N5) for rows F1-F13.

Adversary m5-flow-adv-proof (Team B r01).  Stdlib only, Fractions only.  Imports NOTHING
from m5-flow.  Inputs: the master's table of CHORD_CORE_THEOREM.tex (thm:four rows F1-F13:
delta, beta, H, S and the constants a, b, S_A^-, E, Z_H, Z_R), typed below from the .tex.
Kernel: pi from Machin 16 atan(1/5) - 4 atan(1/239) (alternating partial sums bracket);
sin/cos on [0,1] by alternating Taylor partial sums (bracketing); degrees via pi bounds and
monotonicity of sin (increasing) / cos (decreasing) on [0, pi/2].

For each row it checks that the master's constants are valid bounds (a <= 1/w(delta),
b <= 1/w(beta), Z_H <= l_H(w(beta))/2, Z_R <= l_R(w(beta))/2, S <= l_H(w(delta)),
S <= l_R(w(beta)), E >= max(0, e_H(w(delta)), e_R(w(beta))) using the correct monotonicity
directions), recomputes the phase window and every (N) condition of M5_THEOREM.tex with the
weakest admissible direction, and prints exact margins (floats only for display).
Replay: python indep_rows.py   -> 'INDEP ROWS OK: 13 rows'
"""
from fractions import Fraction as F

V = F(11689, 2500)
D = 10 ** 40


def dn(x):
    return F(x.numerator * D // x.denominator, D)


def up(x):
    return -dn(-x)


def atan_br(x, n=60):
    s, t = F(0), x
    sums = []
    for j in range(n):
        s += (-1) ** j * x ** (2 * j + 1) / (2 * j + 1)
        sums.append(s)
    return min(sums[-1], sums[-2]), max(sums[-1], sums[-2])


a5 = atan_br(F(1, 5)); a239 = atan_br(F(1, 239))
PI_LO = dn(16 * a5[0] - 4 * a239[1]); PI_HI = up(16 * a5[1] - 4 * a239[0])
assert F(314159265358979, 10 ** 14) < PI_LO < PI_HI < F(314159265358980, 10 ** 14)


def sin_br(x, n=30):
    s, t, sums = F(0), x, []
    for j in range(n):
        s += t; sums.append(s); t = -t * x * x / ((2 * j + 2) * (2 * j + 3))
    return dn(min(sums[-1], sums[-2])), up(max(sums[-1], sums[-2]))


def cos_br(x, n=30):
    s, t, sums = F(0), F(1), []
    for j in range(n):
        s += t; sums.append(s); t = -t * x * x / ((2 * j + 1) * (2 * j + 2))
    return dn(min(sums[-1], sums[-2])), up(max(sums[-1], sums[-2]))


def cs_bounds(val, unit):
    if unit == 'rad':
        lo = hi = F(val)
    else:
        lo, hi = F(val) * PI_LO / 180, F(val) * PI_HI / 180
    assert 0 <= lo <= hi <= 1
    return (cos_br(hi)[0], cos_br(lo)[1]), (sin_br(lo)[0], sin_br(hi)[1])


def ell(h, w):
    return w - h * (w * w - 1)


def e(h, w):
    return 1 - w + h * (w * w - 1) / 2


# master table (CHORD_CORE_THEOREM.tex, thm:four instances): name, delta, unit, beta(deg), H, S, a, b, SA, E, ZH, ZR, |W|
T = """F1 1/64 rad 8.28 1 0.934615436 0.984734356 0.88215557 0.984257382 0.000120161 0.424283819 0.470513943 0.000182707
F2 0.5 deg 8.28 1 0.934574228 0.99138638 0.88215557 0.991236052 0.000037745 0.424283819 0.470513943 0.000265123
F3 2 deg 8.27 1 0.934755636 0.966846519 0.882270445 0.964533849 0.000587914 0.424377323 0.470553175 0.0000413735
F4 3 deg 8.24 1 0.934829731 0.951506028 0.882615408 0.946437027 0.001298741 0.424657836 0.470670835 0.000310614
F5 3.5 deg 8.23 1 0.932909112 0.944123613 0.882730509 0.937313994 0.001751334 0.42475134 0.470710044 0.0001849825
F6 4 deg 8.2 0.9992 0.928155047 0.936925672 0.883076156 0.928258761 0.002210358 0.42514479 0.470375891 0.000103713
F7 4.1 deg 8.16 0.9967 0.926672312 0.935507753 0.883537816 0.926779969 0.002140902 0.425869523 0.469129739 0.000107657
F8 4.2 deg 8.12 0.9943 0.925198659 0.934096961 0.884000389 0.925302319 0.002072504 0.42657692 0.467952832 0.0001036585
F9 4.3 deg 8.08 0.9918 0.923727296 0.932693254 0.884463879 0.923854706 0.001990717 0.427295011 0.466733044 0.0001274085
F10 4.4 deg 8.04 0.9894 0.92226479 0.931296592 0.884928287 0.922407593 0.001910313 0.427995894 0.46558198 0.0001428015
F11 4.5 deg 8.01 0.9869 0.920937795 0.929906935 0.885277196 0.920991255 0.001816158 0.428616029 0.464340719 0.00005346
F12 4.6 deg 7.97 0.9845 0.919486435 0.928524243 0.885743215 0.919574773 0.001723712 0.429310791 0.463213935 0.0000883365
F13 4.7 deg 7.76 0.9759 0.91918292 0.927148478 0.888205 0.919186088 0.001119008 0.432370017 0.45964926 0.000012672"""


def check_row(line):
    f = line.split()
    name, delta, unit = f[0], F(f[1]), f[2]
    beta, H, S, a, b, SA, E, ZH, ZR, Wm = [F(x) for x in f[3:]]
    R = V - 4 * H
    ok = {}
    (cdl, cdh), (sdl, sdh) = cs_bounds(delta, unit)
    (cbl, cbh), (sbl, sbh) = cs_bounds(beta, 'deg')
    wdl, wdh, wbl, wbh = cdl + sdl, cdh + sdh, cbl + sbl, cbh + sbh
    kap = cbh * sbh                       # kappa >= cos(beta) sin(beta)
    ok['H'] = 0 < H <= 1 and 5 * H > V and F(1, 2) < R < H
    ok['a<=1/w(d)'] = a * wdh <= 1
    ok['b<=1/w(b)'] = b * wbh <= 1
    ok['a>=b'] = a >= b
    ok['chain'] = 2 + a + 2 * b > V
    # l_H, l_R decreasing on [1, sqrt2] (H, R > 1/2): lower bound at the upper width
    ok['S<=l_H(w(d))'] = 0 < S <= 1 and S <= ell(H, wdh)
    ok['S<=l_R(w(b))'] = S <= ell(R, wbh)
    ok['ZH'] = ZH <= ell(H, wbh) / 2
    ok['ZR'] = ZR <= ell(R, wbh) / 2
    # e_H is convex (e_H'' = H > 0): on [wdl, wdh] (which contains w(delta)) its max is at an endpoint
    eH_up = max(e(H, wdl), e(H, wdh))
    # e_R(w) < 0 on (1, sqrt2] when R < 2/(1+sqrt2): R*(w+1)/2 < 1 for w <= 3/2
    assert R * F(5, 2) / 2 < 1
    ok['E'] = E >= max(F(0), eH_up)
    Pm = [1 + (2 * k - 1) * b / 2 for k in (1, 2, 3)]
    Pp = [V - 1 - (7 - 2 * k) * b / 2 for k in (1, 2, 3)]
    Z = [ZH, ZH, ZR]
    cm = max([V - 1 + E - 3 * S] + [Pp[k] - Z[k] - (k + 1) * S for k in range(3)])
    cp = min([S] + [Pm[k] + Z[k] - (k + 1) * S for k in range(3)])
    ok['window'] = cm < cp
    ok['window width equals master |W|'] = (cp - cm == Wm)
    dm, dp = V - 2 * cp - 3 * S, V - 2 * cm - 3 * S
    ok['N1'] = 0 < dm and dp < S
    ok['N2'] = 3 * S - dp >= 1 and 2 * S >= 1
    rho3 = V - cm - 3 * S
    ok['N3'] = rho3 <= 1 and Pm[0] > rho3 and Pp[2] < cm + 3 * S and wbl > rho3
    Ymin = min(F(1), (wbl - rho3) / kap, R + dm / kap)
    ok['N4'] = 3 * H + 1 + Ymin > V
    rho = V - 3 * H - Ymin
    ustar = wbl / 2 - rho * kap if rho >= 0 else None
    ok['N5'] = ustar is not None and 2 * cp + 6 * S - V - 2 * ustar < 2 * b
    margin = 2 * b - (2 * cp + 6 * S - V - 2 * ustar)
    return name, ok, Ymin, ustar, margin, cm, cp


if __name__ == '__main__':
    allok = True
    for line in T.splitlines():
        name, ok, Ymin, ustar, margin, cm, cp = check_row(line)
        bad = [k for k, v in ok.items() if not v]
        allok = allok and not bad
        print(name, 'OK' if not bad else 'FAIL %s' % bad, 'Ymin %.5f u* %.5f N5-margin %.5f window [%.9f, %.9f]'
              % (float(Ymin), float(ustar), float(margin), float(cm), float(cp)))
    assert allok
    print('INDEP ROWS OK: 13 rows')
