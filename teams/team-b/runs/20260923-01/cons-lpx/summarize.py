"""Summaries for the report (reads batch logs and exact indexes; no computation beyond bookkeeping).
python summarize.py e1   -> E1 stratum: per-point best (map + cold), cold catalogue entries with L < U+0.005,
                            refined systems with origin phase; writes analysis/e1_stratum.json
python summarize.py scan PREFIX CONFIG...  -> per-point table + refined clusters for any scan batch; analysis/<PREFIX>.json"""
import json, sys, glob, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
U = 4.67553009360455
THR = U + 0.005


def load(cfgp):
    cfg = json.load(open(cfgp, encoding='utf-8'))
    logp = HERE / cfg['out_dir'] / (cfg['campaign_id'] + '.jsonl')
    return cfg, [json.loads(l) for l in open(logp, encoding='utf-8')]


def scan_summary(prefix, cfgps):
    pts, refined, cold_entries = [], [], []
    for cp in cfgps:
        cfg, rows = load(cp)
        cold_hit = {(r.get('point'), r['key']) for r in rows if r.get('type') == 'record_cold_hit'}
        for r in rows:
            if r['type'] == 'point':
                pts.append({'campaign': cfg['campaign_id'], 'id': r['id'], 'deg': r['deg'], 'bestL': r['bestL'], 'coldBest': r['coldBest'],
                            'seededBest': r['seededBest'], 'coldStarts': r['coldStarts'], 'seededStarts': r['seededStarts'],
                            'n_catalogue_lt_recordL': r['n_catalogue'], 'moves': r['moves']})
            if r['type'] == 'record':
                cold = r['first'].get('phase', 'cold') == 'cold' or (r.get('point'), r['key']) in cold_hit
                if cold and r['L'] < THR:
                    cold_entries.append({'campaign': cfg['campaign_id'], 'point': r.get('point'), 'key': r['key'], 'L': r['L'], 'sig': r['sig']})
            if r['type'] == 'refined':
                refined.append({'campaign': cfg['campaign_id'], 'point': r['point'], 'key': r['key'], 'L_grid': r['L_grid'],
                                'L_refined': r['L_refined'], 'angs_deg': r['angs_deg'], 'residuals': r['residuals']})
    # refined clusters (post hoc, by L* rounded to 1e-8)
    cl = {}
    for r in refined:
        k = round(r['L_refined'], 8)
        c = cl.setdefault(k, {'L_star_min': r['L_refined'], 'count': 0, 'angs_deg': r['angs_deg'], 'points': set(), 'campaigns': set()})
        c['count'] += 1
        c['points'].add(r['point']); c['campaigns'].add(r['campaign'])
        if r['L_refined'] < c['L_star_min']:
            c['L_star_min'], c['angs_deg'] = r['L_refined'], r['angs_deg']
    clusters = [{'L_star': k, 'L_star_min_float': v['L_star_min'], 'count': v['count'], 'angs_deg': v['angs_deg'],
                 'n_points': len(v['points']), 'campaigns': sorted(v['campaigns'])} for k, v in sorted(cl.items())]
    return {'points': pts, 'cold_entries_lt_U_plus_0.005': cold_entries, 'refined_clusters': clusters}


def main():
    os.makedirs(HERE / 'analysis', exist_ok=True)
    if sys.argv[1] == 'e1':
        cfgs = sorted(glob.glob(str(HERE / 'configs' / 'E1S-MAP-p*.json'))) + sorted(glob.glob(str(HERE / 'configs' / 'E1S-COLD-p*.json')))
        out = scan_summary('E1S', cfgs)
        # gate (b) cold records (E1V angles = one point of the mirrored stratum)
        gb = []
        for f in sorted(glob.glob(str(HERE / 'runs' / 'gate_b' / '*.jsonl'))):
            for l in open(f, encoding='utf-8'):
                r = json.loads(l)
                if r['type'] == 'record':
                    gb.append({'campaign': Path(f).stem, 'key': r['key'], 'L': r['L'], 'sig': r['sig']})
        out['gate_b_records'] = gb
        name = 'e1_stratum'
    else:
        out = scan_summary(sys.argv[2], sys.argv[3:])
        name = sys.argv[2]
    json.dump(out, open(HERE / 'analysis' / (name + '.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
    print('points', len(out['points']), 'cold<U+0.005', len(out['cold_entries_lt_U_plus_0.005']))
    for c in out['refined_clusters']:
        print('L*=%.9f n=%d pts=%d angs=%s %s' % (c['L_star_min_float'], c['count'], c['n_points'], [round(a, 4) for a in c['angs_deg']], c['campaigns']))
    ce = {}
    for e in out['cold_entries_lt_U_plus_0.005']:
        ce.setdefault(e['key'], []).append(e['point'])
    for k in sorted(ce):
        print('cold<U+0.005', k, len(ce[k]), sorted(set(ce[k]))[:4])


if __name__ == '__main__':
    main()
