"""replay_rp.py -- independent exact replay of all 25 certificate rows and 5
negative controls of research/master/reflected-probes-20260922/ (commit
c91f22d4) with the third kernel my_kernel.py.

Inputs read (data only, nothing imported):
  ../../../../../research/master/reflected-probes-20260922/chord_core_certificate.json
  ../../../../../research/master/reflected-probes-20260922/four_tilted_certificate.json
Output: replay_rp.json next to this file, plus a short terminal summary.

For each row the script
  1. recomputes enclosures of the TRUE values of a=1/w(delta), b=1/w(beta),
     S_A=ell_H(w(delta)), E=max(0,e_H(w(delta))[,e_R(w(beta))]),
     Z=ell_R(w(beta))/2 (C rows), Z_H=ell_H(w(beta))/2, Z_R=ell_R(w(beta))/2 (F rows);
  2. classifies each producer constant: SAFE (a lower bound <= my lower
     enclosure; an upper bound >= my upper enclosure), UNDECIDED (strictly
     between my enclosure ends), UNSAFE (on the wrong side of my enclosure);
  3. checks every hypothesis of thm:main ((eq:bounds1)-(eq:zonecond)) or of
     thm:four ((eq:fourchain),(eq:visibility),(eq:fourzones),(eq:fourwalls),
     W nonempty) twice: with the producer's rational constants, and with my
     own tightest safe constants; records every margin;
  4. recomputes the phase window and compares it exactly with the producer's;
  5. for the controls names the binding (violated) inequality.

Enclosure directions used (proved in my_kernel.py and here):
  w increasing on [0,pi/4];  ell_t(w)=w-t(w^2-1) is decreasing for w>=1 when
  t>1/2 (ell_t'(w)=1-2tw<0);  e_t(w)=1-w+t(w^2-1)/2 is convex (e_t''=t>0), so on
  [w_lo,w_hi] its max is max(e_t(w_lo),e_t(w_hi)) and its min is at least
  min(e_t(w_lo),e_t(w_hi)) - t (w_hi-w_lo)^2/8 (a convex quadratic lies below
  its chord by at most t d^2/8).
"""
from fractions import Fraction as F
from pathlib import Path
import json, sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from my_kernel import w_enclosure, dec, PI_LO, PI_HI, rdown, rup  # noqa: E402

def tight(enc):
    """Outward rounding of an enclosure to denominator 10^40 (keeps validity, shortens JSON)."""
    return rdown(enc[0], 40), rup(enc[1], 40)

ROOT = HERE.parents[4]
SRC = ROOT / 'research' / 'master' / 'reflected-probes-20260922'
V = F(11689, 2500)

def ell(t, w):  return w - t * (w * w - 1)
def e(t, w):    return 1 - w + t * (w * w - 1) / 2

def enclose_ell(t, wlo, whi):
    assert t > F(1, 2) and wlo >= 1
    return ell(t, whi), ell(t, wlo)            # decreasing

def enclose_e(t, wlo, whi):
    lo = min(e(t, wlo), e(t, whi)) - t * (whi - wlo) ** 2 / 8
    hi = max(e(t, wlo), e(t, whi))
    return lo, hi

def classify(kind, producer, lo, hi):
    """kind 'lower': producer must be <= true value; 'upper': >= true value."""
    if kind == 'lower':
        if producer <= lo: return 'SAFE'
        if producer > hi:  return 'UNSAFE'
        return 'UNDECIDED'
    else:
        if producer >= hi: return 'SAFE'
        if producer < lo:  return 'UNSAFE'
        return 'UNDECIDED'

def s(x):  return str(F(x))
def sd(x): return dec(F(x), 30)

def cond(name, ok, margin):
    return {'name': name, 'ok': bool(ok), 'margin': s(margin), 'margin_dec': sd(margin)}

