# verify_a.py -- PATH A command-line verifier with exit codes (S8, own code).
# Data: Kleddamag v1.1.0 certificate (MIT, Copyright (c) 2026 Kleddamag and contributors).
# exit 0: all requested checks pass; exit 3: certificate rejected (reason printed); exit 4: internal error.
#   --static-only : parse, budget == budget_units, D4 closure, winning-set intersections, interval chain,
#                   strict cores, envelope, 17*minimum_units > budget_units
#   --intervals i,j,..: additionally sweep these intervals and require min >= minimum_units
import sys, os, json, argparse
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cert_a import load, expand_sites, parse_rules, budget_and_d4, interval_rows, CertError


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cert', required=True)
    ap.add_argument('--static-only', action='store_true')
    ap.add_argument('--intervals', default=None)
    a = ap.parse_args()
    try:
        cert, sha = load(a.cert)
        for key in ('L', 'A', 'coordinate_denominator', 'point_orbits', 'threshold_orbits', 'budget_units',
                    'minimum_units', 'entries'):
            if key not in cert:
                raise CertError('missing key ' + key)
        S = expand_sites(cert)
        images = parse_rules(cert, S)
        bud = budget_and_d4(cert, S, images)
        if bud['M'] != cert['budget_units']:
            raise CertError('budget mismatch: recomputed %d != declared %d' % (bud['M'], cert['budget_units']))
        rows = interval_rows(cert)
        if not 17 * cert['minimum_units'] > bud['M']:
            raise CertError('17*minimum_units <= budget')
        res = dict(status='STATIC_PASS', sha=sha, M=bud['M'], intervals=len(rows))
        if a.intervals:
            from engine_a import Engine, envelope_poly
            eng = Engine(S, images)
            L = Fr(cert['L'])
            mins = {}
            for k in [int(v) for v in a.intervals.split(',')]:
                row = rows[k]
                m, info = eng.min_over_polys(row['t'], row['B'], [envelope_poly(row['r'], L)])
                mins[k] = m[0]
                if m[0] < cert['minimum_units']:
                    raise CertError('interval %d minimum %d < declared %d' % (k, m[0], cert['minimum_units']))
            res['interval_minima'] = mins
        print(json.dumps(res))
        sys.exit(0)
    except CertError as e:
        print(json.dumps(dict(status='REJECTED', reason=str(e))))
        sys.exit(3)
    except SystemExit:
        raise
    except Exception as e:  # malformed input that breaks parsing counts as rejection too, but flagged
        print(json.dumps(dict(status='REJECTED_EXCEPTION', reason=repr(e)[:300])))
        sys.exit(4)


if __name__ == '__main__':
    main()
