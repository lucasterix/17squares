"""Independent exact kernel for the computational audit of TEAM-B-R01-M5 (m5-flow).

Team B adversary m5-flow-adv-comp, round 20260922-01.  Standard library only.
Imports NO producer code.  Every certified quantity is a fractions.Fraction.

  * pi from Machin's formula pi/4 = 4 atan(1/5) - atan(1/239), certified by the
    Gaussian-integer identity (5+i)^4 (239-i) = 114244 (1+i) and the enclosure of
    4 atan(1/5) - atan(1/239) in (0, pi/2)  [producer used Gauss' 18/57/239 formula];
  * sin, cos on [0,1] by Taylor polynomials with the Lagrange remainder
    |R| <= x^(n+1)/(n+1)!  [producer used alternating partial sums];
  * the row constants: the producer's stored free choices (delta, beta, H, S) and its
    stored derived rationals (a, b, E, Z_H, Z_R) are RE-VERIFIED against hypotheses (H)
    of M5_THEOREM.tex with this kernel; c_-, c_+ are recomputed from the formula.
    lRin, lRout, w_delta^-, w_beta^+ are computed here (own rounding).
"""
from fractions import Fraction as F
import json
from pathlib import Path

V = F(11689, 2500)
DEN = 10 ** 40
HERE = Path(__file__).resolve().parent
PRODUCER = HERE.parent / 'm5-flow'


def rdown(x, n=DEN):
    return F((x.numerator * n) // x.denominator, n)


def rup(x, n=DEN):
    return -rdown(-x, n)


def atan_recip(k, n=45):
    """enclosure of atan(1/k), k >= 2, from the alternating series (terms decrease)."""
    x = F(1, k)
    s = F(0)
    for j in range(n):
        s += (-1) ** j * x ** (2 * j + 1) / (2 * j + 1)
    t = x ** (2 * n + 1) / (2 * n + 1)          # |first omitted term|, sign (-1)^n
    return (s, s + t) if n % 2 == 0 else (s - t, s)


def _gauss_machin():
    z = (1, 0)
    def mul(p, q):
        return (p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0])
    for _ in range(4):
        z = mul(z, (5, 1))
    z = mul(z, (239, -1))
    return z


assert _gauss_machin() == (114244, 114244)
_A5 = atan_recip(5)
_A239 = atan_recip(239)
_SUM_LO = 4 * _A5[0] - _A239[1]
_SUM_HI = 4 * _A5[1] - _A239[0]
assert 0 < _SUM_LO and _SUM_HI < F(3, 2)       # so the sum is pi/4 (not pi/4 + 2k pi)
PI_LO = rdown(4 * _SUM_LO)
PI_HI = rup(4 * _SUM_HI)
assert PI_HI - PI_LO < F(1, 10 ** 38)


def _fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def sin_enc(x, n=40):
    """[lo, hi] containing sin x for rational 0 <= x <= 1."""
    assert 0 <= x <= 1
    s = F(0)
    for j in range(n):
        s += (-1) ** j * x ** (2 * j + 1) / _fact(2 * j + 1)
    r = x ** (2 * n + 1) / _fact(2 * n + 1)     # Lagrange bound, |sin^(k)| <= 1
    return rdown(s - r), rup(s + r)


def cos_enc(x, n=40):
    assert 0 <= x <= 1
    s = F(0)
    for j in range(n):
        s += (-1) ** j * x ** (2 * j) / _fact(2 * j)
    r = x ** (2 * n) / _fact(2 * n)
    return rdown(s - r), rup(s + r)


def angle_enc(value, unit):
    """(cos_lo, cos_hi, sin_lo, sin_hi) of an angle in (0, 1] rad given exactly in rad or deg."""
    v = F(value)
    if unit == 'rad':
        xl = xh = v
    else:
        xl, xh = v * PI_LO / 180, v * PI_HI / 180
    assert 0 < xl <= xh <= 1
    cl = cos_enc(xh)[0]; ch = cos_enc(xl)[1]       # cos decreasing on [0,1]
    sl = sin_enc(xl)[0]; sh = sin_enc(xh)[1]       # sin increasing on [0,1]
    return cl, ch, sl, sh


def ell(h, w):
    return w - h * (w * w - 1)


def ewall(h, w):
    return 1 - w + h * (w * w - 1) / 2


# rows: name -> (delta, unit, beta_deg, H, S) as written in M5_THEOREM.tex / master table
ROW_CHOICES = {
    'F1': ('1/64', 'rad', '207/25', '1', '233653859/250000000'),
    'F2': ('1/2', 'deg', '207/25', '1', '0.934574228'),
    'F3': ('2', 'deg', '827/100', '1', '0.934755636'),
    'F4': ('3', 'deg', '206/25', '1', '0.934829731'),
    'F5': ('7/2', 'deg', '823/100', '1', '0.932909112'),
    'F6': ('4', 'deg', '41/5', '0.9992', '0.928155047'),
    'F7': ('4.1', 'deg', '8.16', '0.9967', '0.926672312'),
    'F8': ('4.2', 'deg', '8.12', '0.9943', '0.925198659'),
    'F9': ('4.3', 'deg', '8.08', '0.9918', '0.923727296'),
    'F10': ('4.4', 'deg', '8.04', '0.9894', '0.92226479'),
    'F11': ('4.5', 'deg', '8.01', '0.9869', '0.920937795'),
    'F12': ('4.6', 'deg', '7.97', '0.9845', '0.919486435'),
    'F13': ('4.7', 'deg', '7.76', '0.9759', '0.91918292'),
}
ROWS = ['F%d' % k for k in range(1, 14)]

