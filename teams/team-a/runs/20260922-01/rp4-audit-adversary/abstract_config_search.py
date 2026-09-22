"""Task (a): exact formalization of the interval/capacity abstraction used by
thm:main / thm:four of CHORD_CORE_THEOREM.tex (producer commit c91f22d4), an
independent check of every displayed hypothesis for all 25 rows with the
auditor's own kernel (trig_kernel.py), an exact randomized search over
rational data for configurations that satisfy every LOCAL constraint of the
abstraction but violate a step, a structured "single-grid-saturated" attack
followed through the reflected grid, and a slack table for every step.

Replay:  /opt/homebrew/bin/python3 abstract_config_search.py
Output:  abstract_config_search.json (summary printed to terminal)
All decisions are fractions.Fraction comparisons. Random data are rational.
"""
from fractions import Fraction as Fr
import random, json, sys
from trig_kernel import V, width_enclosure, ell, e_fun, SQRT2_LO, SQRT2_HI, PI_LO, PI_HI

# ---------- displayed constants copied from CHORD_CORE_THEOREM.tex ----------
F_ROWS = [  # name, delta, unit, beta(deg), H, S, a, b, SA_minus, E, ZH, ZR
 ('F1','1/64','rad','8.28','1','0.934615436','0.984734356','0.88215557','0.984257382','0.000120161','0.424283819','0.470513943'),
 ('F2','0.5','deg','8.28','1','0.934574228','0.99138638','0.88215557','0.991236052','0.000037745','0.424283819','0.470513943'),
 ('F3','2','deg','8.27','1','0.934755636','0.966846519','0.882270445','0.964533849','0.000587914','0.424377323','0.470553175'),
 ('F4','3','deg','8.24','1','0.934829731','0.951506028','0.882615408','0.946437027','0.001298741','0.424657836','0.470670835'),
 ('F5','3.5','deg','8.23','1','0.932909112','0.944123613','0.882730509','0.937313994','0.001751334','0.42475134','0.470710044'),
 ('F6','4','deg','8.2','0.9992','0.928155047','0.936925672','0.883076156','0.928258761','0.002210358','0.42514479','0.470375891'),
 ('F7','4.1','deg','8.16','0.9967','0.926672312','0.935507753','0.883537816','0.926779969','0.002140902','0.425869523','0.469129739'),
 ('F8','4.2','deg','8.12','0.9943','0.925198659','0.934096961','0.884000389','0.925302319','0.002072504','0.42657692','0.467952832'),
 ('F9','4.3','deg','8.08','0.9918','0.923727296','0.932693254','0.884463879','0.923854706','0.001990717','0.427295011','0.466733044'),
 ('F10','4.4','deg','8.04','0.9894','0.92226479','0.931296592','0.884928287','0.922407593','0.001910313','0.427995894','0.46558198'),
 ('F11','4.5','deg','8.01','0.9869','0.920937795','0.929906935','0.885277196','0.920991255','0.001816158','0.428616029','0.464340719'),
 ('F12','4.6','deg','7.97','0.9845','0.919486435','0.928524243','0.885743215','0.919574773','0.001723712','0.429310791','0.463213935'),
 ('F13','4.7','deg','7.76','0.9759','0.91918292','0.927148478','0.888205','0.919186088','0.001119008','0.432370017','0.45964926'),
]
C_ROWS = [  # name, delta, unit, beta, H, a, b, S, E, Z
 ('C1','1/64','rad','8.28','1','0.984734356','0.88215557','0.984257382','0.000120161','0.470513943'),
 ('C2','0.5','deg','8.28','1','0.99138638','0.88215557','0.991236052','0.000037745','0.470513943'),
 ('C3','2','deg','8.27','1','0.966846519','0.882270445','0.964533849','0.000587914','0.470553175'),
 ('C4','3','deg','8.24','1','0.951506028','0.882615408','0.946437027','0.001298741','0.470670835'),
 ('C5','4','deg','8.21','1','0.936925672','0.882960883','0.928147423','0.002266027','0.470788445'),
 ('C6','4.4','deg','8.20','1','0.931296592','0.883076156','0.920785944','0.002721138','0.470827638'),
 ('C7','4.5','deg','8.14','0.996','0.929906935','0.883768988','0.919567702','0.002527935','0.468820019'),
 ('C8','4.6','deg','7.99','0.9857','0.928524243','0.88551009','0.919382916','0.001819641','0.463775726'),
 ('C9','4.7','deg','7.85','0.9758','0.927148478','0.887146816','0.919202421','0.001110842','0.459098677'),
 ('C10','4.8','deg','7.73','0.9663','0.925779599','0.888558776','0.919022062','0.000403618','0.454696607'),
 ('C11','4.9','deg','7.60','0.9567','0.924417568','0.890097894','0.918922791','0','0.450462877'),
 ('C12','5','deg','7.46','0.947','0.923062346','0.891766523','0.918905616','0','0.446419639'),
]

