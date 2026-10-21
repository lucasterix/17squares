#!/opt/homebrew/bin/python3
"""Task 5: Team B's rational packing at L = V and its relation to E1.

Input (immutable, read-only via git show):
  49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json
Checks, with the same exact geometry routine as e1_exact_verify.py (rational
constants are elements of K with exact signs):
  * c^2 + s^2 = 1 exactly for every square (Fractions);
  * containment in [0,V]^2 and all 136 pairs x 8 directed edge normals;
  * relation to E1: deviation of each centre from the dilation (V/U) a_i of the
    E1 centre (exact enclosure in K), and |sin(theta_B - theta_E1)|.
Replay: /opt/homebrew/bin/python3 teamb_V_relation.py   (writes teamb_V_summary.json)
Our own code only; Team B's checker is not imported or run.
"""
import hashlib
import json
import os
import subprocess
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e1_exact_verify as E  # noqa: E402  (our own verifier module)

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
REF = '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'


def main():
    raw = subprocess.run([GIT, '-C', E.ROOT, 'show', REF], check=True,
                         capture_output=True).stdout
    sha = hashlib.sha256(raw).hexdigest()
    dat = json.loads(raw)
    V = Fr(11689, 2500)
    fails = []
    ok = Fr(dat['L']) == V
    if not ok:
        fails.append('L != V')
    sqB = {}
    for i, e in enumerate(dat['squares']):
        x, y, c, s = (Fr(e[k]) for k in ('x', 'y', 'cos', 'sin'))
        if c * c + s * s != 1:
            fails.append('sq%d: c^2+s^2 != 1' % i)
        sqB[i] = (E.K.of(x), E.K.of(y), (E.K.of(c), E.K.of(s)))
    if len(sqB) != 17:
        fails.append('not 17 squares')
    orc, _ = E.make_oracle()
    gf, gres = E.geometry(orc, sqB, E.K.of(V), Fr(1, 2), verbose=False)
    fails += gf

    # relation to E1
    data = E.build_data()
    L, sq = data['L'], data['sq']
    lam = E.K.of(V) / L                       # V/U in K
    lam_lo, lam_hi = orc.enclose(lam)
    maxdev_dil = Fr(0)
    maxdev_raw = Fr(0)
    maxsin = Fr(0)
    for i in range(17):
        xE, yE, (cE, sE) = sq[i]
        xB, yB, (cB, sB) = sqB[i]
        for aB, aE in ((xB, xE), (yB, yE)):
            lo, hi = orc.enclose(aB - lam * aE)
            maxdev_dil = max(maxdev_dil, abs(lo), abs(hi))
            lo, hi = orc.enclose(aB - aE)
            maxdev_raw = max(maxdev_raw, abs(lo), abs(hi))
        lo, hi = orc.enclose(sB * cE - cB * sE)   # sin(theta_B - theta_E)
        maxsin = max(maxsin, abs(lo), abs(hi))
        sg, _, _ = orc.sign(cB * cE + sB * sE)     # cos of the difference > 0
        if sg != 1:
            fails.append('angle difference not acute for sq%d' % i)
    out = {
        'input': REF, 'sha256': sha,
        'L_equals_V': ok,
        'all_cos2_plus_sin2_eq_1': not any('c^2' in f for f in fails),
        'admissible_exact': not fails,
        'containment': gres['containment'],
        'contact_pairs': gres['pairs']['contact_pairs'],
        'min_strict_pair_gap_floor': gres['pairs']['min_strict_gap_lower_bound_floor'],
        'min_strict_pair_gap_pair': gres['pairs']['min_strict_gap_pair'],
        'V_over_U_enclosure': [E.floor_dec(lam_lo, 15), E.floor_dec(-lam_hi, 15).lstrip('-')],
        'max_centre_deviation_from_dilated_E1_upper': '%.3e' % float(maxdev_dil),
        'max_centre_deviation_from_undilated_E1_upper': '%.3e' % float(maxdev_raw),
        'max_abs_sin_angle_difference_upper': '%.3e' % float(maxsin),
        'failures': fails,
    }
    with open(os.path.join(HERE, 'teamb_V_summary.json'), 'w') as fh:
        json.dump(out, fh, indent=1)
    print('input sha256', sha)
    print('L == V:', ok, '| exact admissible:', not fails)
    print('containment: %d zeros, %d strict, min strict >= %s' % (
        gres['containment']['exact_zero'], gres['containment']['strict_positive'],
        gres['containment']['min_strict_lower_bound_floor']))
    print('contact pairs:', gres['pairs']['contact_pairs'])
    print('min strict pair gap >= %s at %s' % (gres['pairs']['min_strict_gap_lower_bound_floor'],
                                             gres['pairs']['min_strict_gap_pair']))
    print('max |centre_B - (V/U) centre_E1| <= %.3e ; max |centre_B - centre_E1| <= %.3e' % (
        float(maxdev_dil), float(maxdev_raw)))
    print('max |sin(theta_B - theta_E1)| <= %.3e' % float(maxsin))
    print('ALL CHECKS PASS' if not fails else 'FAILURES: %s' % fails)
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