# merged line order: q0 r3 q1 r2 q2 r1 q3 r0.  Line = (alpha, sgn, j): L(c) = alpha + sgn*c.
NAMES = ['q0', 'r3', 'q1', 'r2', 'q2', 'r1', 'q3', 'r0']
IS_Q = [True, False, True, False, True, False, True, False]


def stored_params(name):
    """producer's derived rationals from certificate_m5.json (data, re-verified below)."""
    d = json.loads((PRODUCER / 'certificate_m5.json').read_text(encoding='utf-8'))
    r = [x for x in d['rows'] if x['name'] == name][0]
    return {k: F(r[k]) for k in ('a', 'b', 'E', 'ZH', 'ZR', 'H', 'S')}, (F(r['c_window'][0]), F(r['c_window'][1]))


def row_constants(name):
    delta, unit, beta, H, S = ROW_CHOICES[name]
    H, S = F(H), F(S)
    R = V - 4 * H
    dcl, dch, dsl, dsh = angle_enc(delta, unit)
    bcl, bch, bsl, bsh = angle_enc(beta, 'deg')
    wd_lo, wd_hi = dcl + dsl, dch + dsh
    wb_lo, wb_hi = bcl + bsl, bch + bsh
    P, cw_stored = stored_params(name)
    assert P['H'] == H and P['S'] == S, name
    a, b, E, ZH, ZR = P['a'], P['b'], P['E'], P['ZH'], P['ZR']
    chk = {}
    chk['H<=1'] = H <= 1
    chk['5H>V'] = 5 * H > V
    chk['1/2<R<H'] = F(1, 2) < R < H
    chk['a>=b'] = a >= b
    chk['a<=1/w(delta)'] = a * wd_hi <= 1
    chk['b<=1/w(beta)'] = b * wb_hi <= 1
    chk['2+a+2b>V'] = 2 + a + 2 * b > V
    chk['0<S<=1'] = 0 < S <= 1
    chk['S<=ell_H(w(delta))'] = S <= ell(H, wd_hi)      # ell_h decreasing on [1, sqrt2] for h > 1/2
    chk['S<=ell_R(w(beta))'] = S <= ell(R, wb_hi)
    chk['ZH<=ell_H(w(beta))/2'] = ZH <= ell(H, wb_hi) / 2
    chk['ZR<=ell_R(w(beta))/2'] = ZR <= ell(R, wb_hi) / 2
    # e_h convex with e_h(1) = 0: sup over [1, w_hi] is max(0, e_h(w_hi))
    chk['E>=max(0,e_H(w_delta),e_R(w_beta))'] = E >= max(F(0), ewall(H, wd_hi), ewall(R, wb_hi))
    chk['wb_hi<sqrt2'] = wb_hi * wb_hi < 2
    chk['wd_lo>1'] = wd_lo > 1
    Pm = [1 + F(2 * k - 1, 2) * b for k in (1, 2, 3)]
    Pp = [V - 1 - F(7 - 2 * k, 2) * b for k in (1, 2, 3)]
    Z = [ZH, ZH, ZR]
    c_lo = max([V - 1 + E - 3 * S] + [Pp[k] - Z[k] - (k + 1) * S for k in range(3)])
    c_hi = min([S] + [Pm[k] + Z[k] - (k + 1) * S for k in range(3)])
    chk['c_-<c_+'] = c_lo < c_hi
    chk['c window equals stored'] = (c_lo, c_hi) == cw_stored
    # line functions L(c) = alpha + sgn*c
    lines = []
    for nm in NAMES:
        j = int(nm[1])
        lines.append((j * S, 1) if nm[0] == 'q' else (V - j * S, -1))
    LINT = []
    for al, sg in lines:
        v1, v2 = al + sg * c_lo, al + sg * c_hi
        LINT.append((min(v1, v2), max(v1, v2)))
    # merged order must hold for every c in the window (differences are linear in c)
    chk['merged order'] = all(lines[i][0] + lines[i][1] * c < lines[i + 1][0] + lines[i + 1][1] * c
                              for c in (c_lo, c_hi) for i in range(7))
    K = dict(name=name, H=H, R=R, S=S, a=a, b=b, E=E, ZH=ZH, ZR=ZR,
             wd_lo=wd_lo, wd_hi=wd_hi, wb_lo=wb_lo, wb_hi=wb_hi,
             c_lo=c_lo, c_hi=c_hi, Pm=Pm, Pp=Pp, lines=lines, LINT=LINT,
             lRin=ell(R, wd_lo) / 2, lRout=ell(R, wb_hi) / 2, checks=chk)
    K['ok'] = all(chk.values())
    return K


def line_at(K, L, c):
    al, sg = K['lines'][L]
    return al + sg * c


if __name__ == '__main__':
    print('pi in [%s, %s] (width %.1e)' % (float(PI_LO), float(PI_HI), float(PI_HI - PI_LO)))
    for nm in ROWS:
        K = row_constants(nm)
        bad = [k for k, v in K['checks'].items() if not v]
        print(nm, 'OK' if K['ok'] else 'FAIL %s' % bad, 'c window width %.3e' % float(K['c_hi'] - K['c_lo']),
              'lRin %.6f lRout %.6f' % (float(K['lRin']), float(K['lRout'])))