def pins(b):
    return {k: (1 + Fr(2*k-1, 2)*b, V - 1 - Fr(7-2*k, 2)*b) for k in (1, 2, 3)}

# ---------- independent hypothesis check, thm:four ----------
def check_four_row(row):
    name, d, du, beta, H, S, a, b, SA, E, ZH, ZR = row
    H, S, a, b, SA, E, ZH, ZR = map(Fr, (H, S, a, b, SA, E, ZH, ZR))
    wd = width_enclosure(d, du); wb = width_enclosure(beta, 'deg')
    R = V - 4*H
    checks = {
     'delta<beta (w enclosures disjoint)': wd[1] < wb[0],
     'H<=1': H <= 1, '5H>V': 5*H > V, '1/2<R<H': Fr(1,2) < R < H,
     'a>=b': a >= b, 'a<=1/w(delta)': a*wd[1] <= 1, 'b<=1/w(beta)': b*wb[1] <= 1,
     '2+a+2b>V': 2 + a + 2*b > V,
     '0<S<=1': 0 < S <= 1,
     'S<=ell_H(w(delta)) [ell_H decreasing: use w_hi]': S <= ell(H, wd[1]),
     'S<=ell_R(w(beta))': S <= ell(R, wb[1]),
     'S_A^- <= ell_H(w(delta))': SA <= ell(H, wd[1]),
     'Z_H<=ell_H(w(beta))/2': 2*ZH <= ell(H, wb[1]),
     'Z_R<=ell_R(w(beta))/2': 2*ZR <= ell(R, wb[1]),
     'E>=0': E >= 0,
     'E>=e_H on [1,w(delta)] (convex: endpoints of enclosure)': E >= max(e_fun(H, wd[0]), e_fun(H, wd[1]), Fr(0)),
     'E>=e_R on [1,w(beta)]': E >= max(e_fun(R, wb[0]), e_fun(R, wb[1]), Fr(0)),
    }
    P = pins(b); Z = {1: ZH, 2: ZH, 3: ZR}
    lowers = {'cover': V - 1 + E - 3*S}
    uppers = {'c<S': S}
    for k in (1, 2, 3):
        lowers[f'pin{k}+'] = P[k][1] - Z[k] - k*S
        uppers[f'pin{k}-'] = P[k][0] + Z[k] - k*S
    cmin = max(lowers.values()); cmax = min(uppers.values())
    checks['window nonempty c_-<c_+'] = cmin < cmax
    ok = all(checks.values())
    q3 = cmin + 3*S   # q_3 > this for every c in W
    slack = {
     'chain_margin 2+a+2b-V': 2 + a + 2*b - V,
     'cover_margin 4S-(V-1+E)': 4*S - (V - 1 + E),
     'window_width': cmax - cmin,
     'binding_lower': max(lowers, key=lowers.get), 'binding_upper': min(uppers, key=uppers.get),
     'visibility_T 2Z_R-S': 2*ZR - S, 'visibility_T ell_R(w_beta_hi)-S': ell(R, wb[1]) - S,
     'A_length_margin S_A^- - S': SA - S,
     'capacity 5H-V (five A overflow)': 5*H - V,
     'capacity 4H+R-V (exact zero: strictness of >R is the whole margin)': 4*H + R - V,
     'capacity line3 V-(3H+2R) (room left with 3A+2T)': V - (3*H + 2*R),
     'reflection 2q3-V-sqrt2 >= (lower bound)': 2*q3 - V - SQRT2_HI,
     'q3 - V/2': q3 - V/2,
     'E_slack (E - max(e_H,e_R,0))': E - max(e_fun(H, wd[0]), e_fun(H, wd[1]), e_fun(R, wb[0]), e_fun(R, wb[1]), Fr(0)),
    }
    return ok, checks, {k: (str(v) if isinstance(v, Fr) else v) for k, v in slack.items()}, \
           {k: float(v) for k, v in slack.items() if isinstance(v, Fr)}, (cmin, cmax)

