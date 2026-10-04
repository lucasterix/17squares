"""q4-sw-audit-check: re-verify EVERY emitted witness with the checker's own kernel.

Sources (data only): the master's committed controls/*_result.json (byte copies
from origin/main in inputs/controls/) and the auditor's run/*_result.json for the
seven controls and five extras.  Also compares status/witness/stats between the
master's committed results and the auditor's reruns.  No master code, no auditor code.

Replay: python witness_check.py   (writes WITNESS_CHECK.json, prints WITNESS CHECK PASS)
"""
from fractions import Fraction as F
import json, pathlib
from ck_exact import Q2, Z, req, CheckError, admissible, peval, real_roots

HERE = pathlib.Path(__file__).resolve().parent
AUD = HERE.parent / 'q4-sw-audit'
CONTROLS = ['empty_container', 'too_small_container', 'four_square_block', 'rotated_only',
            'isolated_quadratic', 'orientation_lens', 'E1V_missing15']
EXTRAS = ['X1_strip_endpoint', 'X2_fr_tangent', 'X3_grid_hole', 'X4_strip_negative', 'X5_isolated_unequal']
EXPECT = {'empty_container': 'feasible', 'too_small_container': 'infeasible', 'four_square_block': 'infeasible',
          'rotated_only': 'feasible', 'isolated_quadratic': 'feasible', 'orientation_lens': 'infeasible',
          'E1V_missing15': 'feasible', 'X1_strip_endpoint': 'feasible', 'X2_fr_tangent': 'feasible',
          'X3_grid_hole': 'feasible', 'X4_strip_negative': 'infeasible', 'X5_isolated_unequal': 'feasible'}


def load(p):
    return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))


def pose(w):
    if 'q' in w:
        q = F(w['q'])
        req(F(w['cos']) == (1 - q * q) / (1 + q * q) and F(w['sin']) == 2 * q / (1 + q * q), 'cos/sin vs q')
        return Z(q), (Z(F(w['x'])), Z(F(w['y']))), 'rational'
    qa = w['q_algebraic']
    poly = [F(c) for c in qa['polynomial_ascending']]
    lo, hi = map(F, qa['isolating_interval'])
    inside = [r for r in real_roots(poly) if (r - lo).sgn() > 0 and (Z(hi) - r).sgn() > 0]
    req(len(inside) == 1, 'isolating interval holds %d roots' % len(inside))
    q = inside[0]
    req(peval(poly, q).sgn() == 0, 'not a root')
    den = peval([F(c) for c in w['coordinate_denominator']], q)
    req(den.sgn() != 0, 'coordinate denominator zero at q')
    x = peval([F(c) for c in w['x_numerator']], q) / den
    y = peval([F(c) for c in w['y_numerator']], q) / den
    return q, (x, y), 'algebraic degree %d poly %s' % (len(poly) - 1, qa['polynomial_ascending'])


def main():
    out = {'cases': {}}
    for name in CONTROLS + EXTRAS:
        if name in CONTROLS:
            inst = load(HERE / ('inputs/controls/%s.json' % name))
            req(inst == load(AUD / ('inputs/controls/%s.json' % name)), 'audit input copy differs')
        else:
            inst = load(AUD / ('extra/%s.json' % name))
        results = {'audit_run': load(AUD / ('run/%s_result.json' % name))}
        if name in CONTROLS:
            results['master_committed'] = load(HERE / ('inputs/controls/%s_result.json' % name))
        rec = {}
        for src, res in results.items():
            req(res['status'] == EXPECT[name], '%s %s: status %s' % (name, src, res['status']))
            req(res['complete'] is True, 'complete flag')
            w = res['witness']
            if res['status'] == 'infeasible':
                req(w is None, 'infeasible with witness')
                rec[src] = {'status': 'infeasible'}
                continue
            q, c, kind = pose(w)
            req((q.sgn() >= 0) and ((Z(1) - q).sgn() >= 0), 'q outside [0,1]')
            ok = admissible(inst, q, c)
            req(ok, '%s %s: witness NOT admissible' % (name, src))
            rec[src] = {'status': 'feasible', 'q': repr(q), 'centre': [repr(c[0]), repr(c[1])], 'kind': kind,
                        'own_admissible': True}
        if name in CONTROLS:
            a, m = results['audit_run'], results['master_committed']
            rec['audit_equals_master'] = {'status': a['status'] == m['status'], 'witness': a['witness'] == m['witness'],
                                          'stats': a['stats'] == m['stats']}
            req(all(rec['audit_equals_master'].values()), '%s: audit rerun differs from committed' % name)
        out['cases'][name] = rec
        print(name, results['audit_run']['status'], rec.get('audit_run', {}).get('kind', ''), flush=True)
    with open(HERE / 'WITNESS_CHECK.json', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(out, indent=1) + '\n')
    print('WITNESS CHECK PASS')


if __name__ == '__main__':
    try:
        main()
    except CheckError as exc:
        print('WITNESS CHECK FAIL', exc)
        raise
