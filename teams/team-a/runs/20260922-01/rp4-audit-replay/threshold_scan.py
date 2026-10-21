"""threshold_scan.py -- exact bisection in beta (degrees) for the largest beta at
which the sufficient criteria of thm:four and thm:main certify, using my_kernel.

Scenarios (from BRIEF.md):
  thm:four  (delta, H) = (1/64 rad, 1)         [row F1 family]
  thm:four  (delta, H) = (4 deg, 1249/1250)    [row F6 family]
  thm:main  (delta, H) = (1/64 rad, 1)         [row C1 family]

For a given beta the criterion is evaluated with the BEST admissible constants:
a = 1/w(delta), b = 1/w(beta), Z_H = ell_H(w(beta))/2, Z_R = ell_R(w(beta))/2,
E = max(0, e_H(w(delta)), e_R(w(beta))), S free in (0, min(1, ell_H(w(delta)), ell_R(w(beta)))]
(thm:four) or S = ell_H(w(delta)) (thm:main; the theorem allows any S <= that value,
and every condition involving S in thm:main is monotone increasing in S, so the
largest S is best).  Two evaluations per beta:
  CONSERVATIVE: constants replaced by my safe enclosure ends (lower bounds for
     a,b,S,Z; upper bound for E).  If it certifies, a valid certificate exists.
  OPTIMISTIC:   the opposite enclosure ends.  If it fails, the criterion cannot
     certify at this beta with ANY admissible constants (the exact constants are
     bounded by the optimistic ones and every condition is monotone in them).
Monotonicity in beta (all conditions become harder as beta increases: b, Z_H,
Z_R, ell_R(w(beta)) decrease; e_R(w(beta)) < 0 in range, so E is beta-independent)
makes the certified set an interval [delta, beta*) and bisection legitimate; a
coarse grid check is also performed.  Enclosure widths are ~1e-27, so the
conservative and optimistic thresholds agree far beyond the requested 1e-6 deg.

Reported guaranteed thresholds are ROUNDED DOWN to 1e-6 degree.
Output: threshold_scan.json.
"""
from fractions import Fraction as F
from pathlib import Path
import json, sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from my_kernel import w_enclosure, dec  # noqa: E402

V = F(11689, 2500)
def ell(t, w): return w - t * (w * w - 1)
def e(t, w):   return 1 - w + t * (w * w - 1) / 2
def enclose_e(t, wlo, whi):
    return min(e(t, wlo), e(t, whi)) - t * (whi - wlo) ** 2 / 8, max(e(t, wlo), e(t, whi))

def constants(delta, unit, beta_deg, H, mode):
    """mode 'cons' (safe) or 'opt' (optimistic)."""
    wa_lo, wa_hi = w_enclosure(delta, unit)
    wb_lo, wb_hi = w_enclosure(beta_deg, 'deg')
    R = V - 4 * H
    eH = enclose_e(H, wa_lo, wa_hi); eR = enclose_e(R, wb_lo, wb_hi)
    if mode == 'cons':
        return dict(a=1 / wa_hi, b=1 / wb_hi, FA=ell(H, wa_hi), LR=ell(R, wb_hi),
                    ZH=ell(H, wb_hi) / 2, ZR=ell(R, wb_hi) / 2, E=max(F(0), eH[1], eR[1]), R=R,
                    delta_lt_beta=wa_hi < wb_lo)
    return dict(a=1 / wa_lo, b=1 / wb_lo, FA=ell(H, wa_lo), LR=ell(R, wb_lo),
                ZH=ell(H, wb_lo) / 2, ZR=ell(R, wb_lo) / 2, E=max(F(0), eH[0], eR[0]), R=R,
                delta_lt_beta=wa_lo < wb_hi)

def four_certifies(K, H):
    """thm:four criterion: exists S with all window conditions.  Returns (bool, binding)."""
    a, b, E, ZH, ZR, FA, LR = K['a'], K['b'], K['E'], K['ZH'], K['ZR'], K['FA'], K['LR']
    fails = []
    if not (H <= 1 and 5 * H > V): fails.append('H range')
    if not (a >= b): fails.append('a>=b')
    if not (2 + a + 2 * b > V): fails.append('2+a+2b>V')
    lower = [('V-1+E-3S', V - 1 + E, F(-3))]; upper = [('S', F(0), F(1))]
    for k in (1, 2, 3):
        z = ZH if k < 3 else ZR
        lower.append((f'P{k}^+-Z{k}-{k}S', V - 1 - F(7 - 2 * k, 2) * b - z, F(-k)))
        upper.append((f'P{k}^-+Z{k}-{k}S', 1 + F(2 * k - 1, 2) * b + z, F(-k)))
    slo, blo = F(0), 'S>0'
    shi, bhi = min((F(1), 'S<=1'), (FA, 'S<=ell_H(w(delta))'), (LR, 'S<=ell_R(w(beta))'))
    for ln, l0, l1 in lower:
        for un, u0, u1 in upper:
            coef, rhs = l1 - u1, u0 - l0
            if coef > 0 and rhs / coef < shi: shi, bhi = rhs / coef, f'{ln} < {un}'
            elif coef < 0 and rhs / coef > slo: slo, blo = rhs / coef, f'{ln} < {un}'
            elif coef == 0 and not rhs > 0: fails.append(f'{ln} < {un}  (S-independent)')
    if not slo < shi: fails.append(f'S-interval empty: {blo} vs {bhi}')
    return (not fails), fails, (slo, shi)

