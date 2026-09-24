"""cons-infl: exact decision for every retained record (FROZEN/*.jsonl, NEAR_U/*.jsonl) and for listed pool
representatives.  For each item:
  1. the numeric original configuration is written unchanged to exact/<id>_numeric.json (all digits as produced);
  2. tools/exact_export_v1.py builds the SEPARATE exact rational reconstruction exact/<id>_exact.json
     (rational half-angle, rational centres, exact dilation) with its own exact check and own Sturm comparison;
  3. the master verifier inputs/verify_rational_packing.py is run on it (always), and with --require-improvement
     when the item is FROZEN or the own comparison says 'less'.
  exact/INDEX.json lists every decision.  No tolerance; floats never decide.
Usage: python tools/exact_decide_v1.py [--pool POOL.json --pool-top K --pool-label LABEL] [--retained]
"""
import glob, hashlib, json, os, subprocess, sys

D = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def run(cmd):
    r = subprocess.run(cmd, cwd=D, capture_output=True, text=True)
    return r.returncode, r.stdout


def decide(item_id, cfg, cls, src):
    ex = os.path.join('exact', item_id)
    num = ex + '_numeric.json'
    with open(os.path.join(D, num), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'id': item_id, 'class': cls, 'source': src, 'L': cfg['L'], 'squares': cfg['squares']}, f, indent=1); f.write('\n')
    rc, o = run([sys.executable, 'tools/exact_export_v1.py', num, ex])
    own = json.loads(o.strip().splitlines()[-1])
    rc1, o1 = run([sys.executable, 'inputs/verify_rational_packing.py', ex + '_exact.json'])
    v1 = json.loads(o1)
    with open(os.path.join(D, ex + '_verify.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(o1)
    rec = {'id': item_id, 'class': cls, 'source': src, 'numeric': num, 'exact': ex + '_exact.json', 'meta': ex + '_exact.meta.json',
           'own_check': own, 'master_geometry': v1.get('geometry'), 'master_exit': rc1, 'master_comparison': v1.get('comparison_to_reference_U'),
           'L_exact': v1.get('L'), 'exact_sha256': hashlib.sha256(open(os.path.join(D, ex + '_exact.json'), 'rb').read()).hexdigest()}
    if cls == 'FROZEN' or own.get('cmpU') == 'less':
        rc2, o2 = run([sys.executable, 'inputs/verify_rational_packing.py', ex + '_exact.json', '--require-improvement'])
        with open(os.path.join(D, ex + '_verify_require_improvement.json'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(o2)
        rec['require_improvement_exit'] = rc2
    return rec


def main():
    a = sys.argv[1:]
    os.makedirs(os.path.join(D, 'exact'), exist_ok=True)
    idx_path = os.path.join(D, 'exact', 'INDEX.json')
    index = json.load(open(idx_path, encoding='utf-8')) if os.path.exists(idx_path) else {'tool': 'tools/exact_decide_v1.py', 'decisions': []}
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
                    cfg = r.get('config_unit_repaired') or r.get('config')
                    iid = ('%s_%s_%04d' % (cls, base, k))[:120]
                    if iid in done:
                        continue
                    new.append(decide(iid, cfg, cls, {'file': os.path.relpath(p, D).replace('\\', '/'), 'line': k + 1, 'where': r.get('where'), 'L_float': r.get('L_raw', r.get('L_slp'))}))
    if '--pool' in a:
        pool = json.load(open(a[a.index('--pool') + 1], encoding='utf-8'))
        top = int(a[a.index('--pool-top') + 1]) if '--pool-top' in a else 10
        lab = a[a.index('--pool-label') + 1] if '--pool-label' in a else 'pool'
        for c in pool['clusters'][:top]:
            iid = '%s_c%03d' % (lab, c['cluster'])
            if iid in done:
                continue
            new.append(decide(iid, c['config'], 'POOL_REP', {'pool': a[a.index('--pool') + 1], 'cluster': c['cluster'], 'L_float': c['L'], 'nearest_ref': c['nearest_ref']}))
    index['decisions'] += new
    index['summary'] = {'n': len(index['decisions']), 'master_PASS': sum(1 for d in index['decisions'] if d['master_geometry'] == 'PASS'),
                        'own_PASS': sum(1 for d in index['decisions'] if d['own_check'].get('geometry') == 'PASS'),
                        'comparison_counts': {c: sum(1 for d in index['decisions'] if d['master_comparison'] == c) for c in ('less', 'equal', 'greater')},
                        'own_vs_master_comparison_agree': all(d['own_check'].get('cmpU') == d['master_comparison'] for d in index['decisions'])}
    with open(idx_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(index, f, indent=1); f.write('\n')
    for d in new:
        print(d['id'], d['master_geometry'], d['master_comparison'], d['own_check'].get('geometry'), d['own_check'].get('cmpU'), d['L_exact'][:40] if d['L_exact'] else None)
    print(json.dumps(index['summary']))


if __name__ == '__main__':
    main()
