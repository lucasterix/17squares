"""xa_o1_check.py -- Team B cross-audit worker xaudit-a-rp4o1.

Independent exact checker for Team A's candidate TEAM-A-R01-RP4O1 (Theorem O1,
producer commit dc6dba0d6b6c5929398ae0808f5cb23f92909d7e) on the twelve C rows
of CHORD_CORE_THEOREM.tex, plus (bonus) the thirteen F rows of thm:four and the
E1 negative control.  Python 3.12 standard library only; every decision is a
fractions.Fraction comparison.  No Team A code is imported (Team A's
trig_kernel.py / my_kernel.py were READ for the audit; this kernel is built on
different formulas, see below).

KERNEL (proved enclosure directions)
 K1  pi/4 = arctan(1/2) + arctan(1/3)  (tan addition: (1/2+1/3)/(1-1/6) = 1 and
     both angles lie in (0, pi/4)).  arctan(1/n) = sum_k (-1)^k n^-(2k+1)/(2k+1)
     is alternating with strictly decreasing terms -> 0, so consecutive partial
     sums bracket it.  Bounds rounded outward (floor/ceil) to 10^-100.
 K2  For rational 0 <= x <= 3/2, Taylor polynomials of sin (degree 2N+1) and
     cos (degree 2N) with Lagrange remainder |x|^(n+1)/(n+1)! (all derivatives
     of sin/cos are bounded by 1), rounded outward to 10^-100.
 K3  For an unsigned tilt t in [0, pi/4], w(t)^2 = 1 + sin(2t).  We enclose
     s = sin(2t) (2t in [0, pi/2], sin increasing) and never take a square root:
     every hypothesis involving w is decided by squaring (both sides >= 0).
     As functions of s:  1/w = (1+s)^(-1/2) decreasing;
        ell_X(w) = sqrt(1+s) - X s          is CONCAVE in s (min at interval ends);
        e_X(w)   = 1 - sqrt(1+s) + X s / 2  is CONVEX in s  (max at interval ends).
     Hence a lower bound for ell over s in [s_lo, s_hi] is certified by checking
     both ends, and an upper bound for e likewise.  For the WHOLE type-A range
     t in [0, delta] (s in [0, s_delta]) the same concavity/convexity gives
     min ell_H = min(1, ell_H(w(delta))) and max e_H = max(0, e_H(w(delta))),
     so no monotonicity-in-w argument is needed.

WHAT IS CHECKED PER C ROW (constants transcribed from the tex; cross-checked
against the tex file when its path is given)
  (i)  the hypotheses of thm:main exactly as displayed (eq:bounds1)-(eq:zonecond);
  (ii) every numeric fact the O1 proof uses, from first principles: 0<R<1,
       5H>V, 4H+R=V, S<=1, 2Z<=1, the chain inequality;
  (iii) the O1 phase window computed DIRECTLY from the list of constraints used
       in the proof (not from L1,L2,U1,U2):  coverage c<S, c+3S>V-1+E; pins
       P_k^+ - Z < c+kS < P_k^- + Z (k=1,2,3); reflected pin of the position-2
       square P_1^+ - Z < V-c-3S < P_1^- + Z; Step 5  2c+3S<V; and compares it
       with O1-extra's  max(L1,L2) < (V-3S)/2;
  (iv) an exact rational witness phase c and the chain q0 < V-q3 < 1-E.
Replay:  python xa_o1_check.py [path/to/CHORD_CORE_THEOREM.tex]
Output:  xa_o1_check.json (LF line endings) and a terminal summary.
"""
from fractions import Fraction as Fr
from math import factorial
import json, re, sys, os

V = Fr(11689, 2500)
DEN = 10 ** 100

def fl(x):
    x = Fr(x); return Fr((x.numerator * DEN) // x.denominator, DEN)   # fl(x) <= x
def ce(x):
    return -fl(-Fr(x))                                                  # ce(x) >= x

# ---------------------------------------------------------------- K1: pi --
def atan_inv(n, N):
    x = Fr(1, n); s = Fr(0); sums = []
    for k in range(N + 2):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1); sums.append(s)
    a, b = sums[N], sums[N + 1]
    return fl(min(a, b)), ce(max(a, b))

_a2 = atan_inv(2, 200); _a3 = atan_inv(3, 140)
PI_LO = 4 * (_a2[0] + _a3[0]); PI_HI = 4 * (_a2[1] + _a3[1])
assert Fr('3.14159265358979323846264338327950288') < PI_LO < PI_HI < Fr('3.14159265358979323846264338327950289')
assert PI_HI - PI_LO < Fr(1, 10 ** 95)

