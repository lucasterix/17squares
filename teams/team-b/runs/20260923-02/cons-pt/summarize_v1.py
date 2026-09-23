"""Summary table over all cons-pt campaign records (campaigns/*/campaign.json).  usage: python summarize_v1.py"""
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
tot = {'sweeps': 0, 'quenches': 0, 'evals': 0, 'polishes': 0, 'wall': 0.0, 'ulevel': 0, 'near': 0, 'frozen': 0}
for f in sorted(glob.glob(os.path.join(HERE, 'campaigns', '*', 'campaign.json'))):
    c = json.load(open(f))
    pp = c['per_process']
    ul = [p['U_level_polishes'] for p in pp]
    near = sum(p['retention_counts'].get('NEAR_THRESHOLD', 0) for p in pp)
    frz = sum(p['retention_counts'].get('APPARENT_IMPROVEMENT', 0) for p in pp)
    wall = [p['wall_seconds'] for p in pp]
    rows.append({'campaign': c['campaign_id'], 'runner': os.path.basename(c['runner_path']), 'energy_mode': c['energy_mode'], 'penalty': c['penalty'],
                 'seeds': c['seed'], 'sweeps': c['actual_budget']['sweeps'], 'wall_s': wall, 'quenches': c['actual_budget']['quenches'],
                 'energy_evals': c['actual_budget']['energy_evaluations_in_quenches'], 'polishes': c['actual_budget']['polishes'],
                 'U_level_polishes': ul, 'first_U_sweep': [p['first_U_level_sweep'] for p in pp], 'best_side': c['best_numerical_side'],
                 'swap_rates': [p['swap_acceptance_by_pair'] for p in pp], 'bestE_bottom': [p['best_E_by_replica'][0] for p in pp],
                 'retained_near': near, 'retained_frozen': frz, 'distinct_polished_sides': len(c['distinct_polished_sides_posthoc'])})
    tot['sweeps'] += sum(c['actual_budget']['sweeps']); tot['quenches'] += c['actual_budget']['quenches']; tot['evals'] += c['actual_budget']['energy_evaluations_in_quenches']
    tot['polishes'] += c['actual_budget']['polishes']; tot['wall'] += sum(w for w in wall if w); tot['ulevel'] += sum(ul); tot['near'] += near; tot['frozen'] += frz
out = {'campaigns': rows, 'totals': tot}
json.dump(out, open(os.path.join(HERE, 'campaigns', 'SUMMARY.json'), 'w', encoding='utf-8', newline=chr(10)), indent=1)
for r in rows:
    print(r['campaign'], r['runner'], r['energy_mode'], r['penalty'].get('mode', 'none'), r['penalty'].get('d0', ''), 'sweeps', r['sweeps'], 'wall', [round(w or 0) for w in r['wall_s']],
          'quenches', r['quenches'], 'polishes', r['polishes'], 'U-level', r['U_level_polishes'], 'firstU', r['first_U_sweep'], 'best', r['best_side'],
          'bestE@4.66', ['%.4e' % e for e in r['bestE_bottom']], 'NEAR', r['retained_near'], 'FROZEN', r['retained_frozen'])
print('TOTALS', tot)