# ---------- independent hypothesis check, thm:main ----------
def check_main_row(row):
    name, d, du, beta, H, a, b, S, E, Z = row
    H, a, b, S, E, Z = map(Fr, (H, a, b, S, E, Z))
    wd = width_enclosure(d, du); wb = width_enclosure(beta, 'deg'); R = V - 4*H
    checks = {
     'delta<beta': wd[1] < wb[0], 'H<=1': H <= 1, '5H>V': 5*H > V, 'a>=b': a >= b,
     'a<=1/w(delta)': a*wd[1] <= 1, 'b<=1/w(beta)': b*wb[1] <= 1,
     'S<=w(d)-H(w(d)^2-1)': S <= ell(H, wd[1]),
     'E>=max(0,e_H(w(delta)))': E >= max(Fr(0), e_fun(H, wd[0]), e_fun(H, wd[1])),
     'Z<=ell_R(w(beta))/2': 2*Z <= ell(R, wb[1]),
     '2+a+2b>V': 2 + a + 2*b > V, '1/2<S<=1': Fr(1,2) < S <= 1, 'S>=b': S >= b,
     '4S>V-1+E': 4*S > V - 1 + E, '2+5b/2+Z>V+E': 2 + Fr(5,2)*b + Z > V + E,
    }
    L1 = V - 1 + E - 3*S; L2 = V - 1 - Fr(5,2)*b - Z - S; U1 = S; U2 = 1 + Fr(5,2)*b + Z - 3*S
    checks['window max(L1,L2)<min(U1,U2)'] = max(L1, L2) < min(U1, U2)
    return all(checks.values()), checks, {'window_width': str(min(U1,U2)-max(L1,L2)),
        'chain_margin': str(2+a+2*b-V), 'cover_margin': str(4*S-(V-1+E)), 'zone_margin': str(2+Fr(5,2)*b+Z-V-E)}