# ----------------------------------------------------------- K2: sin/cos --
NT = 70
def sin_bounds(x):
    x = Fr(x); assert 0 <= x <= Fr(3, 2)
    T = sum((-1) ** k * x ** (2 * k + 1) / factorial(2 * k + 1) for k in range(NT + 1))
    r = x ** (2 * NT + 2) / factorial(2 * NT + 2)
    return fl(T - r), ce(T + r)
def cos_bounds(x):
    x = Fr(x); assert 0 <= x <= Fr(3, 2)
    T = sum((-1) ** k * x ** (2 * k) / factorial(2 * k) for k in range(NT + 1))
    r = x ** (2 * NT + 1) / factorial(2 * NT + 1)
    return fl(T - r), ce(T + r)

def two_t(value, unit):
    """Enclosure [x_lo, x_hi] of 2t (radians) for the tilt t given in rad or deg."""
    v = Fr(value)
    if unit == 'rad':
        return 2 * v, 2 * v
    assert unit == 'deg'
    return fl(v * PI_LO / 90), ce(v * PI_HI / 90)

def sin2t(value, unit):
    """Enclosure of s = sin(2t); needs 2t <= pi/2 (sin increasing on [0, pi/2])."""
    lo, hi = two_t(value, unit); assert hi <= PI_LO / 2
    return sin_bounds(lo)[0], sin_bounds(hi)[1]
def cos2t(value, unit):
    lo, hi = two_t(value, unit); assert hi <= PI_LO / 2
    return cos_bounds(hi)[0], cos_bounds(lo)[1]
def tan_t_upper(value, unit):
    """tan t = sin 2t / (1 + cos 2t) <= s_hi / (1 + c_lo)."""
    return sin2t(value, unit)[1] / (1 + cos2t(value, unit)[0])

# -------------------------------------------- K3: squared-form predicates --
def recip_w_ge(a, s_enc):
    """a <= 1/w for every s in s_enc  <=>  a^2 (1+s_hi) <= 1   (a>0)."""
    return a > 0 and a * a * (1 + s_enc[1]) <= 1
def ell_ge(K, X, s_enc):
    """K <= sqrt(1+s) - X s for all s in s_enc (concave in s: both ends)."""
    for s in s_enc:
        lhs = K + X * s
        if lhs >= 0 and lhs * lhs > 1 + s: return False
    return True
def e_le(E, X, s_enc):
    """1 - sqrt(1+s) + X s/2 <= E for all s in s_enc (convex in s: both ends)."""
    for s in s_enc:
        rhs = 1 + X * s / 2 - E            # need sqrt(1+s) >= rhs
        if rhs > 0 and rhs * rhs > 1 + s: return False
    return True

