"""cons-infl: exact decisions, version 2 (RAW mode for GR runner records).
For every retained GR-runner record (FROZEN/*.jsonl, NEAR_U/*.jsonl entries that carry "raw_container1") and for the
representatives of a pool built from raw GR runner records (--pool-raw POOL.json, representative file+line), the
numeric original (the runner's raw_container1 block, all digits) is written unchanged to exact/<id>_numeric_raw.json
and reconstructed with tools/exact_export_v2.py --raw (exact reduction of each orientation modulo pi/2), then the
master verifier is run (with --require-improvement for FROZEN items or own comparison 'less').  Post-hoc SLP records
(no raw_container1; small angles) are decided by exact_decide_v1.py and are not repeated here.
Decisions are appended to exact/INDEX_v2.json (exact/INDEX.json of v1 is left unchanged).
Usage: python tools/exact_decide_v2.py [--retained] [--pool-raw POOL.json --pool-top K --pool-label LABEL]
"""
import glob, hashlib, json, os, subprocess, sys

D = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def run(cmd):
    r = subprocess.run(cmd, cwd=D, capture_output=True, text=True)
    return r.returncode, r.stdout


def decide(item_id, rec, cls, src):
    ex = os.path.join('exact', item_id)
    num = ex + '_numeric_raw.json'
    with open(os.path.join(D, num), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'id': item_id, 'class': cls, 'source': src, 'raw_container1': rec['raw_container1']}, f, indent=1); f.write('\n')
    rc, o = run([sys.executable, 'tools/exact_export_v2.py', num, ex, '--raw'])
    own = json.loads(o.strip().splitlines()[-1])
    rc1, o1 = run([sys.executable, 'inputs/verify_rational_packing.py', ex + '_exact.json'])
    v1 = json.loads(o1)
    with open(os.path.join(D, ex + '_verify.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(o1)
    out = {'id': item_id, 'class': cls, 'source': src, 'numeric_raw': num, 'exact': ex + '_exact.json', 'meta': ex + '_exact.meta.json',
           'own_check': own, 'master_geometry': v1.get('geometry'), 'master_exit': rc1, 'master_comparison': v1.get('comparison_to_reference_U'),
           'L_exact': v1.get('L'), 'exact_sha256': hashlib.sha256(open(os.path.join(D, ex + '_exact.json'), 'rb').read()).hexdigest()}
    if cls == 'FROZEN' or own.get('cmpU') == 'less':
        rc2, o2 = run([sys.executable, 'inputs/verify_rational_packing.py', ex + '_exact.json', '--require-improvement'])
        with open(os.path.join(D, ex + '_verify_require_improvement.json'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(o2)
        out['require_improvement_exit'] = rc2
    return out


def main():
    a = sys.argv[1:]
    idx_path = os.path.join(D, 'exact', 'INDEX_v2.json')
    index = json.load(open(idx_path, encoding='utf-8')) if os.path.exists(idx_path) else {'tool': 'tools/exact_decide_v2.py', 'decisions': []}
    done = {d['id'] for d in index['decisions']}
    new = []
    if '--retained' in a:
        for cls in ('FROZEN', 'NEAR_U'):
            for p in sorted(glob.glob(os.path.join(D, cls, '*.jsonl'))):
                base = os.path.basename(p)[:-6]
                for k, l in enumerate(open(p, encoding='utf-8')):
                    if not l.strip():
                        continue
                    r = json.loads(l)
                    if 'raw_container1' not in r:
                        continue
                    iid = ('RAW_%s_%s_%04d' % (cls, base, k))[:120]
                    if iid in done:
                        continue
                    new.append(decide(iid, r, cls, {'file': os.path.relpath(p, D).replace('\\', '/'), 'line': k + 1, 'where': r.get('where'), 'L_float': r.get('L_raw')}))
    if '--pool-raw' in a:
        pp = a[a.index('--pool-raw') + 1]
        pool = json.load(open(pp, encoding='utf-8'))
        top = int(a[a.index('--pool-top') + 1]) if '--pool-top' in a else 10
        lab = a[a.index('--pool-label') + 1] if '--pool-label' in a else 'poolraw'
        for c in pool['clusters'][:top]:
            iid = 'RAW_%s_c%03d' % (lab, c['cluster'])
            if iid in done:
                continue
            f, line = c['representative']['file'], c['representative']['line']
            r = json.loads(open(os.path.join(D, f), encoding='utf-8').read().split('\n')[line - 1])
            new.append(decide(iid, r, 'POOL_REP_RAW', {'pool': pp, 'cluster': c['cluster'], 'file': f, 'line': line, 'L_float': c['L']}))
    index['decisions'] += new
    index['summary'] = {'n': len(index['decisions']), 'master_PASS': sum(1 for d in index['decisions'] if d['master_geometry'] == 'PASS'),
                        'own_PASS': sum(1 for d in index['decisions'] if d['own_check'].get('geometry') == 'PASS'),
                        'comparison_counts': {c: sum(1 for d in index['decisions'] if d['master_comparison'] == c) for c in ('less', 'equal', 'greater')},
                        'own_vs_master_comparison_agree': all(d['own_check'].get('cmpU') == d['master_comparison'] for d in index['decisions']),
                        'max_dilation_k_minus_1': max((d['own_check'].get('k-1', 0) for d in index['decisions']), default=None)}
    with open(idx_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(index, f, indent=1); f.write('\n')
    for d in new:
        print(d['id'], d['master_geometry'], d['master_comparison'], d['own_check'].get('geometry'), d['own_check'].get('cmpU'), '%.3g' % d['own_check'].get('k-1'), (d['L_exact'] or '')[:30])
    print(json.dumps(index['summary']))


if __name__ == '__main__':
    main()