# ------------------------------------------------------------- C rows -----
def replay_C(row):
    delta, unit, beta, H = F(row['delta']), row['delta_unit'], F(row['beta_degrees']), F(row['H'])
    A, B, S, E, R, Z = (F(row[k]) for k in ('A', 'B', 'S', 'E', 'R', 'Z'))
    out = {'name': row['name'], 'theorem': 'thm:main', 'delta': s(delta), 'delta_unit': unit,
           'beta_deg': s(beta), 'H': s(H)}
    wa_lo, wa_hi = w_enclosure(delta, unit)
    wb_lo, wb_hi = w_enclosure(beta, 'deg')
    out['w_delta'] = [s(x) for x in tight((wa_lo, wa_hi))]; out['w_beta'] = [s(x) for x in tight((wb_lo, wb_hi))]
    out['delta_lt_beta'] = bool(wa_hi < wb_lo)
    Rmine = V - 4 * H
    a_enc = tight((1 / wa_hi, 1 / wa_lo))
    b_enc = tight((1 / wb_hi, 1 / wb_lo))
    S_enc = tight(enclose_ell(H, wa_lo, wa_hi))
    eH = enclose_e(H, wa_lo, wa_hi)
    E_enc = tight((max(F(0), eH[0]), max(F(0), eH[1])))
    Z_enc = tight(tuple(x / 2 for x in enclose_ell(Rmine, wb_lo, wb_hi)))
    consts = {}
    for key, prod, enc, kind in (('A', A, a_enc, 'lower'), ('B', B, b_enc, 'lower'),
                                 ('S', S, S_enc, 'lower'), ('E', E, E_enc, 'upper'),
                                 ('Z', Z, Z_enc, 'lower')):
        consts[key] = {'producer': s(prod), 'my_enclosure': [s(enc[0]), s(enc[1])],
                       'my_enclosure_dec': [sd(enc[0]), sd(enc[1])],
                       'status': classify(kind, prod, *enc),
                       'slack': s(enc[0] - prod if kind == 'lower' else prod - enc[1])}
    consts['R'] = {'producer': s(R), 'exact': s(Rmine), 'status': 'SAFE' if R == Rmine else 'UNSAFE'}
    out['constants'] = consts
    # conditions with a given constant set
    def conditions(a, b, S, E, Z, tag):
        R = V - 4 * H
        L1 = V - 1 + E - 3 * S; L2 = V - 1 - F(5, 2) * b - Z - S
        U1 = S;                 U2 = 1 + F(5, 2) * b + Z - 3 * S
        c = [cond('H<=1', H <= 1, 1 - H),
             cond('5H>V', 5 * H > V, 5 * H - V),
             cond('a>=b', a >= b, a - b),
             cond('1/2<R', R > F(1, 2), R - F(1, 2)),
             cond('R<1', R < 1, 1 - R),
             cond('2+a+2b>V (eq:chaincond)', 2 + a + 2 * b > V, 2 + a + 2 * b - V),
             cond('S>1/2', S > F(1, 2), S - F(1, 2)),
             cond('S<=1', S <= 1, 1 - S),
             cond('S>=b', S >= b, S - b),
             cond('4S>V-1+E (eq:covercond) = L1<U1', 4 * S > V - 1 + E, 4 * S - (V - 1 + E)),
             cond('2+5b/2+Z>V+E (eq:zonecond) = L1<U2', 2 + F(5, 2) * b + Z > V + E, 2 + F(5, 2) * b + Z - V - E),
             cond('L2<U1', L2 < U1, U1 - L2),
             cond('L2<U2', L2 < U2, U2 - L2),
             cond('pins ordered P_k^-<=P_k^+ (2+3b<=V)', 2 + 3 * b <= V, V - 2 - 3 * b),
             cond('end contribution >=1 (trivial (w+1/w)/2>=1)', True, 0)]
        window = (max(L1, L2), min(U1, U2))
        return {'tag': tag, 'conditions': c, 'all_ok': all(x['ok'] for x in c),
                'window': [s(window[0]), s(window[1])], 'window_width': s(window[1] - window[0]),
                'window_width_dec': sd(window[1] - window[0]),
                'L1': s(L1), 'L2': s(L2), 'U1': s(U1), 'U2': s(U2)}
    prod = conditions(A, B, S, E, Z, 'producer constants')
    mine = conditions(a_enc[0], b_enc[0], S_enc[0], E_enc[1], Z_enc[0], 'my tight safe constants')
    out['with_producer_constants'] = prod
    out['with_my_constants'] = mine
    out['producer_window_width'] = row.get('window_width')
    out['window_matches_producer'] = (F(prod['window_width']) == F(row['window_width'])
                                      and F(prod['window'][0]) == F(row['window_lower'])
                                      and F(prod['window'][1]) == F(row['window_upper']))
    const_ok = all(v['status'] == 'SAFE' for v in consts.values())
    out['constants_all_safe'] = const_ok
    out['verdict'] = 'PASS' if (const_ok and prod['all_ok'] and out['delta_lt_beta']) else 'FAIL'
    out['binding'] = [x['name'] for x in prod['conditions'] if not x['ok']]
    out['binding_with_my_constants'] = [x['name'] for x in mine['conditions'] if not x['ok']]
    return out