# ------------------------------------------------ rows (transcribed from tex) --
# name, delta, unit, beta_deg, H, a, b, S, E, Z   (CHORD_CORE_THEOREM.tex lines 227-259)
C_ROWS = [
 ('C1', '1/64', 'rad', '8.28', '1', '0.984734356', '0.88215557', '0.984257382', '0.000120161', '0.470513943'),
 ('C2', '0.5', 'deg', '8.28', '1', '0.99138638', '0.88215557', '0.991236052', '0.000037745', '0.470513943'),
 ('C3', '2', 'deg', '8.27', '1', '0.966846519', '0.882270445', '0.964533849', '0.000587914', '0.470553175'),
 ('C4', '3', 'deg', '8.24', '1', '0.951506028', '0.882615408', '0.946437027', '0.001298741', '0.470670835'),
 ('C5', '4', 'deg', '8.21', '1', '0.936925672', '0.882960883', '0.928147423', '0.002266027', '0.470788445'),
 ('C6', '4.4', 'deg', '8.20', '1', '0.931296592', '0.883076156', '0.920785944', '0.002721138', '0.470827638'),
 ('C7', '4.5', 'deg', '8.14', '.996', '0.929906935', '0.883768988', '0.919567702', '0.002527935', '0.468820019'),
 ('C8', '4.6', 'deg', '7.99', '.9857', '0.928524243', '0.88551009', '0.919382916', '0.001819641', '0.463775726'),
 ('C9', '4.7', 'deg', '7.85', '.9758', '0.927148478', '0.887146816', '0.919202421', '0.001110842', '0.459098677'),
 ('C10', '4.8', 'deg', '7.73', '.9663', '0.925779599', '0.888558776', '0.919022062', '0.000403618', '0.454696607'),
 ('C11', '4.9', 'deg', '7.60', '.9567', '0.924417568', '0.890097894', '0.918922791', '0', '0.450462877'),
 ('C12', '5', 'deg', '7.46', '.947', '0.923062346', '0.891766523', '0.918905616', '0', '0.446419639'),
]
# name, delta, unit, beta_deg, H, S, a, b, SA, E, ZH, ZR   (tex lines 428-460)
F_ROWS = [
 ('F1', '1/64', 'rad', '8.28', '1', '0.934615436', '0.984734356', '0.88215557', '0.984257382', '0.000120161', '0.424283819', '0.470513943'),
 ('F2', '0.5', 'deg', '8.28', '1', '0.934574228', '0.99138638', '0.88215557', '0.991236052', '0.000037745', '0.424283819', '0.470513943'),
 ('F3', '2', 'deg', '8.27', '1', '0.934755636', '0.966846519', '0.882270445', '0.964533849', '0.000587914', '0.424377323', '0.470553175'),
 ('F4', '3', 'deg', '8.24', '1', '0.934829731', '0.951506028', '0.882615408', '0.946437027', '0.001298741', '0.424657836', '0.470670835'),
 ('F5', '3.5', 'deg', '8.23', '1', '0.932909112', '0.944123613', '0.882730509', '0.937313994', '0.001751334', '0.42475134', '0.470710044'),
 ('F6', '4', 'deg', '8.2', '0.9992', '0.928155047', '0.936925672', '0.883076156', '0.928258761', '0.002210358', '0.42514479', '0.470375891'),
 ('F7', '4.1', 'deg', '8.16', '0.9967', '0.926672312', '0.935507753', '0.883537816', '0.926779969', '0.002140902', '0.425869523', '0.469129739'),
 ('F8', '4.2', 'deg', '8.12', '0.9943', '0.925198659', '0.934096961', '0.884000389', '0.925302319', '0.002072504', '0.42657692', '0.467952832'),
 ('F9', '4.3', 'deg', '8.08', '0.9918', '0.923727296', '0.932693254', '0.884463879', '0.923854706', '0.001990717', '0.427295011', '0.466733044'),
 ('F10', '4.4', 'deg', '8.04', '0.9894', '0.92226479', '0.931296592', '0.884928287', '0.922407593', '0.001910313', '0.427995894', '0.46558198'),
 ('F11', '4.5', 'deg', '8.01', '0.9869', '0.920937795', '0.929906935', '0.885277196', '0.920991255', '0.001816158', '0.428616029', '0.464340719'),
 ('F12', '4.6', 'deg', '7.97', '0.9845', '0.919486435', '0.928524243', '0.885743215', '0.919574773', '0.001723712', '0.429310791', '0.463213935'),
 ('F13', '4.7', 'deg', '7.76', '0.9759', '0.91918292', '0.927148478', '0.888205', '0.919186088', '0.001119008', '0.432370017', '0.45964926'),
]

def pins(b):
    return {k: (1 + Fr(2 * k - 1, 2) * b, V - 1 - Fr(7 - 2 * k, 2) * b) for k in (1, 2, 3)}

