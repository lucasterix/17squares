#!/usr/bin/env python3
"""ext461-replay-2: compare the fresh r2 replay with r1's partial outputs and, per JS range,
across engines (own code, Python standard library only; executes NO EXT461 code; reads JSON/text).

Checks
  R1  r2 JS RESULT vs r1 JS RESULT: every field except seconds/ranges equal (histogram as int map).
  R2  r2 merged JS range files vs r1's single range file: histogram, minimum, center_slabs,
      atoms, thresholds, budget, escape_rows, measure equal.
  R3  r1 python.log progress: last 'REPLAY k of 7853' line; all rows 0..k-1 of the r2 Python engine
      satisfy minimum_units >= 1000020517 (they all must, as the r1 engine counted a row only after
      its need() test) and equal the shipped rows 0..k-1 field by field.
  R4  per-range cross-engine identity: for every JS range [lo,hi) of r2, r1 AND the shipped evidence,
      the histogram of r2 Python row minima over rows lo..hi-1 equals that JS range histogram, and
      likewise with the SHIPPED Python rows.
  R5  r2 Python rows equal the shipped Python rows (row, minimum_units, cells, slabs) for all 7853.
Usage: /opt/homebrew/bin/python3 -B compare_r1_r2.py R2_RUN R1_RUN SHIPPED_REPO OUT.json
Exit 0 iff all checks hold.
"""
import glob, json, os, re, sys

N, REQ = 7853, 1000020517


def load(p):
    with open(p) as f:
        return json.load(f)


def ih(h):
    return {int(k): int(v) for k, v in h.items()}


def hist(vals):
    h = {}
    for v in vals:
        h[v] = h.get(v, 0) + 1
    return h


def js_ranges(sd):
    out = []
    for p in glob.glob(os.path.join(sd, 'range-*.json')):
        d = load(p)
        out.append(d)
    return sorted(out, key=lambda d: d['range'][0])


def main():
    r2, r1, repo, outp = sys.argv[1:5]
    fails, info = [], {}

    def check(ok, msg):
        if not ok:
            fails.append(msg)

    v2, v1 = os.path.join(r2, 'out', 'verify'), os.path.join(r1, 'out', 'verify')
    rel = os.path.join(repo, 'evidence', 'release-replay')
    y2, y1 = load(os.path.join(v2, 'secondary', 'RESULT.json')), load(os.path.join(v1, 'secondary', 'RESULT.json'))
    # R1
    n_r1 = 0
    for k in sorted(set(y2) | set(y1)):
        if k in ('seconds', 'ranges'):
            continue
        a, b = (ih(y2[k]), ih(y1[k])) if k == 'histogram' else (y2.get(k), y1.get(k))
        check(a == b, 'R1 JS RESULT.%s r2=%r r1=%r' % (k, str(a)[:80], str(b)[:80]))
        n_r1 += 1
    info['R1_fields_compared'] = n_r1
    info['ranges'] = {'r2': y2['ranges'], 'r1': y1['ranges']}
    info['js_seconds'] = {'r2': y2.get('seconds'), 'r1': y1.get('seconds')}
    # R2
    g2, g1 = js_ranges(os.path.join(v2, 'secondary')), js_ranges(os.path.join(v1, 'secondary'))
    for name, g in (('r2', g2), ('r1', g1)):
        m, s = {}, 0
        for d in g:
            for kk, c in ih(d['histogram']).items():
                m[kk] = m.get(kk, 0) + c
            s += d['center_slabs']
        info['merged_' + name] = {'n_ranges': len(g), 'rows': sum(m.values()), 'min': min(m), 'slabs': s,
                                  'distinct': len(m)}
        if name == 'r2':
            m2 = m
        else:
            m1 = m
        for d in g:
            for kk, v in (('atoms', 8988), ('thresholds', 2008), ('budget_units', 16998427356),
                          ('escape_rows', []), ('measure', 'base'), ('status', 'PASS_EXACT_MOVABLE_SUPPORT_SCAN')):
                check(d.get(kk) == v, 'R2 %s range %s %s=%r' % (name, d['range'], kk, d.get(kk)))
    check(m2 == m1, 'R2 merged JS histograms r2 != r1')
    check(info['merged_r2']['slabs'] == info['merged_r1']['slabs'], 'R2 JS center_slabs r2 != r1')
    check(info['merged_r2']['min'] == info['merged_r1']['min'] == REQ, 'R2 JS minimum')
    # R3
    log1 = open(os.path.join(v1, 'python.log')).read()
    prog = [int(x) for x in re.findall(r'REPLAY (\d+) of 7853', log1)]
    k1 = max(prog) if prog else 0
    info['r1_python_rows_counted'] = k1
    x2 = load(os.path.join(v2, 'python.json'))
    xs = load(os.path.join(rel, 'python.json'))
    rows2, rowss = x2['rows'], xs['rows']
    check([r['row'] for r in rows2] == list(range(N)), 'R3/R5 r2 python rows not 0..7852')
    check(all(r['minimum_units'] >= REQ for r in rows2[:k1]), 'R3 r2 rows below r1 count fail need()')
    check(rows2[:k1] == rowss[:k1], 'R3 r2 rows 0..k1-1 differ from shipped')
    # R4
    min2 = [r['minimum_units'] for r in rows2]
    mins = [r['minimum_units'] for r in rowss]
    r4 = []
    shipped_js = js_ranges(os.path.join(rel, 'secondary'))
    for name, g in (('r2', g2), ('r1', g1), ('shipped', shipped_js)):
        for d in g:
            lo, hi = d['range']
            hj = ih(d['histogram'])
            ok2 = hist(min2[lo:hi]) == hj
            oks = hist(mins[lo:hi]) == hj
            check(ok2 and oks, 'R4 %s range %d-%d cross-engine histogram' % (name, lo, hi))
            r4.append([name, lo, hi, ok2, oks])
    info['R4_range_checks'] = r4
    # R5
    check(rows2 == rowss, 'R5 r2 python rows != shipped rows')
    info['R5_rows_equal'] = rows2 == rowss
    info['python_seconds'] = {'r2': x2.get('seconds'), 'shipped': xs.get('seconds')}
    info['rows_at_global_minimum'] = [r['row'] for r in rows2 if r['minimum_units'] == REQ]
    rec = {'status': 'R1R2_COMPARE_PASS' if not fails else 'R1R2_COMPARE_FAIL', 'fails': fails, 'info': info}
    with open(outp, 'w') as f:
        json.dump(rec, f, indent=1)
        f.write('\n')
    print(rec['status'], 'fails=%d r1_python_rows=%d' % (len(fails), k1))
    for m in fails:
        print('  FAIL', m[:300])
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
