"""Exact decision for every retained record (CONSTRUCTION_RULES_v2 section 1), version exact_decide_v1.

usage: python exact_decide_v1.py [--pool N]
For every line of FROZEN/*.jsonl and NEAR_U/*.jsonl (including the NEGATIVE_CONTROL files):
  * the numeric original (all digits as recorded) is written to exact/records/<id>_numeric.json
    (separate file; the retention record itself is never modified);
  * NEAR_THRESHOLD records: one exact reconstruction with strict margins (uniform dilation, target
    1e-13) -> exact/records/<id>_dil_{exact,check}.json;
  * APPARENT_IMPROVEMENT records: two reconstructions, without dilation (is the float configuration
    itself an exact packing at its own side?) and with dilation; both go through the own exact
    check and the master verifier with and without --require-improvement.
With --pool N: also the N lowest cluster representatives of pool/pool_v1.json (dilated).
Writes exact/INDEX.json (one row per decision).  Record id = <source file stem>__L<line>.
"""
import json, os, sys, glob, hashlib
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exact_export_v1 as EX

NL = chr(10)


def write_json(p, obj):
    with open(p, 'w', encoding='utf-8', newline=NL) as f:
        json.dump(obj, f, indent=1)


def main():
    args = sys.argv[1:]
    npool = int(args[args.index('--pool') + 1]) if '--pool' in args else 0
    outdir = os.path.join(HERE, 'exact', 'records')
    os.makedirs(outdir, exist_ok=True)
    index = []
    target = F(1, 10 ** 13)
    srcs = sorted(glob.glob(os.path.join(HERE, 'FROZEN', '*.jsonl'))) + sorted(glob.glob(os.path.join(HERE, 'NEAR_U', '*.jsonl')))
    for sp in srcs:
        rel = os.path.relpath(sp, HERE).replace(os.sep, '/')
        stem = rel.replace('/', '__').replace('.jsonl', '')
        for k, line in enumerate(open(sp, encoding='utf-8').read().split(NL)):
            if not line.strip():
                continue
            rec = json.loads(line)
            rid = '%s__L%d' % (stem, k + 1)
            num = {'L': rec['L_str'], 'squares': rec['squares'], 'source': rel, 'source_line': k + 1,
                   'retention_class': rec['class'], 'kind': rec['kind'], 'float_residuals': [rec['min_wall_residual'], rec['min_pair_residual']]}
            npth = os.path.join(outdir, rid + '_numeric.json')
            if not os.path.exists(npth):
                write_json(npth, num)
            sha = hashlib.sha256(open(npth, 'rb').read()).hexdigest()
            variants = [('dil', True)] if rec['class'] == 'NEAR_THRESHOLD' else [('nodil', False), ('dil', True)]
            for tag, dil in variants:
                r = EX.export_one(num, os.path.relpath(npth, HERE).replace(os.sep, '/'), sha, os.path.join(outdir, rid + '_' + tag), target, dil)
                r.update({'record': rid, 'source': rel, 'line': k + 1, 'class': rec['class'], 'kind': rec['kind'], 'variant': tag,
                          'float_side': rec['L'], 'float_side_minus_Ufloat': rec['L_minus_Ufloat']})
                index.append(r)
                print(json.dumps({x: r[x] for x in ('record', 'variant', 'class', 'feasible_own', 'cmp_own', 'verifier_geometry', 'verifier_cmp', 'verifier_require_improvement_exit')}), flush=True)
    if npool:
        pool = json.load(open(os.path.join(HERE, 'pool', 'pool_v1.json')))
        pdir = os.path.join(HERE, 'exact', 'pool')
        os.makedirs(pdir, exist_ok=True)
        for i, c in enumerate(pool['clusters'][:npool]):
            rid = 'pool_v1_c%03d' % i
            num = {'L': c['config']['L'], 'squares': c['config']['squares'], 'source': 'pool/pool_v1.json', 'cluster_index': i,
                   'representative': c['representative'], 'float_residuals': [c['float_min_wall_residual'], c['float_min_pair_residual']]}
            npth = os.path.join(pdir, rid + '_numeric.json')
            write_json(npth, num)
            sha = hashlib.sha256(open(npth, 'rb').read()).hexdigest()
            r = EX.export_one(num, os.path.relpath(npth, HERE).replace(os.sep, '/'), sha, os.path.join(pdir, rid + '_dil'), target, True)
            r.update({'record': rid, 'source': 'pool/pool_v1.json', 'cluster_index': i, 'class': 'POOL', 'variant': 'dil', 'float_side': c['L'],
                      'dist_E1_posthoc': c['dist_E1_posthoc'], 'nearest_known': c['nearest_known']})
            index.append(r)
            print(json.dumps({x: r.get(x) for x in ('record', 'L', 'feasible_own', 'cmp_own', 'verifier_geometry', 'verifier_cmp', 'verifier_require_improvement_exit')}), flush=True)
    summary = {
        'tool': 'exact_decide_v1.py', 'tool_sha256': hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest(),
        'exporter_sha256': hashlib.sha256(open(os.path.join(HERE, 'exact_export_v1.py'), 'rb').read()).hexdigest(),
        'verifier_sha256': hashlib.sha256(open(os.path.join(HERE, 'inputs', 'verify_rational_packing.py'), 'rb').read()).hexdigest(),
        'n_decisions': len(index),
        'n_feasible_own': sum(1 for r in index if r['feasible_own']),
        'n_verifier_pass': sum(1 for r in index if r['verifier_geometry'] == 'PASS'),
        'n_verifier_less_than_U': sum(1 for r in index if r['verifier_cmp'] == 'less'),
        'n_own_less_than_U_and_feasible': sum(1 for r in index if r['feasible_own'] and r['cmp_own'] == 'less'),
        'n_require_improvement_exit0': sum(1 for r in index if r['verifier_require_improvement_exit'] == 0),
        'own_vs_verifier_disagreements': [r['record'] + ':' + r['variant'] for r in index if (r['feasible_own'] != (r['verifier_geometry'] == 'PASS')) or (r['verifier_cmp'] is not None and r['verifier_cmp'] != r['cmp_own'])],
        'decisions': index}
    write_json(os.path.join(HERE, 'exact', 'INDEX.json'), summary)
    print(json.dumps({k: v for k, v in summary.items() if k != 'decisions'}, indent=1))


if __name__ == '__main__':
    main()
