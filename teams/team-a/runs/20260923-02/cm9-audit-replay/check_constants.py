"""Item 1 (constants, surplus, 9-degree comparison) with mutation controls.

Replay:  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-replay/check_constants.py
Reads certificate.json of 04b96a7 via `git show` as DATA only (string values).
"""
import json, subprocess, sys
from fractions import Fraction as F
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kernel import (constants, hypotheses, margins, Q5, pi_bounds,
                    width_bounds_interval)

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
PROD = '04b96a7:research/master/chain-chord-mass-20260922/'

# Values transcribed by hand from the table and margin display of
# NINE_DEGREE_THEOREM.tex (sha256 49483f68...acaa48).
TEX = dict(W='2289/2000', b='2000/2289', E='83521/8000000', q='7916471/8000000',
           G='5311121/5722500', w0='5722500/5311121',
           D='9186785081/18312000000', T='1239521/4000000', B='5896142/1239521')
TEX_MARGINS = dict(outer_spacing='467008519/9156000000',
                   middle_spacing='1623008519/18312000000',
                   W_minus_2D='1292256919/9156000000',
                   comparison='158125428814199/42488968000000000',
                   surplus='42136531/774700625')


def nine_degree(W):
    """w(9deg)^2 = (3+sqrt5)/4 derived in Q(sqrt5); returns the checks."""
    s = Q5(F(-1, 4), F(1, 4))                       # (sqrt5 - 1)/4
    r = {}
    r['s_root_quadratic'] = (4 * s * s + 2 * s - 1) == Q5(0)
    r['triple_eq_double'] = (3 * s - 4 * s * s * s) == (1 - 2 * s * s)
    r['s_in_(0,1)'] = s.sign() > 0 and (1 - s).sign() > 0
    # other root of 4s^2+2s-1 is (-1-sqrt5)/4 < 0, root s=1 excluded by s<1
    r['other_root_negative'] = Q5(F(-1, 4), F(-1, 4)).sign() < 0
    w9sq = 1 + s                                     # 1 + sin 18deg
    r['w9_sq_equals_(3+sqrt5)/4'] = w9sq == Q5(F(3, 4), F(1, 4))
    x = 4 * W * W - 3
    r['4W2_minus_3'] = str(x)
    r['4W2_minus_3_positive'] = x > 0
    r['(4W2-3)^2_minus_5'] = str(x * x - 5)
    # Squaring direction: x > 0 and x^2 > 5  ==>  x > sqrt5 (both sides >= 0).
    r['W_sq_gt_w9_sq'] = (x > 0 and x * x > 5)
    # Same comparison by the exact Q(sqrt5) sign routine (independent path).
    r['W_sq_minus_w9sq_sign'] = (Q5(W * W) - w9sq).sign()
    return r


def trig_enclosure(W):
    """Independent check with proved enclosures: w(pi/20) < W, and an
    enclosure of the exact endpoint tilt t_W with w(t_W) = W (degrees)."""
    plo, phi = pi_bounds()
    t_lo, t_hi = plo / 20, phi / 20
    wlo, whi = width_bounds_interval(t_lo, t_hi)
    out = {'pi_lower': float(plo), 'pi_upper': float(phi),
           'pi_width_lt_1e-50': (phi - plo) < F(1, 10**50),
           'w9_upper_float': float(whi), 'w9_upper_lt_W': whi < W}
    # bracket t_W in degrees: w(a deg) upper < W < w(a' deg) lower
    lo, hi = F(9), F(10)
    def wdeg(a):
        return width_bounds_interval(a * plo / 180, a * phi / 180)
    assert wdeg(lo)[1] < W < wdeg(hi)[0]
    for _ in range(30):
        mid = (lo + hi) / 2
        wl, wh = wdeg(mid)
        if wh < W:
            lo = mid
        elif wl > W:
            hi = mid
        else:
            break
    out['t_W_degrees_bracket'] = [float(lo), float(hi)]
    out['t_W_bracket_certified'] = wdeg(lo)[1] < W < wdeg(hi)[0]
    return out


def run(V=F(11689, 2500), W=F(2289, 2000), eps=F(1, 10**6)):
    k = constants(V, W, eps)
    return k, hypotheses(k), margins(k)


