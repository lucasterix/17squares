"""Final cross-references between campaign records and the final pool (run after final_pool.py,
e1_distance.py and energy_probe.js).
usage: python finalize_records.py
- TB-CA-B5-refine-distinct-s504: exact_check -> the exact/final exports whose representative came from the refine run
- TB-CA-B5-energy-twoclusters-s503: replay record of the non-U values below 4.70 (runs/B6/replays, polished_B6_replays_s503.json)
- TB-CA-B6-*: E1 distance and energy-basin identification of the near-feasible records at Lt (pool/b6_near_feasible_e1.json,
  pool/energy_probe_Lt4.674.json)"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REL = 'teams/team-b/runs/20260923-01/cons-assembly/'


def load(p):
    return json.loads((HERE / p).read_text(encoding='utf-8'))


def save(p, d):
    (HERE / p).write_text(json.dumps(d, indent=1) + '\n', encoding='utf-8', newline='\n')


def main():
    ex = load('pool/exact_final_summary.json')['rows']
    pool = {c['id']: c for c in load('pool/pool_final.json')['candidates']}
    # refine record
    c = load('campaigns/TB-CA-B5-refine-distinct-s504.json')
    mine = [r for r in ex if pool[r['id']]['campaign_dir'].endswith('refine-distinct-s504')]
    members = [(cid, m['start_idx']) for cid, p in pool.items() for m in p['cluster_members'] if m['campaign_dir'].endswith('refine-distinct-s504')]
    c['exact_check'] = {'status': ('; '.join(f"{r['id']} (L_exact {r['L_exact']}): geometry {r['geometry']}, comparison {r['comparison_to_reference_U']}, "
                                            f"require-improvement exit {r['exit_require_improvement']}" for r in mine) or 'no refine output is a pool representative'),
                        'refine_outputs_as_cluster_members': [f'{a} <- {b}' for a, b in members],
                        'candidate_paths': [r['candidate_path'] for r in mine], 'output_paths': [r['verifier_output'] for r in mine],
                        'input_commit': 'uncommitted at check time (spawner commits); verifier = ba22bc4 copy in inputs/'}
    save('campaigns/TB-CA-B5-refine-distinct-s504.json', c)
    # s503 replays
    rp = HERE / 'pool/polished_B6_replays_s503.json'
    if rp.exists():
        c = load('campaigns/TB-CA-B5-energy-twoclusters-s503.json')
        orig = {}
        for line in (HERE / 'runs/B5/energy-twoclusters-s503/results.jsonl').read_text(encoding='utf-8').splitlines():
            if line.strip():
                r = json.loads(line)
                orig[r['idx']] = r
        rep = []
        for r in load('pool/polished_B6_replays_s503.json')['records']:
            o = orig[r['start_idx']]
            rep.append({'start_idx': r['start_idx'], 'L_best_original': o['L_best'], 'L_best_replay': r['L_runner'],
                        'bit_identical': o['L_best'] == r['L_runner'], 'L_after_extra_slp': r['L_slp']})
        c['replays_of_non_U_values'] = {'script': REL + 'replay_s503.sh', 'runner': REL + 'runs/B6/replays/b5snap (B5 snapshots)',
                                        'polished': REL + 'pool/polished_B6_replays_s503.json', 'rows': rep}
        save('campaigns/TB-CA-B5-energy-twoclusters-s503.json', c)
    # B6 near-feasible
    e1 = {r['id']: r for r in load('pool/b6_near_feasible_e1.json')['rows']}
    nf = load('pool/b6_near_feasible.json')['candidates']
    probe = load('pool/energy_probe_Lt4.674.json')['rows']
    relaxed = {r['source_near_feasible_id']: r for r in load('pool/polished_B6_nearfeasible_relaxed.json')['records'] if 'L_slp' in r}
    for cid in ('TB-CA-B6-subU-gridholes-s601', 'TB-CA-B6-subU-diagband-s602', 'TB-CA-B6-subU-uniform-s603'):
        c = load(f'campaigns/{cid}.json')
        tag = '-'.join(cid.split('-')[-2:])
        rows = [{'id': r['id'], 'start_idx': r['start_idx'], 'energy_at_Lt': r['energy_at_Lt'], 'min_wall_residual_float': r['min_wall_residual_float'],
                 'min_pair_residual_float': r['min_pair_residual_float'], 'E1_dist_full': e1[r['id']]['dist_full'],
                 'E1_dist_trim3': e1[r['id']]['dist_trim3'],
                 'relaxes_to_feasible_local_optimum_L': relaxed[r['id']]['L_slp'] if r['id'] in relaxed else None}
                for r in nf if r['id'].startswith(tag)]
        c['near_feasible_diagnostics'] = {'status': 'INFEASIBLE at Lt = 4.674 (negative residuals); diagnostics only, NOT packings',
                                          'rows': rows,
                                          'squeezed_basin_reference_energies_at_Lt': [{'pool_id': p['id'], 'L_local_optimum': p['L_local_optimum'], 'E_at_Lt': p['E_at_Lt']}
                                                                                      for p in probe[:8]],
                                          'relaxation': 'relax_nearfeasible.js (makeFeasible + compress + slp.js) -> pool/polished_B6_nearfeasible_relaxed.json',
                                          'paths': [REL + 'pool/b6_near_feasible.json', REL + 'pool/b6_near_feasible_e1.json', REL + 'pool/energy_probe_Lt4.674.json',
                                                    REL + 'pool/polished_B6_nearfeasible_relaxed.json']}
        save(f'campaigns/{cid}.json', c)
    print('ok')


if __name__ == '__main__':
    main()
