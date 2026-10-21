#!/usr/bin/env python3
"""Aggregate the ext461-indep full alternate cover (stdlib only).

Checks: every catalogue row 0..n-1 present exactly once; own exact minimum
>= Gamma (certificate minimum_units) in every row; argmin attained and
re-evaluated directly; every spot witness agrees; the frozen checker's
certificate hash prefix.  Then compares, FOR INFORMATION ONLY, with the
producer's per-row minima (evidence/release-replay/python.json).
Usage: aggregate.py CERT PRODUCER_PYTHON_JSON OUT.json PART.jsonl [PART.jsonl ...]
"""
import hashlib
import json
import sys
from collections import Counter


def main():
    cert_path, prod_path, out_path, *parts = sys.argv[1:]
    raw = open(cert_path, 'rb').read()
    c = json.loads(raw)
    sha = hashlib.sha256(raw).hexdigest()
    gamma = c['minimum_units']
    n = len(c['entries'])
    rows = {}
    dup = 0
    part_hashes = {}
    for p in parts:
        part_hashes[p.rsplit('/', 1)[-1]] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        for line in open(p):
            r = json.loads(line)
            if r['row'] in rows:
                dup += 1
            rows[r['row']] = r
    missing = [k for k in range(n) if k not in rows]
    bad_sha = [k for k, r in rows.items() if r['sha256'] != sha[:16]]
    below = [k for k, r in rows.items() if r['min_units'] < gamma]
    unverified = [k for k, r in rows.items() if not (r['argmin_verified'] and r['witness_agree']
                                                     and r['witness_fail_locate'] == 0)]
    prod = {r['row']: r['minimum_units'] for r in json.load(open(prod_path))['rows']}
    eq = sum(1 for k, r in rows.items() if r['min_units'] == prod.get(k))
    mine_gt = [k for k, r in rows.items() if k in prod and r['min_units'] > prod[k]]
    mine_lt = [k for k, r in rows.items() if k in prod and r['min_units'] < prod[k]]
    hist = Counter(r['min_units'] for r in rows.values())
    phist = Counter(prod.values())
    gmin = min(r['min_units'] for r in rows.values())
    out = {
        'certificate_sha256': sha,
        'rows_expected': n, 'rows_present': len(rows), 'duplicates': dup,
        'missing_rows': missing[:20], 'n_missing': len(missing),
        'rows_with_wrong_cert_hash': bad_sha[:20],
        'Gamma_units': gamma,
        'rows_below_Gamma': below[:20], 'n_rows_below_Gamma': len(below),
        'rows_witness_problem': unverified[:20], 'n_rows_witness_problem': len(unverified),
        'own_global_min_units': gmin,
        'own_global_min_rows': sorted(k for k, r in rows.items() if r['min_units'] == gmin),
        'witness_evaluations': sum(r['witnesses'] for r in rows.values()),
        'cells_queried_total': sum(r['cells_queried'] for r in rows.values()),
        'slabs_meeting_D_total': sum(r['slabs_meeting_D'] for r in rows.values()),
        'sweep_seconds_total': round(sum(r['sweep_seconds'] for r in rows.values()), 1),
        'own_histogram_distinct_values': len(hist),
        'compare_producer': {
            'rows_equal': eq, 'rows_own_greater': mine_gt[:20], 'n_own_greater': len(mine_gt),
            'rows_own_smaller': mine_lt[:20], 'n_own_smaller': len(mine_lt),
            'histograms_identical': hist == phist},
        'part_sha256': part_hashes,
        'status': ('PASS_FULL_INDEPENDENT_COVER' if not missing and not below and not unverified
                   and not bad_sha and dup == 0 and len(rows) == n else 'INCOMPLETE_OR_FAIL'),
    }
    open(out_path, 'w').write(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'part_sha256'}, indent=1))


if __name__ == '__main__':
    main()
