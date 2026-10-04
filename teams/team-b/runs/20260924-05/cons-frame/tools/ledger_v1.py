"""cons-frame ledger builder, version ledger_v1 (bookkeeping). usage: python tools/ledger_v1.py OUT.json
Per stratum (CAL1 S_E1/S_L2 and CENSUS1 K1-K7): vector, band, runner, seeds, starts, evaluations, CPU, hits per catalogue
level, distinct sides below 4.70, best side, retained counts and exact-admission summary, pool (novelty) summary, labels.
"""
import json, os, sys, collections, hashlib
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = 4.675530093604551
LV = {'U': (U, 1e-9), 'L2': (4.6776483, 1e-7), 'L3': (4.6785748, 1e-7), 'L4': (4.6789264, 1e-7), 'L5': (4.6801253, 1e-7), 'N4.6966': (4.696564867, 1e-7)}


def load(dirs):
    out = []
    for d in dirs:
        p = os.path.join(HERE, d, 'starts.jsonl')
        if os.path.exists(p):
            out += [json.loads(l) for l in open(p) if l.strip()]
    return out


def stat(recs):
    s = collections.OrderedDict(n=len(recs), ok=0, evals=0, fe_overhead=0, slp_calls=0, cpu_ms=0)
    hits = collections.Counter()
    sides = collections.Counter()
    best = None
    for r in recs:
        s['evals'] += r['evals']; s['fe_overhead'] += r.get('fe_overhead', 0); s['slp_calls'] += r.get('slp_calls', 0); s['cpu_ms'] += r['ms']
        if not r['ok']:
            continue
        s['ok'] += 1
        L = r.get('L_slp', r['L_repaired'])
        for k, (v, t) in LV.items():
            if abs(L - v) <= t:
                hits[k] += 1
        if L < 4.70:
            sides[round(L, 7)] += 1
        if best is None or L < best[0]:
            best = (L, r['start'], r['seed'])
    s['hits'] = dict(hits)
    s['below_4p70'] = sum(sides.values())
    s['below_U_float'] = sum(c for L, c in sides.items() if L < U - 1e-12)
    s['distinct_sides_below_4p70'] = sorted(sides.items())
    s['best'] = {'L': best[0], 'start': best[1], 'seed': best[2]} if best else None
    return s


def main():
    cal = json.load(open(os.path.join(HERE, 'campaigns', 'CAL1', 'prereg_CAL1.json')))
    cen = json.load(open(os.path.join(HERE, 'campaigns', 'CENSUS1', 'prereg_CENSUS1.json')))
    rows = []
    rows.append({'id': 'CAL1/S_E1', 'stratum': '2,1,1,2/1111', 'canonical': '10:B4R4T3L3/c1111', 'band_deg': [20, 45], 'runner': 'fe_search_v2.js', 'seed': 5101,
                 'uses_E1_geometry': cal['labels']['uses_E1_geometry']['S_E1'], 'E1_vector_independent': False,
                 **stat(load(['calibration/S_E1_p1', 'calibration/S_E1_p2']))})
    rows.append({'id': 'CAL1/S_L2', 'stratum': '2,2,2,1/1111', 'canonical': '11:B4R4T4L3/c1111', 'band_deg': [20, 45], 'runner': 'fe_search_v2.js', 'seed': 5102,
                 'uses_E1_geometry': cal['labels']['uses_E1_geometry']['S_L2'], 'E1_vector_independent': True,
                 **stat(load(['calibration/S_L2_p2', 'calibration/S_L2_p3']))})
    for k, v in cen['strata'].items():
        st = stat(load(['census1/' + k]))
        rows.append({'id': 'CENSUS1/' + k, 'stratum': v['stratum'], 'canonical': v['canonical'], 'band_deg': v['band'], 'runner': v['runner'], 'seed': v['seed'],
                     'starts_preregistered': v['starts'], 'uses_E1_geometry': v['uses_E1_geometry'], 'E1_vector_independent': v['E1_vector_independent'], **st})
    tot = collections.Counter()
    for r in rows:
        for key in ('n', 'evals', 'fe_overhead', 'slp_calls', 'cpu_ms', 'below_4p70', 'below_U_float'):
            tot[key] += r[key]
    extra = {}
    for name in ('exact/CAL1/INDEX_retained.json', 'exact/CAL1/INDEX_novel_best.json', 'exact/CENSUS1/INDEX_retained.json', 'exact/CENSUS1/INDEX_novel_best.json',
                 'calibration/pool_CAL1_v1.json', 'census1/pool_CENSUS1_v1.json', 'controls/controls_v1.json', 'controls/exact_levels_v1.json'):
        p = os.path.join(HERE, name)
        if os.path.exists(p):
            d = json.load(open(p))
            if 'summary' in d:
                extra[name] = d['summary']
            elif 'n_reps' in d:
                extra[name] = {'n_below_470': d['n_below_470'], 'n_reps': d['n_reps'], 'n_novel_rows': d['n_novel'], 'U_level_dist_E1_max': d['U_level_dist_E1_max'],
                               'reps': [{'L': x['L'], 'members': len(x['members']), 'dist_E1': x['dist_E1'], 'nearest_ref': x['nearest_ref'], 'novel': x['novel_gt_0p06'], 'id': x['id']} for x in d['reps']]}
            else:
                extra[name] = {'all_pass': d.get('all_pass')}
    out = {'tool': 'tools/ledger_v1.py', 'label': 'restricted: frame squares exactly axis and wall-flush; count vectors near E1 unless labelled otherwise; core fold band per stratum; excludes nothing',
           'lower_bound_implication': 'none', 'strata': rows, 'totals': dict(tot), 'records': extra}
    with open(sys.argv[1], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
    for r in rows:
        print(r['id'], r['n'], r['hits'], 'best', r['best']['L'] if r['best'] else None, 'cpu_s', round(r['cpu_ms'] / 1000))
    print(dict(tot))


if __name__ == '__main__':
    main()
