#!/opt/homebrew/bin/python3
"""rp4-audit-analytic: independent exact check of the theorem hypotheses for all
25 producer rows (C1-C12 of thm:main, F1-F13 of thm:four) plus controls.

Own kernel (fractions.Fraction only): pi by Machin with alternating partial
sums; sin/cos by alternating Taylor partial sums (|x| <= 1, terms decrease);
outward rounding to 10^-60.  Constants are parsed from the producer's TeX
tables (text, not code).  No producer script is imported or run.

Replay:  /opt/homebrew/bin/python3 own_kernel_check.py  (expects 'ALL PASS').
Direction of every enclosure is stated in the check names below.
"""
from fractions import Fraction as F
import re, sys, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, '..', '..', '..', '..', '..', 'research', 'master',
                   'reflected-probes-20260922', 'CHORD_CORE_THEOREM.tex')
V = F(11689, 2500)
GRAN = F(1, 10**60)
def lo(x): return (x // GRAN) * GRAN            # floor to grid (lower bound)
def hi(x): return -((-x) // GRAN) * GRAN         # ceil to grid (upper bound)

def atan_bounds(x, N=40):
    """x in (0,1]: alternating series, terms decrease; S_N, S_{N+1} bracket."""
    s = F(0); terms = []
    for k in range(N + 2):
        terms.append(F((-1) ** k) * x ** (2 * k + 1) / (2 * k + 1))
    sN = sum(terms[:N + 1]); sN1 = sum(terms[:N + 2])
    return (min(sN, sN1), max(sN, sN1))

def pi_bounds():
    a5 = atan_bounds(F(1, 5)); a239 = atan_bounds(F(1, 239))
    return (lo(16 * a5[0] - 4 * a239[1]), hi(16 * a5[1] - 4 * a239[0]))
PI = pi_bounds()

def sin_bounds(x, N=30):
    assert 0 <= x <= 1
    terms = [F((-1) ** k) * x ** (2 * k + 1) / fact(2 * k + 1) for k in range(N + 2)]
    sN = sum(terms[:N + 1]); sN1 = sum(terms[:N + 2])
    return (lo(min(sN, sN1)), hi(max(sN, sN1)))
def cos_bounds(x, N=30):
    assert 0 <= x <= 1
    terms = [F((-1) ** k) * x ** (2 * k) / fact(2 * k) for k in range(N + 2)]
    sN = sum(terms[:N + 1]); sN1 = sum(terms[:N + 2])
    return (lo(min(sN, sN1)), hi(max(sN, sN1)))
_f = {0: 1}
def fact(n):
    if n not in _f: _f[n] = n * fact(n - 1)
    return _f[n]

def w_bounds_rad(xlo, xhi):
    """w(t)=cos t+sin t on t in [xlo,xhi] subset [0,pi/4]: sin increasing,
    cos decreasing there, so w in [cos_lo(xhi)+sin_lo(xlo), cos_hi(xlo)+sin_hi(xhi)]
    (a valid outer enclosure; w itself is increasing so this is slightly loose)."""
    return (lo(cos_bounds(xhi)[0] + sin_bounds(xlo)[0]),
            hi(cos_bounds(xlo)[1] + sin_bounds(xhi)[1]))

def angle_bounds(spec):
    """spec: ('rad', Fraction) or ('deg', Fraction) -> radian enclosure."""
    kind, val = spec
    if kind == 'rad': return (val, val)
    return (lo(val * PI[0] / 180), hi(val * PI[1] / 180))

def ell(w, H): return w - H * (w * w - 1)
def e(w, H): return 1 - w + H * (w * w - 1) / 2
def ell_lo(wb, H):   # ell concave in w -> min over enclosure at endpoints
    return min(ell(wb[0], H), ell(wb[1], H))
def e_hi(wb, H):     # e convex in w -> max over enclosure at endpoints
    return max(e(wb[0], H), e(wb[1], H))

def parse_tables(text):
    """Parse the four array tables of the tex into row dicts."""
    rows = {}
    body = text.split('\\section{Certified new domains}')[1]
    for line in body.splitlines():
        line = line.strip()
        m = re.match(r'^(C|F)(\d+)\s*&(.*?)(\\\\)?$', line)
        if not m: continue
        key = m.group(1) + m.group(2)
        cells = [c.strip().replace(' ', '') for c in m.group(3).split('&')]
        rows.setdefault(key, []).append(cells)
    return rows

def frac(cell):
    if 'rad' in cell:
        return ('rad', F(re.sub(r'\\text\{rad\}', '', cell).strip()))
    return F(cell)

def build_rows(rows):
    C, Fr = {}, {}
    for key, tabs in rows.items():
        if key[0] == 'C':
            t1, t2 = tabs
            d = frac(t1[0]); d = d if isinstance(d, tuple) else ('deg', d)
            C[key] = dict(delta=d, beta=('deg', F(t1[1])), H=F(t1[2]), width=F(t1[3]),
                          a=F(t2[0]), b=F(t2[1]), S=F(t2[2]), E=F(t2[3]), Z=F(t2[4]))
        else:
            t1, t2 = tabs
            d = frac(t1[0]); d = d if isinstance(d, tuple) else ('deg', d)
            Fr[key] = dict(delta=d, beta=('deg', F(t1[1])), H=F(t1[2]), S=F(t1[3]), width=F(t1[4]),
                           a=F(t2[0]), b=F(t2[1]), SA=F(t2[2]), E=F(t2[3]), ZH=F(t2[4]), ZR=F(t2[5]))
    return C, Fr

results = []
def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    return ok

def pins(b):
    Pm = {k: 1 + F(2 * k - 1, 2) * b for k in (1, 2, 3)}
    Pp = {k: V - 1 - F(7 - 2 * k, 2) * b for k in (1, 2, 3)}
    return Pm, Pp

def window4(b, S, E, Z):
    """eq:phase4 window from rational constants; Z = {1:Z1,2:Z2,3:Z3}."""
    Pm, Pp = pins(b)
    cm = max([V - 1 + E - 3 * S] + [Pp[k] - Z[k] - k * S for k in (1, 2, 3)])
    cp = min([S] + [Pm[k] + Z[k] - k * S for k in (1, 2, 3)])
    return cm, cp

def common_checks(key, r, wd, wb):
    H = r['H']; R = V - 4 * H
    check(f'{key} H<=1', H <= 1)
    check(f'{key} 5H>V', 5 * H > V)
    check(f'{key} a<=1/w(delta) [a vs 1/w_hi]', r['a'] <= 1 / wd[1], f"1/w_hi={float(1/wd[1]):.12f}")
    check(f'{key} b<=1/w(beta)  [b vs 1/w_hi]', r['b'] <= 1 / wb[1], f"1/w_hi={float(1/wb[1]):.12f}")
    check(f'{key} 2+a+2b>V', 2 + r['a'] + 2 * r['b'] > V, f"={float(2+r['a']+2*r['b']):.9f}")
    return H, R

def run_C(key, r):
    wd = w_bounds_rad(*angle_bounds(r['delta'])); wb = w_bounds_rad(*angle_bounds(r['beta']))
    H, R = common_checks(key, r, wd, wb)
    check(f'{key} S<=ell_H(w(delta)) [S vs concave-min over enclosure]', r['S'] <= ell_lo(wd, H))
    check(f'{key} E>=max(0,e_H(w(delta))) [E vs convex-max]', r['E'] >= max(F(0), e_hi(wd, H)))
    check(f'{key} Z<=ell_R(w(beta))/2', r['Z'] <= ell_lo(wb, R) / 2)
    S, E, Z, b = r['S'], r['E'], r['Z'], r['b']
    check(f'{key} 1/2<S<=1', F(1, 2) < S <= 1)
    check(f'{key} S>=b', S >= b)
    check(f'{key} 4S>V-1+E', 4 * S > V - 1 + E)
    check(f'{key} 2+5b/2+Z>V+E', 2 + F(5, 2) * b + Z > V + E)
    L1 = V - 1 + E - 3 * S; L2 = V - 1 - F(5, 2) * b - Z - S
    U1 = S; U2 = 1 + F(5, 2) * b + Z - 3 * S
    width = min(U1, U2) - max(L1, L2)
    check(f'{key} phase3 window nonempty', width > 0, f"width={width}")
    check(f'{key} displayed width exact', width == r['width'], f"mine={float(width):.12g} shown={float(r['width']):.12g}")
    cm, cp = window4(b, S, E, {1: Z, 2: Z, 3: Z})
    check(f'{key} phase3 == all-k window (S>=b monotonicity)', (cm, cp) == (max(L1, L2), min(U1, U2)))
    # implied sanity
    check(f'{key} R in (1/2,1) and R<H', F(1, 2) < R < 1 and R < H)

def run_F(key, r):
    wd = w_bounds_rad(*angle_bounds(r['delta'])); wb = w_bounds_rad(*angle_bounds(r['beta']))
    H, R = common_checks(key, r, wd, wb)
    S, E, ZH, ZR, b = r['S'], r['E'], r['ZH'], r['ZR'], r['b']
    check(f'{key} S_A^-<=ell_H(w(delta))', r['SA'] <= ell_lo(wd, H))
    check(f'{key} 0<S<=1', 0 < S <= 1)
    check(f'{key} S<=ell_H(w(delta))', S <= ell_lo(wd, H))
    check(f'{key} S<=ell_R(w(beta))  [visibility]', S <= ell_lo(wb, R), f"ell_R_lo={float(ell_lo(wb,R)):.10f} S={float(S):.10f}")
    check(f'{key} Z_H<=ell_H(w(beta))/2', ZH <= ell_lo(wb, H) / 2)
    check(f'{key} Z_R<=ell_R(w(beta))/2', ZR <= ell_lo(wb, R) / 2)
    check(f'{key} E>=max(0,e_H(w(delta)),e_R(w(beta)))', E >= max(F(0), e_hi(wd, H), e_hi(wb, R)),
          f"e_H(wd)_hi={float(e_hi(wd,H)):.3e} e_R(wb)_hi={float(e_hi(wb,R)):.3e}")
    # item 8: e_R(w(delta)) <= E as well (derived: e_R<=e_H since R<H)
    check(f'{key} e_R(w(delta))<=E (item 8)', e_hi(wd, R) <= E)
    cm, cp = window4(b, S, E, {1: ZH, 2: ZH, 3: ZR})
    width = cp - cm
    check(f'{key} phase4 window nonempty', width > 0, f"c_-={float(cm):.10f} c_+={float(cp):.10f}")
    check(f'{key} displayed |W| exact', width == r['width'], f"mine={float(width):.12g} shown={float(r['width']):.12g}")
    # implied quantities (item 9)
    check(f'{key} c_->0 and c_+ +3S<V (q_0>0, q_3<V implied)', cm > 0 and cp + 3 * S < V)
    check(f'{key} inf q_3 = c_-+3S >= V-1+E (strict for c>c_-), and V-2>sqrt2', cm + 3 * S >= V - 1 + E and (V - 2) ** 2 > 2)
    check(f'{key} 3H+2R<=V (no contradiction on q_3 alone)', 3 * H + 2 * R <= V)
    return dict(c_minus=str(cm), c_plus=str(cp), width=str(width), R=str(R))

def feasible_S_interval(delta, beta, H):
    """Controls: with exact-enclosure-derived a,b,E,Z_H,Z_R (best possible from the
    enclosures), compute the S-interval on which W is nonempty; empty -> criterion fails."""
    wd = w_bounds_rad(*angle_bounds(delta)); wb = w_bounds_rad(*angle_bounds(beta))
    R = V - 4 * H
    a = 1 / wd[1]; b = 1 / wb[1]
    E = max(F(0), e_hi(wd, H), e_hi(wb, R))
    ZH = ell_lo(wb, H) / 2; ZR = ell_lo(wb, R) / 2
    Z = {1: ZH, 2: ZH, 3: ZR}
    Smax = min(F(1), ell_lo(wd, H), ell_lo(wb, R))
    lows = [(F(-3), V - 1 + E)]                   # (coef of S, const): L = const + coef*S
    ups = [(F(1), F(0))]
    Pm, Pp = pins(b)
    for k in (1, 2, 3):
        lows.append((F(-k), Pp[k] - Z[k])); ups.append((F(-k), Pm[k] + Z[k]))
    Slo, Shi = F(0), Smax; ok = True
    for (cl, kl) in lows:
        for (cu, ku) in ups:
            # need kl + cl*S < ku + cu*S  <=>  (cl-cu) S < ku - kl
            d = cl - cu; rhs = ku - kl
            if d == 0:
                if not rhs > 0: ok = False
            elif d > 0: Shi = min(Shi, rhs / d)      # S < rhs/d (open)
            else: Slo = max(Slo, rhs / d)            # S > rhs/d (open)
    return ok and Slo < Shi, (float(Slo), float(Shi)), dict(chain=float(2 + a + 2 * b))

def main():
    text = open(TEX).read()
    C, Fr = build_rows(parse_tables(text))
    assert len(C) == 12 and len(Fr) == 13, (len(C), len(Fr))
    check('pi enclosure width tiny', PI[1] - PI[0] < F(1, 10**40), f"{float(PI[0])}")
    check('pi enclosure contains 3.14159265358979 < pi < 3.1415926535898',
          PI[0] > F('3.14159265358979') and PI[1] < F('3.1415926535898'))
    for k in sorted(C, key=lambda s: int(s[1:])): run_C(k, C[k])
    summary = {}
    for k in sorted(Fr, key=lambda s: int(s[1:])): summary[k] = run_F(k, Fr[k])
    # controls (must FAIL the criterion; failure certifies nothing about packings)
    for name, dl, bt, H in [('CTRL delta=1/64rad beta=8.29 H=1', ('rad', F(1, 64)), ('deg', F('8.29')), F(1)),
                            ('CTRL delta=4.4 beta=8.20 H=1', ('deg', F('4.4')), ('deg', F('8.20')), F(1))]:
        feas, iv, extra = feasible_S_interval(dl, bt, H)
        check(f'{name}: criterion infeasible (expected)', not feas, f"S-interval={iv} chain={extra['chain']:.6f}")
    # positive control of the same routine: F1 parameters must be feasible
    feas, iv, extra = feasible_S_interval(('rad', F(1, 64)), ('deg', F('8.28')), F(1))
    check('CTRL routine sanity: (1/64,8.28,1) feasible', feas, f"S-interval={iv}")
    # F1 with S = full A-core (0.984257382): visibility must fail
    check('CTRL F1 S=S_A^- violates S<=ell_R(w(beta))',
          not (Fr['F1']['SA'] <= ell_lo(w_bounds_rad(*angle_bounds(('deg', F('8.28')))), V - 4)))
    # E1 negative control: max unsigned tilt of E1 vs beta_max
    e1 = json.load(open(os.path.join(HERE, '..', '..', '..', '..', '..', 'archive', 'legacy_workspace', 'candidate_data.json')))
    import math
    tilts = []
    for sq in e1['squares']:
        th = F(sq['theta'])          # exact rational (60-digit string)
        # reduce modulo pi/2 into (-pi/4, pi/4] using pi enclosure: for the control a float is enough (labelled)
        t = float(th) % (math.pi / 2)
        if t > math.pi / 4: t -= math.pi / 2
        tilts.append(abs(t) * 180 / math.pi)
    nbig = sum(1 for t in tilts if t > 8.28)
    check('E1 control: E1 has a tilt > 8.28 deg, so lies in no excluded domain (float, labelled discovery)',
          max(tilts) > 8.28, f"max tilt {max(tilts):.3f} deg; {nbig} squares above 8.28 deg")
    npass = sum(1 for _, ok, _ in results if ok); nfail = len(results) - npass
    for name, ok, det in results:
        if not ok: print('FAIL', name, det)
    print(f'checks: {npass} pass, {nfail} fail')
    json.dump(dict(pass_count=npass, fail_count=nfail,
                   checks=[dict(name=n, ok=o, detail=d) for n, o, d in results],
                   F_windows=summary), open(os.path.join(HERE, 'own_kernel_check.json'), 'w'), indent=1)
    print('ALL PASS' if nfail == 0 else 'SOME FAIL')
    return 0 if nfail == 0 else 1

if __name__ == '__main__':
    sys.exit(main())