def check_C(row):
    name, d, du, beta, H, a, b, S, E, Z = row
    H, a, b, S, E, Z = map(Fr, (H, a, b, S, E, Z))
    sd, sb = sin2t(d, du), sin2t(beta, 'deg')
    R = V - 4 * H
    dl, dh = two_t(d, du); bl, bh = two_t(beta, 'deg')
    hyp = {   # thm:main as displayed
        '0<=delta<beta<=pi/4': 0 <= dl and dh < bl and bh <= PI_LO / 2,
        'H<=1': H <= 1, '5H>V': 5 * H > V, 'a>=b': a >= b,
        'a<=1/w(delta)': recip_w_ge(a, sd), 'b<=1/w(beta)': recip_w_ge(b, sb),
        'S<=ell_H(w(delta))': ell_ge(S, H, sd),
        'E>=max(0,e_H(w(delta)))': E >= 0 and e_le(E, H, sd),
        'Z<=ell_R(w(beta))/2': ell_ge(2 * Z, R, sb),
        '2+a+2b>V': 2 + a + 2 * b > V, '1/2<S<=1': Fr(1, 2) < S <= 1, 'S>=b': S >= b,
        '4S>V-1+E': 4 * S > V - 1 + E, '2+5b/2+Z>V+E': 2 + Fr(5, 2) * b + Z > V + E,
    }
    facts = {  # numeric facts used by the O1 proof itself
        '0<R<1 (lem:chord strict-R form)': 0 < R < 1, 'R>0': R > 0,
        '4H+R==V': 4 * H + R == V, 'H>0': H > 0, 'S>0': S > 0,
        '2Z<=1 (t=0 end of concave ell_R)': 2 * Z <= 1,
        'reflected pin identity V-[P1-,P1+]==[P3-,P3+]': (V - pins(b)[1][1], V - pins(b)[1][0]) == pins(b)[3],
    }
    P = pins(b)
    lowers = {'cover: c > V-1+E-3S': V - 1 + E - 3 * S}
    uppers = {'cover: c < S': S, 'Step5: 2c+3S<V': (V - 3 * S) / 2}
    for k in (1, 2, 3):
        lowers[f'pin{k}: c > P{k}+ - Z - {k}S'] = P[k][1] - Z - k * S
        uppers[f'pin{k}: c < P{k}- + Z - {k}S'] = P[k][0] + Z - k * S
    lowers['refl: V-c-3S < P1- + Z'] = V - 3 * S - P[1][0] - Z
    uppers['refl: V-c-3S > P1+ - Z'] = V - 3 * S - P[1][1] + Z
    lo = max(lowers.values()); hi = min(uppers.values())
    L1 = V - 1 + E - 3 * S; L2 = V - 1 - Fr(5, 2) * b - Z - S
    U1 = S; U2 = 1 + Fr(5, 2) * b + Z - 3 * S
    o1_extra = max(L1, L2) < (V - 3 * S) / 2
    same_window = (lo == max(L1, L2) and hi == min(U1, U2, (V - 3 * S) / 2))
    c = (lo + hi) / 2
    q0, q3 = c, c + 3 * S
    chain = q0 < V - q3 < 1 - E
    ok = all(hyp.values()) and all(facts.values()) and lo < hi and o1_extra and chain and same_window
    return {'row': name, 'delta': d, 'unit': du, 'beta_deg': beta, 'H': str(H),
            'thm_main_hypotheses': hyp, 'o1_numeric_facts': facts,
            'window_direct': [str(lo), str(hi)], 'width': str(hi - lo), 'width_dec': f'{float(hi - lo):.9e}',
            'binding_lower': max(lowers, key=lowers.get), 'binding_upper': min(uppers, key=uppers.get),
            'O1_extra max(L1,L2)<(V-3S)/2': o1_extra, 'O1_extra_slack': str((V - 3 * S) / 2 - max(L1, L2)),
            'direct_window_equals_O1_formula_window': same_window,
            'witness_c': str(c), 'q0<V-q3<1-E': chain, 'certified': ok}

def check_F(row):
    """Bonus: thm:four row constants with this kernel, and 2c_+ + 3S < V."""
    name, d, du, beta, H, S, a, b, SA, E, ZH, ZR = row
    H, S, a, b, SA, E, ZH, ZR = map(Fr, (H, S, a, b, SA, E, ZH, ZR))
    sd, sb = sin2t(d, du), sin2t(beta, 'deg'); R = V - 4 * H
    dl, dh = two_t(d, du); bl, bh = two_t(beta, 'deg')
    P = pins(b); Zk = {1: ZH, 2: ZH, 3: ZR}
    cm = max([V - 1 + E - 3 * S] + [P[k][1] - Zk[k] - k * S for k in (1, 2, 3)])
    cM = min([S] + [P[k][0] + Zk[k] - k * S for k in (1, 2, 3)])
    hyp = {'0<=delta<beta<=pi/4': 0 <= dl and dh < bl and bh <= PI_LO / 2,
           'H<=1': H <= 1, '5H>V': 5 * H > V, 'a>=b': a >= b, 'a<=1/w(delta)': recip_w_ge(a, sd),
           'b<=1/w(beta)': recip_w_ge(b, sb), '2+a+2b>V': 2 + a + 2 * b > V, '0<S<=1': 0 < S <= 1,
           'S<=SA': S <= SA, 'SA<=ell_H(w(delta))': ell_ge(SA, H, sd), 'S<=ell_R(w(beta))': ell_ge(S, R, sb),
           'ZH<=ell_H(w(beta))/2': ell_ge(2 * ZH, H, sb), 'ZR<=ell_R(w(beta))/2': ell_ge(2 * ZR, R, sb),
           'E>=0,e_H(w(delta)),e_R(w(beta))': E >= 0 and e_le(E, H, sd) and e_le(E, R, sb),
           'W nonempty': cm < cM}
    return {'row': name, 'thm_four_hypotheses': hyp, 'all_hold': all(hyp.values()),
            'c_minus': str(cm), 'c_plus': str(cM), 'width_dec': f'{float(cM - cm):.9e}',
            '2c_plus+3S<V': 2 * cM + 3 * S < V}

