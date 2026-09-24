"""retro-check item 5: exact check of the claimed n = 28 HIT/REDISCOVERY with own code (own_exact_v1.py).

usage (from retro-check/): python check_hit_v1.py  -> writes hit_check_result_v1.json
"""
import hashlib
import json
import math
import os
from decimal import Decimal, getcontext
from fractions import Fraction as F

import own_exact_v1 as ox

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.join(HERE, '..', 'retro')
HIT = os.path.join(RETRO, 'exact', 'n28', 'n28_uniform_s2801_k11_slp_raw_exact.json')
REC = os.path.join(RETRO, 'runs', 'n28', 'uniform', 'retained', 'FROZEN', 'n28_uniform_s2801_k11_slp.json')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def dec(x, d=25):
    getcontext().prec = d + 5
    return str(Decimal(x.numerator) / Decimal(x.denominator))


def main():
    raw = json.load(open(HIT, encoding='utf-8'))
    r = ox.check(raw, 28)
    L = r['L']
    out = {'file': 'retro/exact/n28/n28_uniform_s2801_k11_slp_raw_exact.json', 'sha256': sha(HIT), 'n': r['n'],
           'L': str(L), 'L_decimal': dec(L), 'feasible': r['feasible'],
           'n_wall_violations': len(r['wall_violations']), 'n_conflicts': len(r['conflicts']),
           'min_wall': str(r['min_wall']), 'min_pair_gap': str(r['min_pair']), 'worst_pair': r['worst_pair']}
    if not r['feasible']:
        raise SystemExit('HIT file is NOT feasible: ' + json.dumps(out))
    out['cmp_3_plus_2sqrt2'] = ox.cmp_q2(L, F(3), F(2))
    # 3 + 2 sqrt 2 - L as a decimal (exact sign already decided); sqrt2 to 40 digits via integer isqrt
    s2 = F(math.isqrt(2 * 10 ** 80), 10 ** 40)
    out['approx_gap_to_3p2sqrt2'] = dec(3 + 2 * s2 - L, 12)
    pub = F('5.82444461667405')
    out['L_minus_published_truncation_5.82444461667405'] = dec(L - pub, 6)
    out['L_gt_5.82444461667406'] = L > F('5.82444461667406')
    out['rediscovery_float_rule'] = float(L) <= 5.82444461667405 + 1e-6
    # orientation census (float, descriptive only)
    sq = ox.parse(raw, 28)[1]
    angs = [math.degrees(math.atan2(float(s), float(c))) % 90.0 for (_, _, c, s) in sq]
    axis = sum(1 for a in angs if min(a, 90 - a) < 1e-9)
    tilted = sorted(round(a, 4) for a in angs if min(a, 90 - a) >= 1e-9)
    out['orientation_census_float'] = {'axis_parallel': axis, 'tilted_deg_mod90': tilted}
    # provenance: the retained float record -> exact file (retro's reconstruction recipe, re-derived here)
    rec = json.load(open(REC, encoding='utf-8'))
    cfg = rec.get('config_slp') or rec['config']
    out['retained_record_sha256'] = sha(REC)
    out['retained_float_L'] = cfg['L']
    out['exact_L_equals_limit_denominator_1e15_of_float_L'] = F(str(cfg['L'])).limit_denominator(10 ** 15) == L
    xs_match = all(F(str(a['x'])).limit_denominator(10 ** 15) == b[0] and F(str(a['y'])).limit_denominator(10 ** 15) == b[1]
                   for a, b in zip(cfg['squares'], sq))
    out['exact_centres_equal_limit_denominator_of_float_centres'] = xs_match
    out['verdict'] = ('HIT confirmed: exact admissible 28-square packing with L < 3 + 2 sqrt 2'
                      if r['feasible'] and out['cmp_3_plus_2sqrt2'] == 'less' else 'HIT NOT confirmed')
    with open(os.path.join(HERE, 'hit_check_result_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