# ---------- the abstraction ----------
class Abstraction:
    """Exact data of the abstraction for one thm:four row.
    An A-datum is (p, w) with 1<=w<=w(delta): interval K_H=(p-l/2,p+l/2), l=ell_H(w).
    A T-datum is (p, w) with w(delta)<w<=w(beta): interval K_R with l=ell_R(w).
    Local constraints: w/2<=p<=V-w/2 (container), pinned T centres in [P_k^-,P_k^+].
    Capacity model on a line x=q (sum of disjoint open chords <= V): an A whose
    K_H contains q contributes >=H; a T whose K_R contains q contributes >R;
    the pinned square k on q_k contributes >=H (k=1,2) or >R (k=3).
    A line is infeasible iff  nA*H + nT_pin_H*H + nT_R*R  >= V with at least one
    strict (>R) contribution, or > V."""
    def __init__(self, row):
        self.name, d, du, beta, H, S, a, b, SA, E, ZH, ZR = row
        self.H, self.S, self.a, self.b, self.E, self.ZH, self.ZR = map(Fr, (H, S, a, b, E, ZH, ZR))
        self.R = V - 4*self.H
        self.wd = width_enclosure(d, du); self.wb = width_enclosure(beta, 'deg')
        self.P = pins(self.b); self.Z = {1: self.ZH, 2: self.ZH, 3: self.ZR}
        _, _, _, _, (self.cmin, self.cmax) = check_four_row(row)

    def hits(self, interval, c):
        """indices j in 0..3 with c+jS in the OPEN interval (alpha, omega)"""
        alpha, omega = interval
        return [j for j in range(4) if alpha < c + j*self.S < omega]

    def evaluate(self, A, T, pinned_idx, c, reflect=False):
        """A: list of (p,w) for 13 type A; T: list of (p,w) for 4 type T;
        pinned_idx: indices into T of chain positions 2,3,4 (in chain order);
        c: phase. Returns per-line feasibility report for one grid.
        reflect=True evaluates the reflected packing (p -> V-p, chain order reversed)."""
        H, R, S = self.H, self.R, self.S
        def refl(p): return V - p if reflect else p
        pin = list(reversed(pinned_idx)) if reflect else list(pinned_idx)
        # pinned position k (=1,2,3 -> chain position k+1) must lie in [P_k^-,P_k^+]
        pin_ok = all(self.P[k][0] <= refl(T[pin[k-1]][0]) <= self.P[k][1] for k in (1,2,3))
        pin_line_ok = all(abs(c + k*S - refl(T[pin[k-1]][0])) < self.Z[k] for k in (1,2,3))
        lines = []
        cover_A = []; cover_T = []
        for j in range(4):
            q = c + j*S
            nA = sum(1 for (p, w) in A if abs(q - refl(p)) < ell(H, w)/2)
            # T contributions
            contrib_H = 0; contrib_R = 0; strict = False
            for m, (p, w) in enumerate(T):
                inKR = abs(q - refl(p)) < ell(R, w)/2
                is_pinned_here = (j >= 1 and pin[j-1] == m)
                if is_pinned_here and j in (1, 2):
                    contrib_H += 1          # chord >= H by Z_H pinning (strict inside open zone)
                elif is_pinned_here and j == 3:
                    contrib_R += 1; strict = True
                elif inKR:
                    contrib_R += 1; strict = True
            total = nA*H + contrib_H*H + contrib_R*R
            infeasible = total > V or (total == V and strict)
            lines.append({'j': j, 'q': str(q), 'nA': nA, 'T_geH': contrib_H, 'T_gtR': contrib_R,
                          'total_lower_bound': str(total), 'excess_over_V': str(total - V),
                          'infeasible': infeasible})
        for (p, w) in A:
            cover_A.append(len(self.hits((refl(p) - ell(H, w)/2, refl(p) + ell(H, w)/2), c)))
        for (p, w) in T:
            cover_T.append(len(self.hits((refl(p) - ell(R, w)/2, refl(p) + ell(R, w)/2), c)))
        return {'pin_intervals_ok': pin_ok, 'pin_lines_within_Z': pin_line_ok,
                'all_A_covered': all(n >= 1 for n in cover_A), 'all_T_covered': all(n >= 1 for n in cover_T),
                'A_hit_counts': cover_A, 'T_hit_counts': cover_T,
                'lines': lines, 'grid_feasible': not any(l['infeasible'] for l in lines)}

def rand_frac(lo, hi, den=10**9):
    """uniform-ish rational in [lo,hi] with denominator den (exact Fraction)"""
    n_lo = (lo.numerator*den + lo.denominator - 1)//lo.denominator
    n_hi = (hi.numerator*den)//hi.denominator
    if n_hi < n_lo: return lo
    return Fr(random.randint(n_lo, n_hi), den)