# ------------------------------------------------------------- F rows -----
def replay_F(row):
    delta, unit, beta, H = F(row['delta']), row['delta_unit'], F(row['beta_degrees']), F(row['H'])
    a, b, FA, E, ZH, ZR, R = (F(row[k]) for k in ('a', 'b', 'A_core_lower', 'E', 'ZH', 'ZR', 'R'))
    S = F(row['S']) if 'S' in row else None
    out = {'name': row['name'], 'theorem': 'thm:four', 'delta': s(delta), 'delta_unit': unit,
           'beta_deg': s(beta), 'H': s(H), 'S': s(S) if S is not None else None}
    wa_lo, wa_hi = w_enclosure(delta, unit)
    wb_lo, wb_hi = w_enclosure(beta, 'deg')
    out['w_delta'] = [s(x) for x in tight((wa_lo, wa_hi))]; out['w_beta'] = [s(x) for x in tight((wb_lo, wb_hi))]
    out['delta_lt_beta'] = bool(wa_hi < wb_lo)
    Rmine = V - 4 * H
    a_enc = tight((1 / wa_hi, 1 / wa_lo))
    b_enc = tight((1 / wb_hi, 1 / wb_lo))
    FA_enc = tight(enclose_ell(H, wa_lo, wa_hi))             # ell_H(w(delta))
    LR_enc = tight(enclose_ell(Rmine, wb_lo, wb_hi))         # ell_R(w(beta))
    LH_enc = tight(enclose_ell(H, wb_lo, wb_hi))             # ell_H(w(beta))
    ZH_enc = (LH_enc[0] / 2, LH_enc[1] / 2)
    ZR_enc = (LR_enc[0] / 2, LR_enc[1] / 2)
    eH = enclose_e(H, wa_lo, wa_hi); eR = enclose_e(Rmine, wb_lo, wb_hi)
    E_enc = tight((max(F(0), eH[0], eR[0]), max(F(0), eH[1], eR[1])))
    consts = {}
    for key, prod, enc, kind in (('a', a, a_enc, 'lower'), ('b', b, b_enc, 'lower'),
                                 ('A_core_lower', FA, FA_enc, 'lower'), ('E', E, E_enc, 'upper'),
                                 ('ZH', ZH, ZH_enc, 'lower'), ('ZR', ZR, ZR_enc, 'lower')):
        consts[key] = {'producer': s(prod), 'my_enclosure': [s(enc[0]), s(enc[1])],
                       'my_enclosure_dec': [sd(enc[0]), sd(enc[1])],
                       'status': classify(kind, prod, *enc),
                       'slack': s(enc[0] - prod if kind == 'lower' else prod - enc[1])}
    consts['R'] = {'producer': s(R), 'exact': s(Rmine), 'status': 'SAFE' if R == Rmine else 'UNSAFE'}
    out['constants'] = consts
    out['e_R_of_w_beta_enclosure'] = [s(x) for x in tight(eR)]
    out['e_R_negative'] = bool(eR[1] < 0)

    def window_pieces(b, E, ZH, ZR):
        lower = [('V-1+E-3S', V - 1 + E, F(-3))]
        upper = [('S', F(0), F(1))]
        for k in (1, 2, 3):
            z = ZH if k < 3 else ZR
            lower.append((f'P{k}^+-Z{k}-{k}S', V - 1 - F(7 - 2 * k, 2) * b - z, F(-k)))
            upper.append((f'P{k}^-+Z{k}-{k}S', 1 + F(2 * k - 1, 2) * b + z, F(-k)))
        return lower, upper

    def S_interval(b, E, ZH, ZR, FAv, LRv):
        """Exact set of S>0 with all lower endpoints < all upper endpoints and
        S <= min(1, FA, ell_R(w(beta))). Returns (slo, shi, binding_lo, binding_hi, zero_slack_list)."""
        lower, upper = window_pieces(b, E, ZH, ZR)
        slo, blo = F(0), 'S>0'
        cands = [(F(1), 'S<=1'), (FAv, 'S<=ell_H(w(delta))'), (LRv, 'S<=ell_R(w(beta))')]
        shi, bhi = min(cands)
        zero = []
        for ln, l0, l1 in lower:
            for un, u0, u1 in upper:
                coef = l1 - u1; rhs = u0 - l0        # l0+l1 S < u0+u1 S  <=> coef*S < rhs
                if coef > 0:
                    if rhs / coef < shi: shi, bhi = rhs / coef, f'{ln} < {un}'
                elif coef < 0:
                    if rhs / coef > slo: slo, blo = rhs / coef, f'{ln} < {un}'
                else:
                    zero.append((f'{ln} < {un}', rhs))
        return slo, shi, blo, bhi, zero

    def conditions(a, b, S, E, ZH, ZR, FAv, LRv, tag):
        R = V - 4 * H
        lower, upper = window_pieces(b, E, ZH, ZR)
        cm = max(l0 + l1 * S for _, l0, l1 in lower); cM = min(u0 + u1 * S for _, u0, u1 in upper)
        c = [cond('H<=1', H <= 1, 1 - H), cond('5H>V', 5 * H > V, 5 * H - V),
             cond('1/2<R', R > F(1, 2), R - F(1, 2)), cond('R<H', R < H, H - R),
             cond('a>=b', a >= b, a - b),
             cond('2+a+2b>V (eq:fourchain)', 2 + a + 2 * b > V, 2 + a + 2 * b - V),
             cond('S>0', S > 0, S), cond('S<=1', S <= 1, 1 - S),
             cond('S<=ell_H(w(delta)) (eq:visibility)', S <= FAv, FAv - S),
             cond('S<=ell_R(w(beta)) (eq:visibility)', S <= LRv, LRv - S),
             cond('W nonempty c_-<c_+ (eq:phase4)', cm < cM, cM - cm),
             cond('c_+<=S (so c<S)', cM <= S, S - cM),
             cond('c_-+3S>=V-1+E (so q3>V-1+E)', cm + 3 * S >= V - 1 + E, cm + 3 * S - (V - 1 + E)),
             cond('(V-2)^2>2', (V - 2) ** 2 > 2, (V - 2) ** 2 - 2),
             cond('pins ordered P_k^-<=P_k^+ (2+3b<=V)', 2 + 3 * b <= V, V - 2 - 3 * b)]
        pairs = []
        for ln, l0, l1 in lower:
            for un, u0, u1 in upper:
                lv, uv = l0 + l1 * S, u0 + u1 * S
                pairs.append({'pair': f'{ln} < {un}', 'ok': bool(lv < uv), 'margin': s(uv - lv), 'margin_dec': sd(uv - lv)})
        return {'tag': tag, 'conditions': c, 'all_ok': all(x['ok'] for x in c), 'pairs': pairs,
                'c_minus': s(cm), 'c_plus': s(cM), 'window_width': s(cM - cm), 'window_width_dec': sd(cM - cm)}

    # S-interval with producer constants and with mine
    slo_p, shi_p, blo_p, bhi_p, zero_p = S_interval(b, E, ZH, ZR, FA, 2 * ZR)
    slo_m, shi_m, blo_m, bhi_m, zero_m = S_interval(b_enc[0], E_enc[1], ZH_enc[0], ZR_enc[0], FA_enc[0], LR_enc[0])
    out['S_interval_producer_constants'] = {'lower': s(slo_p), 'upper': s(shi_p), 'binding_lower': blo_p,
                                            'binding_upper': bhi_p, 'nonempty': bool(slo_p < shi_p),
                                            'zero_slack_conditions': [(n, s(v), bool(v > 0)) for n, v in zero_p],
                                            'width_dec': sd(shi_p - slo_p)}
    out['S_interval_my_constants'] = {'lower': s(slo_m), 'upper': s(shi_m), 'binding_lower': blo_m,
                                      'binding_upper': bhi_m, 'nonempty': bool(slo_m < shi_m),
                                      'zero_slack_conditions': [(n, s(v), bool(v > 0)) for n, v in zero_m],
                                      'width_dec': sd(shi_m - slo_m)}
    if 'spacing_lower' in row:
        out['producer_spacing_interval_matches'] = (F(row['spacing_lower']) == slo_p and F(row['spacing_upper']) == shi_p)
    const_ok = all(v['status'] == 'SAFE' for v in consts.values())
    out['constants_all_safe'] = const_ok
    if S is not None:
        prod = conditions(a, b, S, E, ZH, ZR, FA, 2 * ZR, 'producer constants')
        mine = conditions(a_enc[0], b_enc[0], S, E_enc[1], ZH_enc[0], ZR_enc[0], FA_enc[0], LR_enc[0], 'my tight safe constants, producer S')
        out['with_producer_constants'] = prod; out['with_my_constants'] = mine
        out['window_matches_producer'] = (F(prod['c_minus']) == F(row['cmin']) and F(prod['c_plus']) == F(row['cmax'])
                                          and F(prod['window_width']) == F(row['phase_window_width']))
        out['verdict'] = 'PASS' if (const_ok and prod['all_ok'] and out['delta_lt_beta']) else 'FAIL'
        out['binding'] = [x['name'] for x in prod['conditions'] if not x['ok']]
        out['binding_with_my_constants'] = [x['name'] for x in mine['conditions'] if not x['ok']]
    else:
        # control without S: criterion fails iff no admissible S exists (with the chain conditions)
        chain_ok = (a >= b and 2 + a + 2 * b > V)
        feasible = chain_ok and slo_p < shi_p and all(v > 0 for _, v in zero_p)
        out['verdict'] = 'PASS(criterion certifies)' if feasible else 'FAIL(criterion does not certify)'
        out['binding'] = ([] if chain_ok else ['chain']) + ([] if slo_p < shi_p else [f'S-interval empty: {blo_p} vs {bhi_p}']) \
                         + [n for n, v in zero_p if not v > 0]
        feasible_m = (a_enc[0] >= b_enc[0] and 2 + a_enc[0] + 2 * b_enc[0] > V and slo_m < shi_m and all(v > 0 for _, v in zero_m))
        out['criterion_certifies_with_my_constants'] = bool(feasible_m)
        out['binding_with_my_constants'] = ([] if slo_m < shi_m else [f'S-interval empty: {blo_m} vs {bhi_m}']) + [n for n, v in zero_m if not v > 0]
    return out

