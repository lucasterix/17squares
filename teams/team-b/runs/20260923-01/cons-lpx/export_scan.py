"""Exact export for a scan batch: (1) best state of every grid point (record mode, exact rational grid
angles); (2) best representative of every distinct SLP-refined system (refined mode: float optimum
angles rationalised with max_den).  python export_scan.py PREFIX CONFIG1.json [CONFIG2 ...] [--max-den N] [--no-points]
Writes exact/<PREFIX>_index.json."""
import json, sys, os
from pathlib import Path
import export_exact as X

HERE = Path(__file__).resolve().parent


def main():
    args = sys.argv[1:]
    prefix = args[0]
    max_den, do_points, do_ref, cfgs = 10 ** 6, True, True, []
    k = 1
    while k < len(args):
        if args[k] == '--max-den':
            max_den = int(args[k + 1]); k += 2
        elif args[k] == '--no-points':
            do_points = False; k += 1
        elif args[k] == '--no-refined':
            do_ref = False; k += 1
        else:
            cfgs.append(args[k]); k += 1
    index = []
    refined = {}
    for cp in cfgs:
        cfg = json.load(open(cp, encoding='utf-8'))
        strata = {p['id']: p['stratum'] for p in cfg['points']}
        logp = HERE / cfg['out_dir'] / (cfg['campaign_id'] + '.jsonl')
        for line in open(logp, encoding='utf-8'):
            r = json.loads(line)
            if r['type'] == 'point' and do_points and r.get('bestState'):
                st = strata[r['id']]
                name = '%s_pt_%s' % (prefix, r['id'].rsplit('@', 1)[1].replace(',', '_').replace('.', 'p').replace('-', 'm'))
                rec = X.export_record({'state': r['bestState'], 'L': r['bestL']}, st, name,
                                      meta={'point': r['id'], 'source': logp.relative_to(HERE).as_posix()})
                index.append(dict(kind='grid_point_best', point=r['id'], grid_deg=r['deg'],
                                  **{kk: rec.get(kk) for kk in ('candidate_path', 'L', 'L_float', 'compare_U', 'own_check', 'master_verifier', 'fallback', 'L_float_walk', 'status')}))
                print('pt', r['id'], rec.get('L_float'), rec.get('compare_U'), (rec.get('master_verifier') or {}).get('geometry'), flush=True)
            if r['type'] == 'refined' and do_ref:
                key = round(r['L_refined'], 8)
                if key not in refined or r['L_refined'] < refined[key][0]['L_refined']:
                    refined[key] = (r, strata[r['point']], logp.relative_to(HERE).as_posix())
    for key in sorted(refined):
        r, st, src = refined[key]
        name = '%s_ref_%s' % (prefix, ('%.8f' % key).replace('.', 'p'))
        rec = X.export_refined(r, st, name, max_den=max_den, meta={'point': r['point'], 'source': src})
        index.append(dict(kind='refined_system', point=r['point'], L_refined_float=r['L_refined'], angs_deg_float_optimum=r['angs_deg'],
                          offsets_deg=[c.get('offset_deg') for c in rec.get('classes', [])], class_t=[c.get('t') for c in rec.get('classes', [])],
                          **{kk: rec.get(kk) for kk in ('candidate_path', 'L', 'L_float', 'compare_U', 'own_check', 'master_verifier', 'master_verifier_require_improvement',
                                                         'fallback', 'L_float_at_rational_angles', 'status', 'cell_optimal_exact')}))
        print('ref', key, rec.get('L_float'), rec.get('compare_U'), (rec.get('master_verifier') or {}).get('geometry'), rec.get('fallback'), flush=True)
    out = HERE / 'exact' / ('%s_index.json' % prefix)
    json.dump(index, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
    print(out)


if __name__ == '__main__':
    main()