def random_search(ab, N, seed):
    random.seed(seed)
    stats = {'N': N, 'orig_feasible': 0, 'refl_feasible': 0, 'both_feasible': 0,
             'pins_violated': 0, 'coverage_failed': 0, 'min_total_infeasible_lines': 8}
    worst = None
    wd_hi = ab.wd[1]; wb_lo = ab.wb[0]
    for it in range(N):
        A = []
        for i in range(13):
            w = rand_frac(Fr(1), ab.wd[0]); p = rand_frac(w/2, V - w/2); A.append((p, w))
        T = []
        for k in (1, 2, 3):   # pinned squares: centre anywhere in [P_k^-,P_k^+]
            w = rand_frac(wd_hi + Fr(1, 10**9), wb_lo); p = rand_frac(ab.P[k][0], ab.P[k][1]); T.append((p, w))
        w = rand_frac(wd_hi + Fr(1, 10**9), wb_lo); p = rand_frac(w/2, V - w/2); T.append((p, w))   # Q*
        c = rand_frac(ab.cmin + Fr(1, 10**12), ab.cmax - Fr(1, 10**12))
        r0 = ab.evaluate(A, T, (0, 1, 2), c, False); r1 = ab.evaluate(A, T, (0, 1, 2), c, True)
        if not (r0['pin_intervals_ok'] and r0['pin_lines_within_Z'] and r1['pin_intervals_ok'] and r1['pin_lines_within_Z']):
            stats['pins_violated'] += 1
        if not (r0['all_A_covered'] and r0['all_T_covered'] and r1['all_A_covered'] and r1['all_T_covered']):
            stats['coverage_failed'] += 1
        stats['orig_feasible'] += r0['grid_feasible']; stats['refl_feasible'] += r1['grid_feasible']
        stats['both_feasible'] += (r0['grid_feasible'] and r1['grid_feasible'])
        n_inf = sum(l['infeasible'] for l in r0['lines']) + sum(l['infeasible'] for l in r1['lines'])
        if n_inf < stats['min_total_infeasible_lines']:
            stats['min_total_infeasible_lines'] = n_inf; worst = {'c': str(c), 'A': [(str(p), str(w)) for p, w in A],
                'T': [(str(p), str(w)) for p, w in T], 'orig': r0, 'refl': r1}
    return stats, worst

def saturated_attack(ab):
    """Structured attack: place 13 A intervals so the ORIGINAL grid is exactly
    saturated (4,3,3,3), each A hitting exactly one line, pinned T's at the
    centres of their pins, Q* with chord >R on q_3 only (as the single-grid
    argument forces). Then follow the reflected grid exactly."""
    c = (ab.cmin + ab.cmax)/2; S = ab.S; H = ab.H
    w_A = Fr(1)  # axis-parallel A squares (tilt 0 <= delta): K_H = (p-1/2, p+1/2)
    A = []
    for j, n in enumerate((4, 3, 3, 3)):
        q = c + j*S
        for _ in range(n):
            A.append((q, w_A))          # interval (q-1/2,q+1/2) contains q_j only (S>1/2)
    wT = ab.wb[0]                       # T squares as wide as allowed (lower enclosure of w(beta))
    T = [((ab.P[k][0] + ab.P[k][1])/2, wT) for k in (1, 2, 3)]
    # Q*: K_R must contain q_3 but not q_2: put its centre so that q_3 is inside, as far right as the wall allows
    q3 = c + 3*S
    pQ = min(V - wT/2, q3 + ell(ab.R, wT)/2 - Fr(1, 10**6))
    T.append((pQ, wT))
    r0 = ab.evaluate(A, T, (0, 1, 2), c, False); r1 = ab.evaluate(A, T, (0, 1, 2), c, True)
    # Q* projection test (the proof's final step)
    lo, hi = pQ - wT/2, pQ + wT/2
    refl_lines_in_Q_proj = [j for j in range(4) if lo < V - (c + j*S) < hi]
    refl_lines_in_Q_KR = [j for j in range(4) if abs(V - (c + j*S) - pQ) < ell(ab.R, wT)/2]
    return {'c': str(c), 'Qstar_centre': str(pQ), 'Qstar_width': str(wT),
            'orig': r0, 'refl': r1,
            'reflected_lattice_points_in_Qstar_projection (indices j of V-q_j)': refl_lines_in_Q_proj,
            'reflected_lattice_points_in_Qstar_KR': refl_lines_in_Q_KR,
            'Qstar_contains_q3_and_V-q3': (lo < q3 < hi) and (lo < V - q3 < hi),
            '2q3-V': str(2*q3 - V), 'sqrt2_upper': str(SQRT2_HI)}

