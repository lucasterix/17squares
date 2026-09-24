"""summarize.py -- DISCOVERY bookkeeping for fd2 campaigns (floats; no mathematical claim).
usage: python summarize.py <campaign_id> <jsonl> [<jsonl> ...]  (writes ../campaign/<id>_summary.json and
       ../campaign/<id>_top.json with the best float configurations, one per distinct family/start)
"""
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'campaign')


def main(argv):
    cid, files = argv[1], argv[2:]
    recs = []
    for fn in files:
        for line in (gzip.open(fn, 'rt', encoding='utf-8') if fn.endswith('.gz') else open(fn, encoding='utf-8')):
            line = line.strip()
            if line:
                recs.append(json.loads(line))
    fam = {}
    for r in recs:
        f = fam.setdefault(r['family'], {'starts': 0, 'no_feasible_start': 0, 'hits': 0, 'r_best': None,
                                          'r_best_idx': None, 'iters': 0, 'start_methods': {}})
        f['starts'] += 1
        f['iters'] += r.get('iters', 0)
        sm = r.get('start_method', '?')
        f['start_methods'][sm] = f['start_methods'].get(sm, 0) + 1
        if 'r_best' not in r:
            f['no_feasible_start'] += 1
            continue
        if r.get('hit'):
            f['hits'] += 1
        if f['r_best'] is None or r['r_best'] > f['r_best']:
            f['r_best'], f['r_best_idx'] = r['r_best'], r['idx']
    ok = [r for r in recs if 'r_best' in r]
    ok.sort(key=lambda r: -r['r_best'])
    hits = [r for r in recs if r.get('hit')]
    summ = {'campaign': cid, 'note': 'DISCOVERY ONLY (floats). A null result is not evidence for FD_m.',
            'files': [os.path.basename(x) for x in files], 'starts': len(recs),
            'starts_with_feasible_start': len(ok), 'hits_r_ge_half_at_V': len(hits),
            'total_lbfgs_iterations': sum(r.get('iters', 0) for r in recs),
            'r_best_overall': ok[0]['r_best'] if ok else None,
            'r_best_where': ({'family': ok[0]['family'], 'idx': ok[0]['idx']} if ok else None),
            'top10': [{'family': r['family'], 'idx': r['idx'], 'r_best': r['r_best']} for r in ok[:10]],
            'L_min_at_r_half_over_hits': (min(r['L_min_at_r_half'] for r in hits) if hits else None),
            'families': fam}
    with open(os.path.join(OUT, cid + '_summary.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(summ, indent=1) + '\n')
    top = [dict(r['best_config'], family=r['family'], idx=r['idx'], r_best=r['r_best'], m=r['m'], w=r['w'])
           for r in ok[:5]]
    hitcfg = [dict(r['hit_config_at_Lmin'], family=r['family'], idx=r['idx'], m=r['m'], w=r['w'])
              for r in sorted(hits, key=lambda r: r['L_min_at_r_half'])[:3]]
    with open(os.path.join(OUT, cid + '_top.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps({'campaign': cid, 'note': 'DISCOVERY float configurations', 'top_by_r_at_V': top,
                            'hits_best_L': hitcfg}, indent=1) + '\n')
    print('%s: starts %d, feasible starts %d, hits %d, best r at V %s (%s), iterations %d'
          % (cid, len(recs), len(ok), len(hits), summ['r_best_overall'], summ['r_best_where'],
             summ['total_lbfgs_iterations']))
    for k, v in sorted(fam.items()):
        print('   %-7s starts %3d  no-feasible %3d  hits %3d  best r %s (idx %s)'
              % (k, v['starts'], v['no_feasible_start'], v['hits'], v['r_best'], v['r_best_idx']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