def main():
    k, hyp, mar = run()
    res = {}
    res['hypotheses_all_true'] = all(hyp.values())
    res['hypotheses_failed'] = [n for n, v in hyp.items() if not v]
    res['D_is_wall_term'] = k['D'] == k['D_wall'] and k['D_wall'] > k['D_mid']
    res['tex_table_match'] = {n: k[n] == F(v) for n, v in TEX.items()}
    res['tex_margin_match'] = {n: mar[n] == F(v) for n, v in TEX_MARGINS.items()}
    res['surplus_gt_1/20'] = mar['surplus'] > F(1, 20)
    res['surplus_float'] = float(mar['surplus'])
    res['mass_lemma_tightness_2(W-q)/T_minus_1'] = str(2 * (k['W'] - k['q']) / k['T'] - 1)
    res['mass_lemma_tightness_equals_2eps/T'] = (
        2 * (k['W'] - k['q']) / k['T'] - 1 == 2 * k['eps'] / k['T'])
    # certificate.json read as DATA only
    try:
        cj = json.loads(subprocess.run([GIT, 'show', PROD + 'certificate.json'],
                        capture_output=True, text=True, check=True, cwd=HERE).stdout)
        c = cj['certificate']
        keymap = dict(V='V', W='W', b='b', E='E', q='q', G='G', w0='w0', D='D', T='T',
                      B='pinned_mass_lower', eps='epsilon')
        res['certificate_json_match'] = all(F(c[v]) == k[n] for n, v in keymap.items())
        cm = c['margins']
        res['certificate_json_margins_match'] = (
            F(cm['outer_probe_gap']) == mar['outer_spacing'] and
            F(cm['middle_probe_gap']) == mar['middle_spacing'] and
            F(cm['positive_pin_chords']) == mar['W_minus_2D'] and
            F(cm['width_comparison']) == mar['comparison'] and
            F(cm['mass_surplus']) == mar['surplus'])
        nd = cj['nine_degree_comparison']
        res['certificate_json_nine_degree_match'] = (
            F(nd['four_W_squared_minus_three']) == 4 * k['W'] ** 2 - 3 and
            F(nd['squared_margin_over_five']) == (4 * k['W'] ** 2 - 3) ** 2 - 5)
    except Exception as e:  # pragma: no cover
        res['certificate_json_match'] = 'unavailable: %s' % e
    res['nine_degree'] = nine_degree(k['W'])
    res['trig_enclosure'] = trig_enclosure(k['W'])

    # ---------------- mutation controls: each must make SOME check fail ----
    muts = {
        'W+1/2000 (=229/200)': dict(W=F(2289, 2000) + F(1, 2000)),
        'W=23/20': dict(W=F(23, 20)),
        'eps=0': dict(eps=F(0)),
        'eps=-1/100': dict(eps=F(-1, 100)),
        'V+1/100': dict(V=F(11689, 2500) + F(1, 100)),
        'V=5': dict(V=F(5)),
        'eps=1/50': dict(eps=F(1, 50)),
    }
    mres = {}
    for name, kw in muts.items():
        kk, hh, mm = run(**kw)
        mres[name] = [n for n, v in hh.items() if not v]
    res['mutations_failed_checks'] = mres
    res['all_mutations_rejected'] = all(len(v) > 0 for v in mres.values())
    # Slack exploration (information only): largest W, with eps fixed, for which
    # every hypothesis still holds; W+1/20000 still passes, so W is not tight.
    lo, hi = F(2289, 2000), F(229, 200)
    assert all(run(W=lo)[1].values()) and not all(run(W=hi)[1].values())
    for _ in range(40):
        mid = (lo + hi) / 2
        if all(run(W=mid)[1].values()):
            lo = mid
        else:
            hi = mid
    res['W_certificate_boundary_bracket'] = [float(lo), float(hi)]
    res['W_boundary_binding_checks'] = [n for n, v in run(W=hi)[1].items() if not v]
    # a one-digit typo in a tabulated constant must be detected
    typo = dict(TEX); typo['B'] = '5896143/1239521'
    res['typo_B_detected'] = k['B'] != F(typo['B'])
    typo2 = dict(TEX_MARGINS); typo2['surplus'] = '42136532/774700625'
    res['typo_surplus_detected'] = mar['surplus'] != F(typo2['surplus'])
    # 9-degree comparison mutation: W below w(9deg) must fail the squaring test
    Wbad = F(2288, 2000)
    nb = nine_degree(Wbad)
    res['nine_degree_mutation_W=2288/2000_fails'] = (not nb['W_sq_gt_w9_sq']
                                                     and nb['W_sq_minus_w9sq_sign'] < 0)
    # the squaring direction matters: x^2 > 5 with x < 0 must not pass
    x = -(4 * k['W'] ** 2 - 3)
    res['negative_x_with_x2_gt_5_rejected_by_sign_guard'] = not (x > 0 and x * x > 5)

    ok = (res['hypotheses_all_true'] and res['D_is_wall_term']
          and all(res['tex_table_match'].values())
          and all(res['tex_margin_match'].values()) and res['surplus_gt_1/20']
          and res['mass_lemma_tightness_equals_2eps/T']
          and res.get('certificate_json_match') is True
          and res.get('certificate_json_margins_match') is True
          and res.get('certificate_json_nine_degree_match') is True
          and all(res['nine_degree'][x] for x in ('s_root_quadratic', 'triple_eq_double',
                  's_in_(0,1)', 'other_root_negative', 'w9_sq_equals_(3+sqrt5)/4',
                  '4W2_minus_3_positive', 'W_sq_gt_w9_sq'))
          and res['nine_degree']['W_sq_minus_w9sq_sign'] == 1
          and res['trig_enclosure']['w9_upper_lt_W']
          and res['trig_enclosure']['t_W_bracket_certified']
          and res['all_mutations_rejected'] and res['typo_B_detected']
          and res['typo_surplus_detected']
          and res['nine_degree_mutation_W=2288/2000_fails']
          and res['negative_x_with_x2_gt_5_rejected_by_sign_guard'])
    res['STATUS'] = 'PASS' if ok else 'FAIL'
    (HERE / 'constants_summary.json').write_text(json.dumps(res, indent=1) + '\n')
    print('STATUS', res['STATUS'])
    print('surplus', mar['surplus'], '~', float(mar['surplus']))
    print('t_W bracket (deg)', res['trig_enclosure']['t_W_degrees_bracket'])
    print('mutations', mres)
    assert ok


if __name__ == '__main__':
    main()
