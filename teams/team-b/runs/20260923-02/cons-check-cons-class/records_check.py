"""Records vs logs vs picks vs exact exports (cons-class). Run: python records_check.py -> logs/records_check.json"""
import json
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
OBJ = (HERE / '..' / '..' / '20260923-01' / 'cons-class').resolve()


def load_log(p):
    return [json.loads(l) for l in Path(p).read_text(encoding='utf-8').splitlines() if l.strip()]


out = {}

# 1. campaign records vs logs vs summary.json
camp = []
for cj in sorted(OBJ.glob('campaigns/*/campaign.json')):
    c = json.loads(cj.read_text(encoding='utf-8'))
    cdir = cj.parent
    psb = c.get('per_sub_batch') or {}
    rows = []
    for sub, info in psb.items():
        log = cdir / sub / 'starts.jsonl'
        summ = cdir / sub / 'summary.json'
        if not log.exists():
            rows.append({'sub': sub, 'error': 'no log'})
            continue
        recs = load_log(log)
        feas = [r for r in recs if r.get('ok')]
        bl = [r for r in feas if r.get('L_best') is not None]
        best = min(bl, key=lambda r: r['L_best']) if bl else None
        s = json.loads(summ.read_text(encoding='utf-8')) if summ.exists() else {}
        row = {'sub': sub, 'log_records': len(recs), 'log_feasible': len(feas),
               'rec_starts_done': info.get('starts_done'), 'rec_feasible': info.get('feasible_starts'),
               'log_best_L': best['L_best'] if best else None, 'rec_best_L': info.get('best_L'),
               'log_best_start': best['start'] if best else None, 'rec_best_start': info.get('best_start'),
               'summary_termination': s.get('termination'), 'rec_termination': info.get('termination'),
               'summary_starts_done': s.get('starts_done'), 'summary_best_L': s.get('best_L'),
               'summary_runner_sha256': s.get('runner_sha256'), 'rec_runner_sha256': info.get('runner_sha256_reported_by_runner')}
        row['match'] = (row['log_records'] == row['rec_starts_done'] == (row['summary_starts_done'] if s else row['log_records'])
                        and row['log_best_L'] == row['rec_best_L']
                        and (not s or row['summary_best_L'] == row['rec_best_L'])
                        and (not s or row['summary_termination'] == row['rec_termination'])
                        and (row['rec_feasible'] is None or row['rec_feasible'] == row['log_feasible'])
                        and (row['rec_best_start'] is None or row['rec_best_start'] == row['log_best_start']))
        rows.append(row)
    bns = c.get('best_numerical_side')
    logbest = min((r['log_best_L'] for r in rows if r.get('log_best_L') is not None), default=None)
    camp.append({'campaign': cdir.name, 'best_numerical_side': bns, 'min_over_logs': logbest,
                 'best_match': bns == logbest if bns is not None else None,
                 'termination_reason': c.get('termination_reason'), 'budget_labels': c.get('budget_labels'),
                 'has_runner_sha256': bool(c.get('runner_sha256')),
                 'runner_snapshot_sha256_file': (cdir / 'runner_sha256.txt').read_text().strip() if (cdir / 'runner_sha256.txt').exists() else None,
                 'has_pinned_executables': bool(c.get('pinned_executables_sha256')),
                 'has_seed': bool(c.get('seed')), 'has_rng': bool(c.get('rng')),
                 'has_actual_budget': bool(c.get('actual_budget')),
                 'restricted_label': bool(c.get('restricted_experiment_label')) or ('RESTRICTED' in str(c.get('family', '')).upper()),
                 'lower_bound_implication': c.get('lower_bound_implication'),
                 'rows': rows})
out['campaigns'] = camp

# 2. picks vs source logs vs exact meta
picks = []
for p in sorted(OBJ.glob('picks/*.json')):
    d = json.loads(p.read_text(encoding='utf-8'))
    src = OBJ / d['picked_from']
    r = next((x for x in load_log(src) if x['start'] == d['start']), None)
    same = r is not None and all(r.get(k) == d.get(k) for k in r)
    meta = OBJ / 'exact' / (p.stem + ('M' if p.stem.startswith(('M03', 'M04')) else '') + '.meta.json')
    m = json.loads(meta.read_text(encoding='utf-8')) if meta.exists() else None
    cfg_L = (d.get('config_slp') or d.get('config') or {}).get('L')
    picks.append({'pick': p.name, 'source': d['picked_from'], 'start': d['start'], 'identical_to_log_record': same,
                  'L_best': d.get('L_best'), 'config_slp_L': cfg_L, 'meta': meta.name if m else None,
                  'meta_L_decimal_input': m.get('L_decimal_input') if m else None,
                  'meta_source': m.get('source') if m else None,
                  'export_input_is_pick_config': (m is not None and m.get('L_decimal_input') == cfg_L)})
out['picks'] = picks

