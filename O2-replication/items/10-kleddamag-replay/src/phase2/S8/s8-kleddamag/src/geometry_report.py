# geometry_report.py -- deliverables (1)+(2) summary: budget and exact interval geometry (own code, S8).
# Data: Kleddamag v1.1.0 certificate (MIT, Copyright (c) 2026 Kleddamag and contributors).
import sys, os, json, math
from fractions import Fraction as Fr
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cert_a import load, expand_sites, parse_rules, budget_and_d4, interval_rows, trig, CERT_SHA
import pathb

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    cert, sha = load(os.path.join(HERE, 'data', 'certificate.json'), CERT_SHA)
    S = expand_sites(cert)
    images = parse_rules(cert, S)
    bud = budget_and_d4(cert, S, images)
    # budget split by rule type
    split = Counter()
    kinds = Counter()
    for rec in images:
        oi, sites, kind, coeff, k, winsets, w = rec
        if kind == 'win':
            key = 'win%d_masks%d' % (len(sites), len(winsets))
            b = 1
        else:
            key = 'thr_n%d_k%d_c%s' % (len(sites), k, ''.join(map(str, coeff)))
            b = sum(coeff) // k
        split[key] += w * b
        kinds[key] += 1
    P = pathb.parse(cert)
    pathb.static_checks(cert, P)
    rows = interval_rows(cert)
    L = Fr(cert['L']); A = Fr(cert['A'])
    margins = [r['margin'] for r in rows]
    half_width_deg = []
    for r in rows:
        ta = 2 * math.atan(float(r['a'])); tb = 2 * math.atan(float(r['b'])); tt = 2 * math.atan(float(r['t']))
        half_width_deg.append(math.degrees(max(tt - ta, tb - tt)))
    b_last = rows[-1]['b']
    rep = dict(
        certificate_sha256=sha, L=str(L), A=str(A), target=str(L / A),
        n_sites=len(S['pts']), n_point_orbits=len(cert['point_orbits']), point_weights_sum=sum(S['pw']),
        budget=bud, budget_units_declared=cert['budget_units'], M_equals_declared=(bud['M'] == cert['budget_units']),
        M_pathB=P['budget'], budget_by_rule_type=dict(split), images_by_rule_type=dict(kinds),
        n_intervals=len(rows), chain_start=str(rows[0]['a']), chain_end=str(b_last),
        chain_end_minus_sqrt2m1=float(b_last) - (math.sqrt(2) - 1),
        chain_end_exact_test='b^2+2b-1 = %s > 0' % str(b_last * b_last + 2 * b_last - 1),
        all_t_midpoint=all(r['t_is_mid'] for r in rows), all_B_equal_formula=all(r['B_is_formula'] for r in rows),
        min_margin=str(min(margins)), max_margin=str(max(margins)),
        max_half_width_deg=max(half_width_deg), min_half_width_deg=min(half_width_deg),
        r_min=str(min(r['r'] for r in rows)), r_max=str(max(r['r'] for r in rows)),
        B_min=float(min(r['B'] for r in rows)), B_max=float(max(r['B'] for r in rows)),
    )
    json.dump(rep, open(os.path.join(HERE, 'out', 'geometry_budget_report.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1)[:4000])


if __name__ == '__main__':
    main()