def main():
    C = json.loads((SRC / 'chord_core_certificate.json').read_text())
    Fj = json.loads((SRC / 'four_tilted_certificate.json').read_text())
    result = {'producer_commit': 'c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6',
              'kernel': 'my_kernel.py (Archimedes doubling pi; halving + elementary bounds + double-angle sin/cos)',
              'pi_enclosure': [s(PI_LO), s(PI_HI)],
              'producer_pi_interval_inside_mine': bool(PI_LO <= F(C['pi_interval'][0]) and F(C['pi_interval'][1]) <= PI_HI),
              'V': s(V), 'rows': [], 'controls': []}
    for row in C['certificates']:
        result['rows'].append(replay_C(row))
    for row in C['negative_controls']:
        r = replay_C(row); r['control_of'] = 'thm:main'; result['controls'].append(r)
    for row in Fj['certificates']:
        result['rows'].append(replay_F(row))
    for row in Fj['negative_controls']:
        r = replay_F(row); r['control_of'] = 'thm:four'; result['controls'].append(r)
    # oversized spacing control: S = A_core_lower in F1
    f1 = Fj['certificates'][0]
    row = dict(f1); row['S'] = f1['A_core_lower']; row['name'] = 'F1-oversized-spacing'
    r = replay_F(row); r['control_of'] = 'thm:four (S = full A-core length)'
    for k in ('cmin', 'cmax', 'phase_window_width'):
        pass
    r.pop('window_matches_producer', None)
    result['controls'].append(r)
    (HERE / 'replay_rp.json').write_text(json.dumps(result, indent=1) + '\n')
    # summary
    print('pi enclosure contains producer interval:', result['producer_pi_interval_inside_mine'])
    print(f"{'row':6} {'thm':9} {'verdict':8} {'consts':7} {'window=prod':11} {'width(producer consts)':>26} {'width(my consts)':>26}")
    for r in result['rows']:
        wp = r['with_producer_constants']['window_width_dec'][:24]
        wm = r['with_my_constants']['window_width_dec'][:24]
        print(f"{r['name']:6} {r['theorem']:9} {r['verdict']:8} {'SAFE' if r['constants_all_safe'] else 'NO':7} {str(r['window_matches_producer']):11} {wp:>26} {wm:>26}")
    print('controls:')
    for r in result['controls']:
        print(f"  {r['name']:22} {r.get('control_of',''):40} verdict={r['verdict']}")
        print(f"     binding (producer constants): {r['binding']}")
        print(f"     binding (my constants):       {r['binding_with_my_constants']}")
    n_pass = sum(r['verdict'] == 'PASS' for r in result['rows'])
    print(f'ROWS PASS {n_pass}/{len(result["rows"])}; controls rejected: '
          f'{sum(r["verdict"].startswith("FAIL") for r in result["controls"])}/{len(result["controls"])}')
    print('written', HERE / 'replay_rp.json')

if __name__ == '__main__':
    main()
