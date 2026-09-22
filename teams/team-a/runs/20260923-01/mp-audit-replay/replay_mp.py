"""Task 1-2: independent exact replay of MP6a/b, MP7a/b and controls N6/N7/NA.

Input: certificate.json read (as data) from the immutable commit 4973931 via
`git show`.  All decisions use fractions.Fraction and the own kernel my_kernel.py.

Replay: /opt/homebrew/bin/python3 replay_mp.py   (from this directory)
Output: replay_mp.json and a short summary on stdout.
"""
import json
import subprocess
from fractions import Fraction as Fr
from pathlib import Path

import my_kernel as K

HERE = Path(__file__).resolve().parent
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
COMMIT = '4973931e85c626729cc079e8a824467787753a26'
CERT = 'research/master/adjacent-chord-budgets-20260922/certificate.json'
V = Fr(11689, 2500)
NINE = 10 ** 9


def load_cert():
    raw = subprocess.run([GIT, 'show', f'{COMMIT}:{CERT}'], cwd=HERE, capture_output=True, check=True).stdout
    import hashlib
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def enclosures(delta, unit, beta_deg, H):
    """Tight own enclosures of the true analytic quantities (lower / upper)."""
    wd = K.width_encl(delta, unit)
    wb = K.width_encl(beta_deg, 'deg')
    R = V - 4 * H
    J = (V - 3 * H) / 2
    # ell_h decreasing on [1, sqrt 2] for h > 1/2  =>  ell_h(w(t)) >= ell_h(w_hi)
    assert H > Fr(1, 2) and R > Fr(1, 2) and J > Fr(1, 2)
    true = {
        # lower and upper bounds of 1/w(delta), 1/w(beta), ell_H(w(delta)), ell_R(w(beta)), ell_J(w(beta))
        'inv_wd': (1 / wd[1], 1 / wd[0]),
        'inv_wb': (1 / wb[1], 1 / wb[0]),
        'ellH_d': (K.ell(H, wd[1]), K.ell(H, wd[0])),
        'ellR_b': (K.ell(R, wb[1]), K.ell(R, wb[0])),
        'ellJ_b': (K.ell(J, wb[1]), K.ell(J, wb[0])),
        # e_H convex: e_H(w(delta)) <= max over the enclosure endpoints; for H=1 increasing on w>=1
        'eH_d': (min(K.e_fn(H, wd[0]), K.e_fn(H, wd[1])) if H == 1 else None,
                 max(K.e_fn(H, wd[0]), K.e_fn(H, wd[1]))),
    }
    return wd, wb, R, J, true


def own_nine_digit(true):
    return {
        'a': K.floor_to(true['inv_wd'][0], NINE),
        'b': K.floor_to(true['inv_wb'][0], NINE),
        'S': K.floor_to(min(Fr(1), true['ellH_d'][0]), NINE),
        'E': K.ceil_to(max(Fr(0), true['eH_d'][1]), NINE),
        'L_R': K.floor_to(min(Fr(1), true['ellR_b'][0]), NINE),
        'L_J': K.floor_to(min(Fr(1), true['ellJ_b'][0]), NINE),
    }


def margins(c, V=V):
    a, b, S, E, eps, LR, LJ = c['a'], c['b'], c['S'], c['E'], c['eps'], c['L_R'], c['L_J']
    G = V - 2 - 2 * b
    M = (V - 2 - b) / 2
    return G, M, {
        'chain': 2 + a + 2 * b - V,                        # eq:chain  2+a+2b>V
        'outer_probe_positive': 1 - E - eps,               # eq:A      eps<1-E
        'outer_gap_coverage': S - (G + E + eps),           # eq:gaps   G+E+eps<S
        'middle_gap_coverage': S - M,                      # eq:gaps   M<S
        'outer_T_chord': LR / 2 - (V - 2 - Fr(5, 2) * b + E + eps),  # eq:weak first
        'weak_middle_T_chord': LR - G,                     # eq:weak second
        'strong_six': LJ - M,                              # M<L_J  (six-T)
        'strong_seven': LJ - G,                            # G<L_J  (seven-T)
    }