def main_certifies(K, H):
    a, b, E, Z, S = K['a'], K['b'], K['E'], K['ZR'], K['FA']
    fails = []
    if not (H <= 1 and 5 * H > V): fails.append('H range')
    if not (a >= b): fails.append('a>=b')
    if not (2 + a + 2 * b > V): fails.append('2+a+2b>V')
    if not (F(1, 2) < S <= 1): fails.append('1/2<S<=1')
    if not (S >= b): fails.append('S>=b')
    if not (4 * S > V - 1 + E): fails.append('4S>V-1+E (eq:covercond)')
    if not (2 + F(5, 2) * b + Z > V + E): fails.append('2+5b/2+Z>V+E (eq:zonecond)')
    return (not fails), fails, None

def bisect(pred, lo, hi, steps):
    """pred(lo) True, pred(hi) False assumed; returns (lo, hi) with hi-lo = (hi-lo)/2^steps."""
    assert pred(lo) and not pred(hi)
    for _ in range(steps):
        mid = (lo + hi) / 2
        if pred(mid): lo = mid
        else: hi = mid
    return lo, hi

def floor_deg(x, places=6):
    n = 10 ** places
    return F((x.numerator * n) // x.denominator, n)
def ceil_deg(x, places=6):
    return -floor_deg(-x, places)

SCENARIOS = [
    ('thm:four', F(1, 64), 'rad', F(1), F(8), F(9)),
    ('thm:four', F(4), 'deg', F(1249, 1250), F(8), F(9)),
    ('thm:main', F(1, 64), 'rad', F(1), F(8), F(9)),
]

def main():
    out = {'scenarios': []}
    for thm, delta, unit, H, lo0, hi0 in SCENARIOS:
        cert = four_certifies if thm == 'thm:four' else main_certifies
        def pred_cons(beta): return cert(constants(delta, unit, beta, H, 'cons'), H)[0]
        def pred_opt(beta):  return cert(constants(delta, unit, beta, H, 'opt'), H)[0]
        # coarse monotonicity grid (0.01 deg)
        grid = [lo0 + F(i, 100) for i in range(0, 101)]
        vals = [pred_cons(g) for g in grid]
        monotone = all(not (vals[i] is False and vals[i + 1] is True) for i in range(len(vals) - 1))
        lo_c, hi_c = bisect(pred_cons, lo0, hi0, 30)   # 1/2^30 deg < 1e-9 deg
        lo_o, hi_o = bisect(pred_opt, lo0, hi0, 30)
        binding_at_fail = cert(constants(delta, unit, hi_c, H, 'cons'), H)[1]
        binding_just_below = cert(constants(delta, unit, lo_c, H, 'cons'), H)
        sc = {'theorem': thm, 'delta': str(delta), 'delta_unit': unit, 'H': str(H),
              'grid_monotone_0.01deg': monotone,
              'conservative_certified_beta': str(lo_c), 'conservative_certified_beta_dec': dec(lo_c, 12),
              'conservative_first_fail_beta': str(hi_c), 'conservative_first_fail_beta_dec': dec(hi_c, 12),
              'optimistic_certified_beta_dec': dec(lo_o, 12), 'optimistic_first_fail_beta_dec': dec(hi_o, 12),
              'guaranteed_threshold_rounded_down_1e-6deg': str(floor_deg(lo_c)),
              'guaranteed_threshold_rounded_down_1e-6deg_dec': dec(floor_deg(lo_c), 6),
              'criterion_cannot_certify_at_or_above_deg_rounded_up_1e-6': dec(ceil_deg(hi_o), 6),
              'binding_inequality_at_first_fail': binding_at_fail,
              'S_interval_at_certified_beta_dec': [dec(x, 15) for x in binding_just_below[2]] if binding_just_below[2] else None}
        # which producer row lives here and its margin to the threshold
        out['scenarios'].append(sc)
        print(f"{thm} delta={delta} {unit} H={H}: certified beta >= {dec(lo_c, 9)} deg (rounded down 1e-6: {dec(floor_deg(lo_c), 6)});"
              f" fails at {dec(hi_o, 9)}; monotone grid: {monotone}; binding at fail: {binding_at_fail}")
    (HERE / 'threshold_scan.json').write_text(json.dumps(out, indent=1) + '\n')
    print('written', HERE / 'threshold_scan.json')

if __name__ == '__main__':
    main()
