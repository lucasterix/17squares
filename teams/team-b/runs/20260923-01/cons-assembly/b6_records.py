"""Campaign records for batch B6 (direct sub-U fixed-side energy search at Lt = 4.674 < U).

usage: python b6_records.py
Calls make_campaign.py for the three B6 processes and adds the energy-specific facts: the fixed target side,
number of successes (P < 1e-22 at Lt, which would be a FREEZE event), the histogram of the lowest overlap
energy reached per start, and the near-feasible records (INFEASIBLE at Lt; kept only as diagnostics).
Also writes pool/b6_near_feasible.json (catools.pool-like format) for e1_distance.py and the basin
identification by energy_probe.js."""
import collections
import json
import subprocess
import sys
from pathlib import Path

import catools

HERE = Path(__file__).resolve().parent
REL = 'teams/team-b/runs/20260923-01/cons-assembly/'
RUNS = [('runs/B6/subU-gridholes-s601', 'TB-CA-B6-subU-gridholes-s601', 'gridholes (4x4 grid minus h cells plus h+1 inserted tilted squares; 5x4-minus-3 variant)'),
        ('runs/B6/subU-diagband-s602', 'TB-CA-B6-subU-diagband-s602', 'diagband (tilted band(s) along the diagonal, axis squares in the corner triangles)'),
        ('runs/B6/subU-uniform-s603', 'TB-CA-B6-subU-uniform-s603', 'uniform-random centres and signed angles (CONTROL)')]
NEXT = ('none scheduled in this session. Suggested: (i) sub-U energy search with a non-greedy acceptance (linear Metropolis at the '
        'energy scale 1e-6 of the U basin at Lt, or parallel tempering over Lt in [4.674, 4.69]); (ii) seeds that are far from every '
        'basin found so far (penalise bottleneck distance < 0.3 to the pool representatives during the first stage); (iii) other n '
        '(n = 10, 11) as an engine calibration against known values before trusting failure rates.')


def main():
    near_all = []
    for run, cid, fam in RUNS:
        p = subprocess.run([sys.executable, str(HERE / 'make_campaign.py'), run, cid,
                            f'B-CONS DIRECT sub-U fixed-side overlap-energy basin hopping at Lt = 4.674 < U (log-Metropolis on ln P, Te = 0.3, 300 moves, '
                            f'patience 150); seeds: {fam}; success (P < 1e-22 at Lt) would be followed by compress + SLP + ladder and trigger the FREEZE rule',
                            NEXT], capture_output=True, text=True, cwd=HERE)
        print(p.stdout.strip(), p.stderr.strip()[-300:])
        s = json.loads((HERE / run / 'summary.json').read_text(encoding='utf-8'))
        rows = [json.loads(l) for l in (HERE / run / 'results.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
        E = sorted(r['E'] for r in rows if 'E' in r)
        succ = [r for r in rows if r.get('success')]
        hist = collections.Counter(f'{e:.1e}' for e in E)
        cp = HERE / 'campaigns' / f'{cid}.json'
        c = json.loads(cp.read_text(encoding='utf-8'))
        c['target_side_Lt'] = 4.674
        c['target_below_U_by'] = 4.67553009360455 - 4.674
        c['successes_at_Lt'] = len(succ)
        c['starts_total'] = len(rows)
        c['lowest_energies_at_Lt'] = [float(f'{e:.6e}') for e in E[:10]]
        c['energy_histogram_2sig'] = dict(sorted(hist.items(), key=lambda kv: float(kv[0]))[:20])
        c['energy_convention'] = ('P = sum over walls of max(0,-wall residual)^2 + sum over pairs of max(0,-pair residual)^2 at fixed side Lt '
                                  '(assembly.js penalty); P > 0 means the configuration is NOT a packing at Lt; a positive local minimum proves nothing.')
        c['near_feasible_records'] = REL + run + '/summary.json (near_feasible_at_target: 6 lowest-P configurations, INFEASIBLE at Lt)'
        if not succ:
            c['outcome'] = 'no_improvement_found'
            c['best_numerical_side'] = None
            c['best_note'] = 'no start reached P < 1e-22 at Lt = 4.674, so no configuration was produced; best_numerical_side is null by design'
        cp.write_text(json.dumps(c, indent=1) + '\n', encoding='utf-8', newline='\n')
        for k, r in enumerate(s['near_feasible_at_target']):
            v = catools.validate(r['config'])
            near_all.append({'id': f"{cid.split('-')[-2]}-{cid.split('-')[-1]}-nf{k}", 'family': s['family'], 'campaign_dir': run, 'start_idx': r['idx'],
                             'start_seed': r['seed'], 'params': r['params'], 'L': float(r['config']['L']), 'energy_at_Lt': r['energy'],
                             'min_wall_residual_float': v['min_wall_residual_float'], 'min_pair_residual_float': v['min_pair_residual_float'],
                             'status': 'INFEASIBLE at Lt (negative residuals); near-feasible diagnostic record only, NOT a packing',
                             'config': r['config'], 'cluster_members': []})
        print(cid, len(rows), len(succ), E[:3])
    near_all.sort(key=lambda r: r['energy_at_Lt'])
    (HERE / 'pool/b6_near_feasible.json').write_text(json.dumps({'note': 'B6 near-feasible records at Lt = 4.674 (INFEASIBLE; diagnostics only)',
                                                                'candidates': near_all}, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
