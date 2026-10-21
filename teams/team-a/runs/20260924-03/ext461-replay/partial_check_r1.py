#!/usr/bin/env python3
"""ext461-replay: own post-run checks of the INCOMPLETE r1 replay (stdlib only; runs NO EXT461 code).

The approved postflight (ext461-code/ext461_postflight.py) aborts when python.json is
missing, so it could not check anything for r1. This script performs, for r1, every
postflight check that does not need python.json / RESULT.json, and compares the fresh
outputs with the shipped release evidence field by field ('seconds' excluded and
required to differ; the JS 'ranges' split is reported, not compared).

Usage: /opt/homebrew/bin/python3 partial_check_r1.py RUN_DIR SHIPPED_REPO SOURCE_JS OUT.json
Exit 0 iff every check holds (this does NOT mean the replay is complete).
"""
import glob, hashlib, json, os, re, sys

sys.dont_write_bytecode = True
CERT_SHA = '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
RESULT_SHA = 'b145b1ebbb2d3a0dccba62ee7b5ed64403bf0542ce5e8ee87113977df917faa4'
SOURCE_SHA = '63e858e28c4dee40f5763a832e1cfdf1f1fce3a1e5c632d087525bf1ee20ed14'
N, REQ, BUDGET, A = 7853, 1000020517, 16998427356, '99853/100000'
SENTINELS = {2 ** 60, 2 ** 53 - 1}


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(p):
    with open(p) as f:
        return json.load(f)


def ih(h):
    return {int(k): int(v) for k, v in h.items()}