def full_conditions(delta, unit, beta, c, true, wd, wb, R, J, mode):
    """Every hypothesis of thm:main, checked with own enclosures."""
    H, a, b, S, E, eps, LR, LJ = c['H'], c['a'], c['b'], c['S'], c['E'], c['eps'], c['L_R'], c['L_J']
    tl_d, tu_d = K.angle_encl(delta, unit)
    tl_b, tu_b = K.angle_encl(beta, 'deg')
    p = K.pi_encl()
    G, M, m = margins(c)
    chk = {
        '0<=delta<beta<=pi/4': 0 <= tl_d and tu_d < tl_b and 4 * tu_b <= p[0],
        '0<H<=1': 0 < H <= 1,
        '5H>V': 5 * H > V,
        'a>=b>0': a >= b > 0,
        'a<=1/w(delta)': a <= true['inv_wd'][0],
        'b<=1/w(beta)': b <= true['inv_wb'][0],
        '2+a+2b>V': m['chain'] > 0,
        '0<S<=ell_H(w(delta))': 0 < S <= true['ellH_d'][0],
        'E>=max(0,e_H(w(delta)))': E >= 0 and E >= true['eH_d'][1],
        '0<eps<1-E': 0 < eps and m['outer_probe_positive'] > 0,
        'R=V-4H': c['R'] == V - 4 * H,
        'J=(V-3H)/2': c['J'] == (V - 3 * H) / 2,
        '0<L_R<=ell_R(w(beta))': 0 < LR <= true['ellR_b'][0],
        '0<L_J<=ell_J(w(beta))': 0 < LJ <= true['ellJ_b'][0],
        '1/2<R<J<H<=1': Fr(1, 2) < R < J < H <= 1,
        'G+E+eps<S': m['outer_gap_coverage'] > 0,
        'M<S': m['middle_gap_coverage'] > 0,
        'V-2-5b/2+E+eps<L_R/2': m['outer_T_chord'] > 0,
        'G<L_R': m['weak_middle_T_chord'] > 0,
    }
    if mode == 6:
        chk['M<L_J'] = m['strong_six'] > 0
    else:
        chk['G<L_J'] = m['strong_seven'] > 0
    return G, M, m, chk


def best_possible_margins(true, eps_inf=True):
    """Upper bounds of the margins achievable by ANY valid constant choice
    (a,b,S,L_R,L_J at most the true values, E at least the true value, eps -> 0+).
    If such an upper bound is <= 0 the criterion with H=1 genuinely fails."""
    c = {'a': true['inv_wd'][1], 'b': true['inv_wb'][1], 'S': min(Fr(1), true['ellH_d'][1]),
         'E': max(Fr(0), true['eH_d'][0]), 'eps': Fr(0),
         'L_R': min(Fr(1), true['ellR_b'][1]), 'L_J': min(Fr(1), true['ellJ_b'][1])}
    # margins are monotone: increasing in a,b? (G,M decrease with b) -> using largest b is favourable
    return margins(c)[2]