# 3. counts claimed in the reply
def count(path, pred=lambda r: True):
    return sum(1 for r in load_log(OBJ / path) if pred(r))

reach = lambda r: r.get('L_best') is not None and r['L_best'] < 4.6777
cross = 4.70710678118655
claims = {
    'N(11,W) starts C03 n11W_fp_uniform + diag fp480_n11': count('campaigns/C03-calib/n11W_fp_uniform/starts.jsonl') + count('diag/fp480_n11/starts.jsonl'),
    'N(11,W) of those reaching < 4.6777': count('campaigns/C03-calib/n11W_fp_uniform/starts.jsonl', reach) + count('diag/fp480_n11/starts.jsonl', reach),
    'M04 n15M starts': count('campaigns/M04-strata/n15M_fp/starts.jsonl'),
    'M04 n11M starts': count('campaigns/M04-strata/n11M_fp/starts.jsonl'),
    'M04 n11M reaching < 4.6777': count('campaigns/M04-strata/n11M_fp/starts.jsonl', reach),
    'M04 n13W starts': count('campaigns/M04-strata/n13W_mix/starts.jsonl'),
    'M05 n14W / n14M / n13M starts': [count('campaigns/M05-strata-reduced/%s/starts.jsonl' % s) for s in ('n14W_fp', 'n14M_mix', 'n13M_fp')],
    'M03 curves (starts)': sum(count('campaigns/M03-caphom/%s/starts.jsonl' % s) for s in ('E1V_j1', 'E1V_j2', 'S001_j1')),
    'M01+M02 starts (N(12))': sum(count(str(q.relative_to(OBJ))) for q in list(OBJ.glob('campaigns/M01-n12W/*/starts.jsonl')) + list(OBJ.glob('campaigns/M02-n12/*/starts.jsonl'))),
}
below_cross = {}
for q in list(OBJ.glob('campaigns/M0[1-5]*/*/starts.jsonl')):
    rel = q.relative_to(OBJ).as_posix()
    recs = load_log(q)
    vals = [r['L_best'] for r in recs if r.get('L_best') is not None]
    below_cross[rel] = {'n': len(recs), 'min_L_best': min(vals) if vals else None,
                        'n_below_cross_minus_1e-9': sum(1 for v in vals if v < cross - 1e-9)}
claims['M01-M05 per-sub-batch minima'] = below_cross
out['reply_counts'] = claims

# 4. demotion curves file vs logs
dc = json.loads((OBJ / 'campaigns/M03-caphom/demotion_curves_caphom.json').read_text(encoding='utf-8'))
dres = []
for sub, blk in dc['subs'].items():
    recs = {r['start']: r for r in load_log(OBJ / sub / 'starts.jsonl')}
    for row in blk['rows']:
        r = recs.get(row['start'])
        curve = [[round(c['cap_deg'], 4), c['L'], c['wide_W'], c['wide_M']] for c in (r.get('curve') or [])]
        ok = r is not None and all(abs(a[0] - b[0]) < 1e-3 and a[1] == b[1] and a[2] == b[2] and a[3] == b[3]
                                   for a, b in zip(row['curve_cap_deg_L'], curve)) and len(curve) == len(row['curve_cap_deg_L'])
        ok = ok and row.get('final_L_best (class N(n,tau) after bisection/SLP)') == r.get('L_best')
        Ls = [c[1] for c in curve]
        mono = all(Ls[i] <= Ls[i + 1] for i in range(len(Ls) - 1))
        dres.append({'sub': sub, 'start': row['start'], 'demoted': row['demoted'], 'matches_log': ok,
                     'W_point_L': row.get('W_point_L (class N(n,W) configuration)'), 'final': r.get('L_best'),
                     'curve_monotone_nondecreasing': mono, 'max_curve_L': max(Ls) if Ls else None})
out['demotion_curves'] = {'rows': dres, 'all_match': all(x['matches_log'] for x in dres),
                          'non_monotone_curves': sum(1 for x in dres if not x['curve_monotone_nondecreasing']),
                          'W_point_above_final': sum(1 for x in dres if x['W_point_L'] and x['final'] and x['W_point_L'] > x['final'])}

(HERE / 'logs').mkdir(exist_ok=True)
with open(HERE / 'logs' / 'records_check.json', 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
for c in camp:
    print(c['campaign'], 'best', c['best_numerical_side'], 'logs', c['min_over_logs'], 'match', c['best_match'],
          'rows_match', [r.get('match') for r in c['rows']], 'term', c['termination_reason'])
for p in picks:
    print(p)
print(json.dumps({k: v for k, v in claims.items() if k != 'M01-M05 per-sub-batch minima'}, indent=1))
for k, v in below_cross.items():
    print(k, v)
print('curves match', out['demotion_curves']['all_match'], 'non-monotone', out['demotion_curves']['non_monotone_curves'],
      'W point above final', out['demotion_curves']['W_point_above_final'], 'of', len(dres))
