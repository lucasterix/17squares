#!/usr/bin/env python3
"""ext461-code postflight (our own code, stdlib only). Executes NO EXT461 code.

Re-checks the outputs of a fresh EXT461 replay without trusting verify.py's own
cross-checks: full row coverage 0..7852 exactly once, every row minimum at least
the certificate's minimum and below the sentinels, per-row slabs > 0, histogram
recomputation and identity between both engines, contiguous JS ranges with
empty escape rows, the counting surplus, the reconstructed JS bytes (own
reconstruction from source + recipe), post-run integrity of the source copy,
the controls output and the guard sidecars. Comparison with the release's
shipped evidence is INFORMATIONAL only.

Usage (full):
  /opt/homebrew/bin/python3 ext461_postflight.py --verify-out OUT --src SRC \
     --source-js JS --controls CONTROLS.json --logs LOGDIR \
     --shipped EVIDENCE_DIR --record RECORD.json
Usage (format self-test on shipped evidence only; not a replay):
  /opt/homebrew/bin/python3 ext461_postflight.py --verify-out EVIDENCE_DIR --evidence-only --record R.json
"""
import argparse, glob, hashlib, json, os, sys

CERT_SHA = '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
RESULT_SHA = 'b145b1ebbb2d3a0dccba62ee7b5ed64403bf0542ce5e8ee87113977df917faa4'
SOURCE_SHA = '63e858e28c4dee40f5763a832e1cfdf1f1fce3a1e5c632d087525bf1ee20ed14'
N, REQ, BUDGET, A = 7853, 1000020517, 16998427356, '99853/100000'
SENTINELS = {2 ** 60, 2 ** 53 - 1}
EXPECTED_RESULT = {'status': 'PASS_TWO_COMPLETE_EXACT_REPLAYS', 'strict_lower_bound': '461300/99853',
                   'certificate_sha256': CERT_SHA, 'intervals': N, 'minimum_charge_units': REQ,
                   'budget_units': BUDGET, 'counting_surplus_units': 1921433,
                   'minimum_containment_margin': '1/1000000000000', 'histograms_identical': True}


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def ihist(h):
    return {int(k): int(v) for k, v in h.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--verify-out', required=True)
    ap.add_argument('--record', required=True)
    ap.add_argument('--evidence-only', action='store_true')
    for k in ('src', 'source-js', 'controls', 'logs', 'shipped'):
        ap.add_argument('--' + k)
    a = ap.parse_args()
    fails, info, rec = [], {}, {}

    def check(ok, msg):
        if not ok:
            fails.append(msg)

    out = a.verify_out
    # A. Final verdict file of verify.py (absent in the shipped python/secondary-only layout is a failure).
    rp = os.path.join(out, 'RESULT.json')
    check(os.path.isfile(rp), 'RESULT.json missing')
    if os.path.isfile(rp):
        r = json.load(open(rp))
        check(r == EXPECTED_RESULT, 'RESULT.json differs from expected: %s' % {k: r.get(k) for k in r if r.get(k) != EXPECTED_RESULT.get(k)})
        rec['RESULT_sha256'] = sha(rp)
    # B. Python engine output.
    pp = os.path.join(out, 'python.json')
    x = json.load(open(pp))
    rec['python_json_sha256'] = sha(pp)
    for k, v in (('status', 'PASS_FULL_EXACT_PYTHON_REPLAY'), ('certificate_sha256', CERT_SHA), ('parent_side', A),
                 ('bound', '461300/99853'), ('intervals', N), ('budget_units', BUDGET),
                 ('strict_core_margin', '1/1000000000000')):
        check(x.get(k) == v, 'python.json %s=%r' % (k, x.get(k)))
    rows = x['rows']
    check([r['row'] for r in rows] == list(range(N)), 'python rows are not exactly 0..7852 in order')
    check(len({r['row'] for r in rows}) == N, 'python row duplicates')
    mins = [r['minimum_units'] for r in rows]
    check(all(type(m) is int and REQ <= m < 2 ** 53 and m not in SENTINELS for m in mins), 'python row minimum out of range')
    check(all(r['slabs'] > 0 and r['cells'] > 0 for r in rows), 'python row with zero slabs/cells')
    hx = {}
    for m in mins:
        hx[m] = hx.get(m, 0) + 1
    check(hx == ihist(x['histogram']), 'python histogram != recomputation from rows')
    check(x['minimum_units'] == min(mins) == REQ, 'python minimum')
    check(x['slabs'] == sum(r['slabs'] for r in rows) and x['cells'] == sum(r['cells'] for r in rows), 'python slab/cell sums')
    check(x['counting_surplus_units'] == 17 * min(mins) - BUDGET == 1921433, 'python counting surplus')
    # C. Secondary (JS) engine output.
    sd = os.path.join(out, 'secondary')
    y = json.load(open(os.path.join(sd, 'RESULT.json')))
    rec['secondary_RESULT_sha256'] = sha(os.path.join(sd, 'RESULT.json'))
    for k, v in (('status', 'PASS_FULL_EXACT_BIGINT_REPLAY'), ('certificate_sha256', CERT_SHA), ('parent_side', A),
                 ('range', [0, N]), ('budget_units', BUDGET), ('escape_rows', [])):
        check(y.get(k) == v, 'secondary RESULT %s=%r' % (k, y.get(k)))
    ranges = y['ranges']
    check(ranges[0][0] == 0 and ranges[-1][1] == N and all(p[1] == q[0] for p, q in zip(ranges, ranges[1:]))
          and all(lo < hi for lo, hi in ranges), 'JS ranges not a contiguous partition of [0,7853)')
    merged, slabs, gmin, stderr = {}, 0, None, {}
    for lo, hi in ranges:
        d = json.load(open(os.path.join(sd, 'range-%d-%d.json' % (lo, hi))))
        for k, v in (('status', 'PASS_EXACT_MOVABLE_SUPPORT_SCAN'), ('certificate_sha256', CERT_SHA), ('parent_side', A),
                     ('measure', 'base'), ('range', [lo, hi]), ('atoms', 8988), ('thresholds', 2008),
                     ('budget_units', BUDGET), ('escape_rows', [])):
            check(d.get(k) == v, 'JS range %d-%d %s=%r' % (lo, hi, k, d.get(k)))
        h = ihist(d['histogram'])
        check(sum(h.values()) == hi - lo, 'JS range %d-%d histogram count' % (lo, hi))
        check(all(REQ <= m < 2 ** 53 and m not in SENTINELS for m in h), 'JS range %d-%d value out of range' % (lo, hi))
        check(d['minimum_units'] == min(h), 'JS range %d-%d minimum' % (lo, hi))
        for m, c in h.items():
            merged[m] = merged.get(m, 0) + c
        slabs += d['center_slabs']
        gmin = d['minimum_units'] if gmin is None else min(gmin, d['minimum_units'])
        se = os.path.join(sd, 'range-%d-%d.stderr.txt' % (lo, hi))
        stderr['%d-%d' % (lo, hi)] = os.path.getsize(se) if os.path.exists(se) else None
    check(merged == ihist(y['histogram']), 'JS merged histogram != secondary RESULT histogram')
    check(slabs == y['center_slabs'] and gmin == y['minimum_units'], 'JS slab/minimum aggregation')
    info['js_stderr_bytes'] = stderr
    # D. Cross-engine identity.
    check(merged == hx, 'engine histograms differ')
    check(gmin == min(mins), 'engine minima differ')
    info['python_slabs'], info['js_center_slabs'] = x['slabs'], y['center_slabs']
    info['slab_difference'] = x['slabs'] - y['center_slabs']
    info['slab_difference_equals_2x7853'] = info['slab_difference'] == 2 * N
    info['distinct_row_minima'] = len(hx)
    rec['rows_at_global_minimum'] = [r['row'] for r in rows if r['minimum_units'] == REQ]
    if not a.evidence_only:
        # G. Secondary checker bytes: own reconstruction from pinned source + recipe in SRC.
        src = a.src
        recipe = json.load(open(os.path.join(src, 'secondary-adaptation.json')))
        orig = open(a.source_js, 'rb').read()
        check(hashlib.sha256(orig).hexdigest() == SOURCE_SHA, 'source JS sha')
        parts, cur = [], 0
        for e in recipe['edits']:
            parts += [orig[cur:e['start']], e['replacement'].encode('utf-8')]
            cur = e['end']
        own = b''.join(parts + [orig[cur:]])
        cache = os.path.join(src, '.cache', 'secondary_mixed_scan.js')
        check(hashlib.sha256(own).hexdigest() == RESULT_SHA, 'own reconstruction sha')
        check(open(cache, 'rb').read() == own, 'cached checker bytes differ from own reconstruction')
        # H. Post-run integrity of the source copy.
        man = json.load(open(os.path.join(src, 'MANIFEST.json')))
        for e in man['files']:
            b = open(os.path.join(src, e['path']), 'rb').read()
            check(len(b) == e['bytes'] and hashlib.sha256(b).hexdigest() == e['sha256'], 'post-run change: ' + e['path'])
        extra = []
        for d, ds, fs in os.walk(src):
            if '.git' in ds:
                ds.remove('.git')
            for n in fs:
                p = os.path.relpath(os.path.join(d, n), src)
                if p not in {m['path'] for m in man['files']} | {'MANIFEST.json', '.cache/secondary_mixed_scan.js'}:
                    extra.append(p)
        check(not extra, 'unexpected files written into src: %s' % extra[:20])
        # I. Independent controls output.
        if a.controls:
            c = json.load(open(a.controls))
            rec['controls_sha256'] = sha(a.controls)
            check(c.get('status') == 'PASS_INDEPENDENT_EXACT_CONTROLS' and c.get('certificate_sha256') == CERT_SHA, 'controls status/sha')
            check(c['containment']['intervals'] == N and c['containment']['quadratic_inequalities'] == 4 * N, 'controls containment counts')
            check(c['boundary_samples']['minimum_sampled_charge'] >= REQ, 'controls sampled charge below minimum')
            info['controls_total_centres'] = c['boundary_samples']['total_centres']
        # J. Guard sidecars.
        if a.logs:
            side = {}
            for p in sorted(glob.glob(os.path.join(a.logs, '*.log.run.json'))):
                s = json.load(open(p))
                side[os.path.basename(p)] = {k: s[k] for k in ('returncode', 'timed_out', 'stray_processes_killed', 'sandbox', 'seconds')}
                check(s['returncode'] == 0 and not s['timed_out'] and not s['stray_processes_killed'], 'guard run not clean: ' + p)
            rec['guard_runs'] = side
    # F. Informational comparison with the release's shipped evidence.
    if a.shipped:
        sx = json.load(open(os.path.join(a.shipped, 'python.json')))
        sy = json.load(open(os.path.join(a.shipped, 'secondary', 'RESULT.json')))
        info['shipped_python_histogram_equal'] = ihist(sx['histogram']) == hx
        info['shipped_js_histogram_equal'] = ihist(sy['histogram']) == merged
        info['shipped_slabs_cells_equal'] = (sx['slabs'], sx['cells'], sy['center_slabs']) == (x['slabs'], x['cells'], y['center_slabs'])
        info['shipped_row_minima_equal'] = [r['minimum_units'] for r in sx['rows']] == mins
        # Freshness indicator: a copied shipped output would carry the shipped run times.
        info['python_seconds'], info['js_seconds'] = x.get('seconds'), y.get('seconds')
        fresh = x.get('seconds') != sx.get('seconds') and y.get('seconds') != sy.get('seconds')
        info['run_times_differ_from_shipped'] = fresh
        if not a.evidence_only:
            check(fresh, 'output run times equal the shipped evidence (not a fresh replay?)')
    rec['informational'] = info
    rec['fails'] = fails
    rec['status'] = 'POSTFLIGHT PASS' if not fails else 'POSTFLIGHT FAIL'
    with open(a.record, 'w') as f:
        json.dump(rec, f, indent=1)
        f.write('\n')
    print(rec['status'])
    for m in fails:
        print('  FAIL: ' + m)
    print(json.dumps(info))
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