def main():
    cert, sha = load_cert()
    out = {'input_commit': COMMIT, 'certificate_sha256': sha, 'pi_encl_width': str(K.pi_encl()[1] - K.pi_encl()[0]),
           'rows': [], 'controls': []}
    ok_all = True
    for group, key in (('certificates', 'rows'), ('negative_controls', 'controls')):
        for r in cert[group]:
            mode = r['conclusion_min_T']
            delta, unit, beta = r['delta'], r['delta_unit'], r['beta_degrees']
            H = Fr(r['H'])
            wd, wb, R, J, true = enclosures(delta, unit, beta, H)
            c = {k: Fr(r[k]) for k in ('H', 'R', 'J', 'a', 'b', 'S', 'E')}
            c['eps'] = Fr(r['epsilon'])
            c['L_R'] = Fr(r['ell_R_lower'])
            c['L_J'] = Fr(r['ell_J_lower'])
            G, M, m, chk = full_conditions(delta, unit, beta, c, true, wd, wb, R, J, mode)
            own = own_nine_digit(true)
            same_constants = {k: (own[k] == c[k]) for k in own}
            # the seven named certificate margins, reproduced exactly
            named = dict(m)
            named['strong_middle_chords'] = m['strong_six'] if mode == 6 else m['strong_seven']
            del named['strong_six'], named['strong_seven']
            exact_match = {k: (str(named[k]) == r['margins'][k]) for k in r['margins']}
            gm = (str(G) == r['gap_max'], str(M) == r['gap_average_max'])
            failing = sorted(k for k, v in chk.items() if not v)
            best = best_possible_margins(true)
            best_named = dict(best)
            best_named['strong_middle_chords'] = best['strong_six'] if mode == 6 else best['strong_seven']
            del best_named['strong_six'], best_named['strong_seven']
            genuinely_negative = sorted(k for k, v in best_named.items() if v <= 0)
            rec = {
                'name': r['name'], 'mode': mode, 'delta': f'{delta} {unit}', 'beta_deg': beta,
                'w_delta_encl_width': float(wd[1] - wd[0]), 'w_beta_encl_width': float(wb[1] - wb[0]),
                'own_nine_digit_constants': {k: str(v) for k, v in own.items()},
                'own_constants_equal_producer': same_constants,
                'producer_constants_valid_bounds': {k: chk[k] for k in ('a<=1/w(delta)', 'b<=1/w(beta)',
                                                                        '0<S<=ell_H(w(delta))', 'E>=max(0,e_H(w(delta)))',
                                                                        '0<L_R<=ell_R(w(beta))', '0<L_J<=ell_J(w(beta))')},
                'all_conditions': chk,
                'failing_conditions': failing,
                'named_margins_exact_match': exact_match,
                'gap_max_and_average_match': gm,
                'min_named_margin': str(min(named.values())),
                'argmin_named_margin': min(named, key=lambda k: named[k]),
                'best_possible_margin_upper_bounds_H1': {k: '<= ' + str(K.ceil_to(v, 10**12)) for k, v in best_named.items()},
                'criterion_fails_for_every_valid_constant_choice_H1': genuinely_negative,
            }
            if key == 'rows':
                good = not failing and all(exact_match.values()) and all(gm)
            else:
                good = bool(failing) and all(exact_match.values()) and all(gm) and bool(genuinely_negative)
            rec['verdict'] = 'PASS' if good else 'MISMATCH'
            ok_all &= good
            out[key].append(rec)
    # the decimal table printed in ADJACENT_CHORD_THEOREM.tex equals the certificate rationals
    tex = subprocess.run([GIT, 'show', f'{COMMIT}:research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex'],
                         cwd=HERE, capture_output=True, check=True).stdout.decode()
    table_ok = {}
    for r in cert['certificates']:
        line = [l for l in tex.splitlines() if l.strip().startswith(r['name'] + ' &') and l.count('&') == 6][0]
        vals = [Fr(x.strip().rstrip('\\').strip()) for x in line.split('&')[1:]]
        want = [Fr(r[k]) for k in ('a', 'b', 'S', 'E', 'ell_R_lower', 'ell_J_lower')]
        table_ok[r['name']] = vals == want
    out['tex_table_equals_certificate'] = table_ok
    ok_all &= all(table_ok.values())
    out['overall'] = 'PASS' if ok_all else 'FAIL'
    (HERE / 'replay_mp.json').write_text(json.dumps(out, indent=1) + '\n')
    for rec in out['rows'] + out['controls']:
        print(rec['name'], rec['verdict'], 'failing=', rec['failing_conditions'],
              'min margin', rec['min_named_margin'], '(' + rec['argmin_named_margin'] + ')',
              'own==producer consts:', all(rec['own_constants_equal_producer'].values()),
              'genuine fails:', rec['criterion_fails_for_every_valid_constant_choice_H1'])
    print('tex table == certificate:', out['tex_table_equals_certificate'])
    print('OVERALL', out['overall'])


if __name__ == '__main__':
    main()
