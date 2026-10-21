#!/usr/bin/env python3
"""xaudit-ext461-indep: aggregate the adversary's own full cover and compare,
row by row, with ext461-indep's full cover and the producer's published
per-row minima (comparison only; neither is evidence for the own cover).

Usage: xaggregate.py CERT PRODUCER_python.json WORKER_A WORKER_B OUT.json OWN_PART [OWN_PART ...]
"""
import hashlib
import json
import sys
from collections import Counter


def rows_of(paths, key):
    rows, dup = {}, 0
    for p in paths:
        for line in open(p):
            r = json.loads(line)
            if r['row'] in rows:
                dup += 1
            rows[r['row']] = r[key] if key else r
    return rows, dup


def main():
    cert_path, prod_path, wa, wb, out_path, *own = sys.argv[1:]
    raw = open(cert_path, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    c = json.loads(raw)
    n, gamma = len(c['entries']), c['minimum_units']
    thr = c['budget_units'] // 17 + 1          # least integer T with 17 T > M
    ownr, dup = rows_of(own, None)
    wrk, wdup = rows_of([wa, wb], 'min_units')
    prod = {r['row']: r['minimum_units'] for r in json.load(open(prod_path))['rows']}
    missing = [k for k in range(n) if k not in ownr]
    mins = {k: r['min'] for k, r in ownr.items()}
    wit_bad = [k for k, r in ownr.items()
               if not (r['witness_ok'] and r['argmin_direct'] == r['min'] and r['n_located'] == r['n_witness'])]
    sha_bad = [k for k, r in ownr.items() if r['sha'] != sha[:16]]
    gmin = min(mins.values())
    out = {
        'certificate_sha256': sha, 'rows_expected': n, 'own_rows': len(ownr), 'own_duplicates': dup,
        'own_missing': len(missing), 'own_missing_first': missing[:10],
        'own_rows_wrong_sha': len(sha_bad), 'own_witness_problems': wit_bad[:10],
        'own_witness_evaluations': sum(r['n_located'] for r in ownr.values()),
        'Gamma': gamma, 'least_integer_threshold_17T_gt_M': thr,
        'own_global_min': gmin, 'own_global_min_rows': sorted(k for k, v in mins.items() if v == gmin),
        'own_rows_below_Gamma': sorted(k for k, v in mins.items() if v < gamma),
        'own_second_min': min(v for v in mins.values() if v > gmin),
        'own_slabs_total': sum(r['slabs'] for r in ownr.values()),
        'own_cells_total': sum(r['cells'] for r in ownr.values()),
        'own_sweep_seconds_total': round(sum(r['sweep_s'] for r in ownr.values()), 1),
        'own_eq_producer': sum(1 for k, v in mins.items() if prod.get(k) == v),
        'own_ne_producer': sorted(k for k, v in mins.items() if prod.get(k) != v)[:20],
        'own_eq_worker': sum(1 for k, v in mins.items() if wrk.get(k) == v),
        'own_ne_worker': sorted(k for k, v in mins.items() if wrk.get(k) != v)[:20],
        'worker_rows': len(wrk), 'worker_duplicates': wdup,
        'worker_eq_producer': sum(1 for k, v in wrk.items() if prod.get(k) == v),
        'histogram_own_eq_producer': Counter(mins.values()) == Counter(prod.values()),
        'distinct_values': len(set(mins.values())),
        'part_sha256': {p.rsplit('/', 1)[-1]: hashlib.sha256(open(p, 'rb').read()).hexdigest() for p in own},
    }
    out['status'] = ('PASS_OWN_FULL_COVER' if not missing and dup == 0 and not wit_bad and not sha_bad
                     and len(ownr) == n and not out['own_rows_below_Gamma'] and gmin == gamma
                     else 'INCOMPLETE_OR_FAIL')
    open(out_path, 'w').write(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'part_sha256'}, indent=1))


if __name__ == '__main__':
    main()