def main():
    run, repo, src_js, outp = sys.argv[1:5]
    ev, src = os.path.join(repo, 'evidence'), os.path.join(run, 'src')
    vo = os.path.join(run, 'out', 'verify')
    fails, info = [], {}

    def check(ok, msg):
        if not ok:
            fails.append(msg)

    # Step 04 status as observed.
    info['python_json_present'] = os.path.exists(os.path.join(vo, 'python.json'))
    info['verify_RESULT_present'] = os.path.exists(os.path.join(vo, 'RESULT.json'))
    prog = [(int(m.group(1)), float(m.group(2))) for m in
            re.finditer(r'REPLAY (\d+) of 7853 seconds ([0-9.]+)', open(os.path.join(vo, 'python.log')).read())]
    info['python_progress_last'] = prog[-1] if prog else None
    # C. JS engine (fresh).
    y = load(os.path.join(vo, 'secondary', 'RESULT.json'))
    for k, v in (('status', 'PASS_FULL_EXACT_BIGINT_REPLAY'), ('certificate_sha256', CERT_SHA), ('parent_side', A),
                 ('range', [0, N]), ('budget_units', BUDGET), ('escape_rows', []), ('minimum_units', REQ)):
        check(y.get(k) == v, 'secondary RESULT %s=%r' % (k, y.get(k)))
    ranges = y['ranges']
    check(ranges[0][0] == 0 and ranges[-1][1] == N and all(p[1] == q[0] for p, q in zip(ranges, ranges[1:])),
          'JS ranges not a contiguous partition')
    merged, slabs = {}, 0
    for lo, hi in ranges:
        d = load(os.path.join(vo, 'secondary', 'range-%d-%d.json' % (lo, hi)))
        for k, v in (('status', 'PASS_EXACT_MOVABLE_SUPPORT_SCAN'), ('certificate_sha256', CERT_SHA), ('parent_side', A),
                     ('measure', 'base'), ('range', [lo, hi]), ('atoms', 8988), ('thresholds', 2008),
                     ('budget_units', BUDGET), ('escape_rows', [])):
            check(d.get(k) == v, 'JS range %d-%d %s=%r' % (lo, hi, k, d.get(k)))
        h = ih(d['histogram'])
        check(sum(h.values()) == hi - lo, 'JS range histogram count')
        check(all(REQ <= m < 2 ** 53 and m not in SENTINELS for m in h), 'JS value out of range / sentinel')
        check(d['minimum_units'] == min(h), 'JS range minimum')
        for m, c in h.items():
            merged[m] = merged.get(m, 0) + c
        slabs += d['center_slabs']
        info['js_stderr_bytes_%d_%d' % (lo, hi)] = os.path.getsize(os.path.join(vo, 'secondary', 'range-%d-%d.stderr.txt' % (lo, hi)))
    check(merged == ih(y['histogram']) and slabs == y['center_slabs'], 'JS aggregation')
    check(min(merged) == REQ and merged[REQ] == 1, 'JS global minimum / multiplicity')
    check(17 * min(merged) - BUDGET == 1921433, 'JS counting surplus')
    info['js_distinct_values'] = len(merged)
    info['js_center_slabs'] = slabs
    info['js_seconds'] = y.get('seconds')
    # Comparison with shipped release-replay evidence.
    sy = load(os.path.join(ev, 'release-replay', 'secondary', 'RESULT.json'))
    sx = load(os.path.join(ev, 'release-replay', 'python.json'))
    cmp = {}
    for k in sorted(set(y) | set(sy)):
        if k in ('seconds', 'ranges'):
            continue
        a, b = (ih(y[k]), ih(sy[k])) if k == 'histogram' else (y.get(k), sy.get(k))
        cmp['secondary.' + k] = a == b
    cmp['fresh JS histogram == shipped PYTHON histogram'] = merged == ih(sx['histogram'])
    cmp['fresh JS minimum == shipped python minimum'] = min(merged) == sx['minimum_units']
    check(all(cmp.values()), 'fresh JS differs from shipped: %s' % [k for k, v in cmp.items() if not v])
    check(y.get('seconds') != sy.get('seconds'), 'JS run time equals shipped (not fresh?)')
    info['shipped_js_seconds'] = sy.get('seconds')
    info['js_ranges_fresh_vs_shipped'] = [ranges, sy.get('ranges')]
    # G. Secondary checker bytes: own reconstruction from pinned source + recipe.
    recipe = load(os.path.join(src, 'secondary-adaptation.json'))
    orig = open(src_js, 'rb').read()
    check(hashlib.sha256(orig).hexdigest() == SOURCE_SHA, 'source JS sha')
    parts, cur = [], 0
    for e in recipe['edits']:
        parts += [orig[cur:e['start']], e['replacement'].encode('utf-8')]
        cur = e['end']
    own = b''.join(parts + [orig[cur:]])
    check(hashlib.sha256(own).hexdigest() == RESULT_SHA, 'own reconstruction sha')
    check(open(os.path.join(src, '.cache', 'secondary_mixed_scan.js'), 'rb').read() == own, 'cached checker != own reconstruction')
    # H. Post-run integrity of the source copy.
    man = load(os.path.join(src, 'MANIFEST.json'))
    paths = {m['path'] for m in man['files']}
    for e in man['files']:
        b = open(os.path.join(src, e['path']), 'rb').read()
        check(len(b) == e['bytes'] and hashlib.sha256(b).hexdigest() == e['sha256'], 'post-run change: ' + e['path'])
    extra = []
    for d, ds, fs in os.walk(src):
        if d == src and '.git' in ds:
            ds.remove('.git')  # the copied clone's .git (as in the approved postflight); not release payload
        for n in fs:
            p = os.path.relpath(os.path.join(d, n), src)
            if p not in paths | {'MANIFEST.json', '.cache/secondary_mixed_scan.js'}:
                extra.append(p)
        extra += [os.path.relpath(os.path.join(d, n), src) for n in ds if n == '__pycache__']
    check(not extra, 'unexpected files in src: %s' % extra[:20])
    info['manifest_files_checked'] = len(man['files'])
    # I. Independent controls (fresh) vs shipped.
    c = load(os.path.join(run, 'out', 'controls.json'))
    sc = load(os.path.join(ev, 'average4-global-independent-controls.json'))
    check(c.get('status') == 'PASS_INDEPENDENT_EXACT_CONTROLS' and c.get('certificate_sha256') == CERT_SHA, 'controls status/sha')
    check(c['containment']['intervals'] == N and c['containment']['quadratic_inequalities'] == 4 * N, 'controls counts')
    check(c['boundary_samples']['minimum_sampled_charge'] >= REQ, 'controls sampled charge below minimum')
    for k in sorted(set(c) | set(sc)):
        if k != 'seconds':
            cmp['controls.' + k] = c.get(k) == sc.get(k)
    check(c.get('seconds') != sc.get('seconds'), 'controls run time equals shipped')
    check(all(v for k, v in cmp.items() if k.startswith('controls.')), 'controls differ from shipped')
    info['controls'] = {'quadratic_inequalities': c['containment']['quadratic_inequalities'],
                        'minimum_positive_quadratic_numerator': c['containment']['minimum_positive_quadratic_numerator'],
                        'total_centres': c['boundary_samples']['total_centres'],
                        'minimum_sampled_charge': c['boundary_samples']['minimum_sampled_charge'],
                        'seconds': c.get('seconds')}
    # Upper packing and schema audit.
    up = open(os.path.join(run, 'logs', '06-verify_upper.log')).read()
    ue = load(os.path.join(ev, 'upper-replay.json'))
    side = [ln.split(':', 1)[1].strip() for ln in up.splitlines() if ln.startswith('Exact container side:')]
    cmp['upper PASS line'] = 'PASS: 17 exact unit squares; 68 vertices contained; all 136 pairs separated.' in up
    cmp['upper side == shipped'] = side[:1] == [ue['side']]
    cmp['upper certificate sha == shipped'] = sha(os.path.join(src, 'upper-packing-certificate.json')) == ue['certificate_sha256']
    au = os.path.join(src, 'audits', 'average4-global-schema-independent-audit.json')
    cmp['schema audit bytes == shipped'] = sha(au) == sha(os.path.join(ev, 'average4-global-schema-independent-audit.json'))
    check(all(cmp.values()), 'comparison failures: %s' % [k for k, v in cmp.items() if not v])
    # J. Guard sidecars.
    side_runs = {}
    for p in sorted(glob.glob(os.path.join(run, 'logs', '*.log.run.json'))):
        s = load(p)
        side_runs[os.path.basename(p)] = {k: s[k] for k in ('returncode', 'timed_out', 'stray_processes_killed', 'sandbox', 'seconds', 'start_utc', 'end_utc')}
        check(s['returncode'] == 0 and not s['timed_out'] and not s['stray_processes_killed'] and s['sandbox'], 'guard run not clean: ' + p)
    info['guard_sidecars'] = side_runs
    info['step04_sidecar_present'] = os.path.exists(os.path.join(run, 'logs', '04-verify.log.run.json'))
    hashes = {}
    for rel in ('out/verify/secondary/RESULT.json', 'out/verify/secondary/range-0-7853.json', 'out/verify/python.log',
                'out/verify/secondary.log', 'out/controls.json', 'logs/04-verify.log', 'logs/06-verify_upper.log',
                'logs/07-schema_audit.log', 'src/audits/average4-global-schema-independent-audit.json',
                'src/.cache/secondary_mixed_scan.js'):
        p = os.path.join(run, rel)
        if os.path.exists(p):
            hashes[rel] = sha(p)
    rec = {'status': 'PARTIAL_CHECKS_PASS' if not fails else 'PARTIAL_CHECKS_FAIL',
           'replay_complete': info['python_json_present'] and info['verify_RESULT_present'],
           'fails': fails, 'comparisons': cmp, 'info': info, 'hashes': hashes}
    with open(outp, 'w') as f:
        json.dump(rec, f, indent=1)
        f.write('\n')
    print(rec['status'], 'replay_complete=%s' % rec['replay_complete'], 'comparisons=%d all_equal=%s' % (len(cmp), all(cmp.values())))
    for m in fails:
        print('  FAIL', m[:300])
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