def main():
    out = {'producer_commit': 'c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6', 'V': str(V),
           'pi_enclosure': [str(PI_LO), str(PI_HI)], 'four_rows': {}, 'main_rows': {},
           'random_search': {}, 'saturated_attack': {}}
    all_ok = True
    print('== thm:four rows: independent hypothesis check (own kernel) ==')
    for row in F_ROWS:
        ok, checks, slack_s, slack_f, (cmin, cmax) = check_four_row(row)
        all_ok &= ok
        out['four_rows'][row[0]] = {'all_hypotheses_hold': ok, 'checks': checks, 'slack': slack_s,
                                    'c_minus': str(cmin), 'c_plus': str(cmax)}
        bad = [k for k, v in checks.items() if not v]
        print(f"{row[0]:4s} {'PASS' if ok else 'FAIL '+str(bad)}  window={slack_f['window_width']:.3e} "
              f"chain={slack_f['chain_margin 2+a+2b-V']:.4f} cover={slack_f['cover_margin 4S-(V-1+E)']:.4f} "
              f"vis={slack_f['visibility_T 2Z_R-S']:.5f} SA-S={slack_f['A_length_margin S_A^- - S']:.4f} "
              f"5H-V={slack_f['capacity 5H-V (five A overflow)']:.4f} refl={slack_f['reflection 2q3-V-sqrt2 >= (lower bound)']:.3f} "
              f"bind=({slack_s['binding_lower']},{slack_s['binding_upper']})")
    print('== thm:main rows ==')
    for row in C_ROWS:
        ok, checks, slack = check_main_row(row); all_ok &= ok
        out['main_rows'][row[0]] = {'all_hypotheses_hold': ok, 'checks': checks, 'slack': slack}
        bad = [k for k, v in checks.items() if not v]
        print(f"{row[0]:4s} {'PASS' if ok else 'FAIL '+str(bad)}  window={float(Fr(slack['window_width'])):.3e} "
              f"chain={float(Fr(slack['chain_margin'])):.4f} cover={float(Fr(slack['cover_margin'])):.4f} zone={float(Fr(slack['zone_margin'])):.5f}")
    out['all_25_rows_hypotheses_hold'] = all_ok
    print('== exact random search over the abstraction (rational data) ==')
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    for row in (F_ROWS[0], F_ROWS[5], F_ROWS[10], F_ROWS[12]):
        ab = Abstraction(row)
        stats, worst = random_search(ab, N, seed=20260922)
        out['random_search'][row[0]] = {'stats': stats, 'least_infeasible_example': worst}
        print(row[0], stats)
    print('== structured single-grid-saturated attack, followed through the reflected grid ==')
    for row in F_ROWS:
        ab = Abstraction(row)
        res = saturated_attack(ab)
        out['saturated_attack'][row[0]] = res
        o = res['orig']; r = res['refl']
        print(f"{row[0]:4s} orig lines nA={[l['nA'] for l in o['lines']]} infeasible={[l['infeasible'] for l in o['lines']]} "
              f"grid_feasible={o['grid_feasible']} | refl nA={[l['nA'] for l in r['lines']]} "
              f"T>R={[l['T_gtR'] for l in r['lines']]} infeasible={[l['infeasible'] for l in r['lines']]} "
              f"Q* K_R meets reflected lines {res['reflected_lattice_points_in_Qstar_KR']}; "
              f"Q* proj contains q3 and V-q3: {res['Qstar_contains_q3_and_V-q3']}")
    json.dump(out, open('abstract_config_search.json', 'w'), indent=1, default=str)
    print('written abstract_config_search.json; all 25 rows hypotheses hold:', all_ok)

if __name__ == '__main__':
    main()
