#!/usr/bin/env python3
"""ext461-replay: field-by-field comparison of a FRESH EXT461 replay with the shipped
release evidence (own code, Python standard library only; executes NO EXT461 code).

It reads only JSON/text outputs. Every field is compared exactly except wall-clock
fields ('seconds'), which are expected to DIFFER (freshness indicator), and the JS
per-range split (the fresh run uses --jobs 1 -> one range; the release used 4 ranges),
for which the merged histogram / slab sum / minimum are compared instead.

Usage:
  /opt/homebrew/bin/python3 compare_ext461.py RUN_DIR SHIPPED_REPO OUT_SUMMARY.json
Exit 0 iff every compared field is equal and every freshness indicator differs.
"""
import glob, hashlib, json, os, sys

sys.dont_write_bytecode = True


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(p):
    with open(p) as f:
        return json.load(f)


def ih(h):
    return {int(k): int(v) for k, v in h.items()}


def main():
    run, repo, outp = sys.argv[1:4]
    ev = os.path.join(repo, 'evidence')
    rel = os.path.join(ev, 'release-replay')
    vo = os.path.join(run, 'out', 'verify')
    eq, diff, fresh = [], [], {}

    def cmpf(label, a, b):
        (eq if a == b else diff).append(label if a == b else '%s: fresh=%r shipped=%r' % (label, a, b))

    # 1. verify.py RESULT.json (no seconds field): whole-object equality and byte equality.
    fr, sr = load(os.path.join(vo, 'RESULT.json')), load(os.path.join(rel, 'RESULT.json'))
    for k in sorted(set(fr) | set(sr)):
        cmpf('RESULT.' + k, fr.get(k), sr.get(k))
    cmpf('RESULT.json bytes (sha256)', sha(os.path.join(vo, 'RESULT.json')), sha(os.path.join(rel, 'RESULT.json')))
    # 2. Python engine.
    fp, sp = load(os.path.join(vo, 'python.json')), load(os.path.join(rel, 'python.json'))
    for k in sorted(set(fp) | set(sp)):
        if k == 'seconds':
            fresh['python.seconds'] = (fp.get(k), sp.get(k))
        elif k == 'histogram':
            cmpf('python.histogram', ih(fp[k]), ih(sp[k]))
        else:
            cmpf('python.' + k, fp.get(k), sp.get(k))
    # 3. JS engine (merged over ranges).
    fs, ss = load(os.path.join(vo, 'secondary', 'RESULT.json')), load(os.path.join(rel, 'secondary', 'RESULT.json'))
    for k in sorted(set(fs) | set(ss)):
        if k == 'seconds':
            fresh['secondary.seconds'] = (fs.get(k), ss.get(k))
        elif k == 'ranges':
            fresh['secondary.ranges (split differs by --jobs; not compared)'] = (fs.get(k), ss.get(k))
        elif k == 'histogram':
            cmpf('secondary.histogram', ih(fs[k]), ih(ss[k]))
        else:
            cmpf('secondary.' + k, fs.get(k), ss.get(k))
    rng = []
    for p in sorted(glob.glob(os.path.join(vo, 'secondary', 'range-*.json'))):
        d = load(p)
        rng.append({'file': os.path.basename(p), 'range': d['range'], 'minimum_units': d['minimum_units'],
                    'center_slabs': d['center_slabs'], 'distinct_values': len(d['histogram']),
                    'stderr_bytes': os.path.getsize(p[:-5] + '.stderr.txt') if os.path.exists(p[:-5] + '.stderr.txt') else None})
    # 4. Cross-engine (fresh): python vs JS histogram identity.
    cmpf('fresh python.histogram == fresh secondary.histogram', ih(fp['histogram']), ih(fs['histogram']))
    # 5. Independent controls.
    fc = load(os.path.join(run, 'out', 'controls.json'))
    sc = load(os.path.join(ev, 'average4-global-independent-controls.json'))
    for k in sorted(set(fc) | set(sc)):
        if k == 'seconds':
            fresh['controls.seconds'] = (fc.get(k), sc.get(k))
        else:
            cmpf('controls.' + k, fc.get(k), sc.get(k))
    # 6. verify_upper stdout vs evidence/upper-replay.json, schema audit output.
    up_log = open(os.path.join(run, 'logs', '06-verify_upper.log')).read()
    up_ev = load(os.path.join(ev, 'upper-replay.json'))
    # verify_upper.py prints text (not JSON): compare the PASS line and the exact side.
    cmpf('upper PASS line present',
         'PASS: 17 exact unit squares; 68 vertices contained; all 136 pairs separated.' in up_log, True)
    side = [ln.split(':', 1)[1].strip() for ln in up_log.splitlines() if ln.startswith('Exact container side:')]
    cmpf('upper.side', side[:1], [up_ev.get('side')])
    cmpf('upper certificate sha256', sha(os.path.join(run, 'src', 'upper-packing-certificate.json')), up_ev.get('certificate_sha256'))
    au_f = os.path.join(run, 'src', 'audits', 'average4-global-schema-independent-audit.json')
    cmpf('schema audit bytes', sha(au_f), sha(os.path.join(ev, 'average4-global-schema-independent-audit.json')))
    # 7. Key numbers (from fresh outputs).
    rows = fp['rows']
    mins = [r['minimum_units'] for r in rows]
    gmin = min(mins)
    key = {
        'bound': fr['strict_lower_bound'], 'intervals': fr['intervals'], 'minimum_charge_units': gmin,
        'rows_at_minimum': [r['row'] for r in rows if r['minimum_units'] == gmin],
        'budget_units': fr['budget_units'], 'counting_surplus_units': 17 * gmin - fr['budget_units'],
        'minimum_containment_margin': fr['minimum_containment_margin'],
        'distinct_row_minima': len(set(mins)), 'histogram_top5_smallest': sorted(ih(fp['histogram']).items())[:5],
        'python_slabs': fp['slabs'], 'python_cells': fp['cells'], 'js_center_slabs': fs['center_slabs'],
        'controls_min_quadratic_numerator': fc['containment']['minimum_positive_quadratic_numerator'],
        'controls_total_centres': fc['boundary_samples']['total_centres'],
        'controls_minimum_sampled_charge': fc['boundary_samples']['minimum_sampled_charge'],
        'upper_side_fresh': side[0] if side else None,
    }
    fresh_ok = all(a != b for k, (a, b) in fresh.items() if k.endswith('seconds'))
    summary = {'status': 'COMPARE_EQUAL' if not diff and fresh_ok else 'COMPARE_DIFF',
               'equal_fields': len(eq), 'differences': diff, 'freshness': fresh,
               'freshness_all_seconds_differ': fresh_ok, 'js_ranges': rng, 'key_numbers': key,
               'hashes': {n: sha(os.path.join(vo, n)) for n in ('RESULT.json', 'python.json', 'secondary/RESULT.json')}
               | {'controls.json': sha(os.path.join(run, 'out', 'controls.json'))},
               'equal_field_labels': eq}
    with open(outp, 'w') as f:
        json.dump(summary, f, indent=1)
        f.write('\n')
    print(summary['status'], 'equal_fields=%d differences=%d fresh=%s' % (len(eq), len(diff), fresh_ok))
    for d in diff:
        print('  DIFF', d[:300])
    sys.exit(0 if summary['status'] == 'COMPARE_EQUAL' else 1)


if __name__ == '__main__':
    main()