def e1_control(path):
    """E1 (60-digit data): count squares whose folded tilt has tan > tan(8.28 deg)_hi."""
    d = json.load(open(path, encoding='utf-8'))
    tmax = tan_t_upper('8.28', 'deg')
    ratios = []
    for sq in d['squares']:
        c, s = abs(Fr(sq['cos'])), abs(Fr(sq['sin']))
        ratios.append(min(c, s) / max(c, s))
    big = [r for r in ratios if r > tmax + Fr(1, 10 ** 40)]   # margin >> data error 1e-59
    return {'n_squares': len(ratios), 'tan_8.28deg_upper': f'{float(tmax):.12f}',
            'n_tilts_above_8.28deg': len(big), 'min_tan_of_those': f'{float(min(big)):.6f}',
            'outside_every_O1_domain': len(big) >= 1 and len(big) > 4}

def tex_crosscheck(path):
    """Parse the C/F tables of the tex and compare with the transcription above."""
    txt = open(path, encoding='utf-8').read()
    bad = []
    for row in C_ROWS:
        m = re.search(r'^' + row[0] + r' & ([0-9.]+) & ([0-9.]+) & ([0-9.]+) & ([0-9.]+) & ([0-9.]+)\\\\', txt, re.M)
        if not m or tuple(Fr(x) for x in m.groups()) != tuple(Fr(x) for x in row[5:10]): bad.append(row[0] + ' consts')
        m = re.search(r'^ ' + row[0] + r'&([^&]+)&([0-9.]+)&([.0-9]+)&', txt, re.M)
        if not m or Fr(m.group(2)) != Fr(row[3]) or Fr(m.group(3)) != Fr(row[4]): bad.append(row[0] + ' angles/H')
    for row in F_ROWS:
        m = re.search(r'^' + row[0] + r' & ([^&]+) & ([0-9.]+) & ([0-9.]+) & ([0-9.]+) & ', txt, re.M)
        if not m or Fr(m.group(2)) != Fr(row[3]) or Fr(m.group(3)) != Fr(row[4]) or Fr(m.group(4)) != Fr(row[5]): bad.append(row[0] + ' main')
        m = re.search(r'^' + row[0] + r' & ([0-9.]+) & ([0-9.]+) & ([0-9.]+) & ([0-9.]+) & ([0-9.]+) & ([0-9.]+)\\\\', txt, re.M)
        if not m or tuple(Fr(x) for x in m.groups()) != tuple(Fr(x) for x in row[6:12]): bad.append(row[0] + ' consts')
    return bad

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    out = {'checker': 'xa_o1_check.py (Team B xaudit-a-rp4o1)', 'kernel': 'Euler arctan pi; Taylor+Lagrange sin/cos of 2t; squared forms in s=sin 2t',
           'pi_enclosure_width_lt_1e-95': True}
    if len(sys.argv) > 1:
        bad = tex_crosscheck(sys.argv[1]); out['tex_crosscheck_mismatches'] = bad
        print('tex transcription cross-check mismatches:', bad)
    out['C_rows'] = [check_C(r) for r in C_ROWS]
    out['F_rows'] = [check_F(r) for r in F_ROWS]
    e1p = os.path.join(here, '..', '..', '..', '..', '..', 'archive', 'legacy_workspace', 'candidate_data.json')
    if os.path.exists(e1p):
        out['E1_control'] = e1_control(e1p)
    for r in out['C_rows']:
        print(r['row'], 'CERTIFIED' if r['certified'] else 'FAIL', 'width', r['width_dec'],
              '| binding', r['binding_lower'], '/', r['binding_upper'], '| O1-extra slack', f"{float(Fr(r['O1_extra_slack'])):.4f}")
        if not r['certified']:
            print('   failing:', [k for k, v in {**r['thm_main_hypotheses'], **r['o1_numeric_facts']}.items() if not v])
    for r in out['F_rows']:
        print(r['row'], 'thm:four hyps', r['all_hold'], 'width', r['width_dec'], '2c_+ + 3S < V:', r['2c_plus+3S<V'])
    if 'E1_control' in out: print('E1 control:', out['E1_control'])
    out['all_C_rows_certified'] = all(r['certified'] for r in out['C_rows'])
    out['all_F_rows_hold_and_O1_applies'] = all(r['all_hold'] and r['2c_plus+3S<V'] for r in out['F_rows'])
    with open(os.path.join(here, 'xa_o1_check.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1); f.write('\n')
    print('ALL C ROWS CERTIFIED (O1, m=4):', out['all_C_rows_certified'])
    print('ALL F ROWS: thm:four hypotheses hold and 2c_+ + 3S < V:', out['all_F_rows_hold_and_O1_applies'])
