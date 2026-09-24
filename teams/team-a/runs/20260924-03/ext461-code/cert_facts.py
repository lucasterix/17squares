#!/usr/bin/env python3
"""ext461-code: own stdlib facts about the pinned EXT461 certificate that decide
which code branches of the external checkers are exercised.

Not a verifier of EXT461 and imports no external code. Exact (Fraction/int)
arithmetic only. Reads the certificate path given on the command line.

Replay:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-03/ext461-code/cert_facts.py \
    /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/repo/global-certificate.json
"""
from fractions import Fraction as F
import hashlib, json, re, sys

PIN = '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
RAT = re.compile(r'^-?[0-9]+(/[0-9]+)?$')


def main(path):
    raw = open(path, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == PIN, 'certificate hash differs from pin'
    c = json.loads(raw)
    out = {'certificate_sha256': sha, 'top_level_keys': sorted(c.keys())}
    L, A = F(c['L']), F(c['A'])
    D = c['coordinate_denominator']
    LD = L * D
    assert LD.denominator == 1
    LD = int(LD)
    out.update(L=str(L), A=str(A), L_over_A=str(L / A), coordinate_denominator=D, LD=LD,
               weight_denominator=c['weight_denominator'])
    # Entry format: every field must be a string "n" or "n/d" (the JS Fr parser
    # accepts only this; Python Fraction accepts more).
    fmt_ok = all(isinstance(z, str) and RAT.match(z) for row in c['entries'] for z in row)
    rows = [tuple(map(F, row)) for row in c['entries']]
    t0 = sum(1 for a, b, t, B in rows if t == 0)
    # t^2+2t-1>0  <=>  t > sqrt2-1  <=>  core angle > pi/4  <=>  C < S
    beyond = sum(1 for a, b, t, B in rows if t * t + 2 * t - 1 > 0)
    exact45 = sum(1 for a, b, t, B in rows if t * t + 2 * t - 1 == 0)
    contiguous = rows[0][0] == 0 and all(rows[i][1] == rows[i + 1][0] for i in range(len(rows) - 1))
    last_b = rows[-1][1]
    out.update(entries=len(rows), entry_strings_n_or_n_over_d=fmt_ok,
               rows_t_zero=t0, rows_core_angle_above_pi_over_4=beyond, rows_core_angle_exactly_pi_over_4=exact45,
               intervals_contiguous_from_0=contiguous,
               last_b=str(last_b), last_b_beyond_sqrt2_minus_1=(last_b * last_b + 2 * last_b - 1 > 0),
               max_t=str(max(r[2] for r in rows)), min_B=str(min(r[3] for r in rows)), max_B=str(max(r[3] for r in rows)),
               max_denominator_in_entries=max(z.denominator for r in rows for z in r))
    # Point/triple magnitudes (own expansion, D4 orbits about the container centre).
    pts, pw = [], []
    for x, y, w in c['point_orbits']:
        assert all(type(z) is int for z in (x, y, w)) and 0 <= x <= LD and 0 <= y <= LD and w >= 0
        oo = sorted({(a, b) for u, v in ((x, y), (y, x)) for a in (u, LD - u) for b in (v, LD - v)})
        pts += oo
        pw += [w] * len(oo)
    assert len(set(pts)) == len(pts)
    tw, ntr = [], 0
    for g in c['threshold_orbits']:
        assert type(g['weight']) is int and g['weight'] >= 0
        for tri in g['triples']:
            assert len(tri) == 3 and len(set(tri)) == 3 and all(type(i) is int and 0 <= i < len(pts) for i in tri)
            tw.append(g['weight'])
    budget = sum(pw) + sum(tw)
    absolute = sum(pw) + 5 * sum(tw)
    out.update(sites=len(pts), positive_sites=sum(1 for w in pw if w > 0), physical_triples=len(tw),
               max_point_weight=max(pw), max_triple_weight=max(tw),
               budget_units_recomputed=budget, budget_matches=(budget == c['budget_units']),
               absolute_signed_bound=absolute, absolute_bits=absolute.bit_length(),
               below_2_50=absolute < 2 ** 50, below_2_53=absolute < 2 ** 53,
               sentinel_2_60_plus_bound_below_2_63=(2 ** 60 + absolute < 2 ** 63),
               minimum_units=c['minimum_units'],
               counting_surplus=17 * c['minimum_units'] - c['budget_units'])
    # Strict core containment, own derivation (endpoint argument, NOT the release's
    # quadratic method). theta(u)=2 arctan u. On [a,b] the relative angle
    # delta(u)=theta(u)-theta(t) is monotone, so if |delta|<=pi/4 at both endpoints it
    # stays in [-pi/4,pi/4]; there cos d+|sin d| = sqrt2 sin(|d|+pi/4) increases in |d|,
    # so its maximum is at an endpoint. A concentric closed square of side B at relative
    # angle d lies in the interior of a square of side A iff B(|cos d|+|sin d|) < A.
    def trig(u):
        return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)
    min_margin, angle_ok, env_ok = None, True, True
    for a, b, t, B in rows:
        ct, st = trig(t)
        g = []
        for u in (a, b):
            cu, su = trig(u)
            cosd, sind = ct * cu + st * su, abs(cu * st - su * ct)
            angle_ok &= cosd > 0 and cosd >= sind
            g.append(cosd + sind)
        m = A - B * max(g)
        min_margin = m if min_margin is None else min(min_margin, m)
        # legal-centre half-width: A(c(u)+s(u))/2 is concave in theta on [0,pi/2), min at an endpoint
        r = A * min(sum(trig(a)), sum(trig(b))) / 2
        env_ok &= 0 < r < L / 2
    out.update(containment_angle_range_ok=angle_ok, containment_min_margin=str(min_margin),
               containment_strict=(min_margin > 0), centre_domain_nonempty=env_ok)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
