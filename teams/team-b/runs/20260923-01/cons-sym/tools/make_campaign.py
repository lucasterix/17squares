"""Write campaign records (schema of campaign.example.json) for cons-sym batches.

python tools/make_campaign.py BATCH_ID      (reads runs/<BATCH_ID>/p*/summary.json, top.json)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import geom  # noqa: E402

ROOT = HERE.parent
REL = 'teams/team-b/runs/20260923-01/cons-sym/'
BASE = '5757686a026d206e8026ec6cf4e79cd021ecd452'

BATCHES = {
    'B1-sym': {
        'family': 'cons-sym/symmetry-subspace: exact orbit parametrisation under the 15 subgroup/orbit-type cells of the container group D4 '
                  '(C2, C4, midline mirror D1m, diagonal mirror D1d, D2 midlines, D2 diagonals, D4); fixed-L overlap minimisation with continuation '
                  'in L (2% shrink steps, halving on failure), then free-L penalty polish L + mu*E (mu = 1e2..1e11) in the subspace, float repair by centre scaling',
        'runner': REL + 'src/sym_search.js',
        'start_family': 'stratified random (Latin hypercube over orbit generators in a fundamental domain of H, LHS angles in [0,pi/2)); '
                        'discrete angles {0,pi/4} of mirror-invariant squares cycled through all combinations; independent of E1',
        'free_variables': ['orbit-generator centres and signed angles (reduced space, 5-25 dims)', 'container side'],
        'restrictions': ['configuration invariant under the cell subgroup H (per cell); mirror-invariant squares have angle 0 or pi/4 mod pi/2 (forced by invariance)',
                         'this is a SEARCH CHOICE; symmetry is not a proved property of optimal packings'],
    },
    'B2-release': {
        'family': 'cons-sym/symmetry-release: best symmetric configurations of every cell perturbed (Gaussian sigma in {0.002,0.01,0.03,0.08} on all centres '
                  'and signed angles) and polished by free-L penalty continuation in the FULL space (51 variables + L)',
        'runner': REL + 'src/release.js',
        'start_family': 'B1 symmetric optima (top-8 L-distinct per cell) + random symmetry-breaking perturbation',
        'free_variables': ['all 17 centres', 'all 17 signed orientations', 'container side'],
        'restrictions': ['none during polish (start point is a symmetric configuration)'],
    },
    'B3-mc': {
        'family': 'cons-sym/compression-dynamics: hard-core Monte Carlo shaking of actual squares (translations/rotations accepted only if overlap-free and '
                  'inside the container, adaptive amplitudes), container compression by accepted affine rescaling, jamming detection, free-L penalty polish, '
                  'then 5 annealed decompress(eta=0.04*0.6^c)-shake-recompress cycles from the episode best; 25% of episodes restart from global best states',
        'runner': REL + 'src/compress_mc.js',
        'start_family': 'uniform random sequential addition at L=7 (random signed angles), and random symmetric configurations (random cell, stratified start relaxed '
                        'in the subspace) released by the symmetry-free MC moves; restart-best episodes',
        'free_variables': ['all 17 centres', 'all 17 signed orientations', 'container side'],
        'restrictions': ['none'],
    },
}


def main():
    bid = sys.argv[1]
    spec = BATCHES[bid] if bid in BATCHES else BATCHES[sys.argv[2]]
    bdir = ROOT / 'runs' / bid
    procs = sorted(p for p in bdir.iterdir() if p.is_dir())
    sums, best, seeds, wall, starts, evals = [], None, [], 0.0, 0, 0
    for p in procs:
        s = json.loads((p / 'summary.json').read_text())
        sums.append((p.name, s))
        seeds.append(s['seed'])
        wall = max(wall, s['wall_seconds'])
        t = json.loads((p / 'top.json').read_text())
        for key, lst in t.items():
            for r in lst:
                if best is None or r['Lf'] < best[0]['Lf']:
                    best = (r, f'{REL}runs/{bid}/{p.name}/top.json', key)
    L, sq = geom.load(best[0]['config'])
    w, pr, arg = geom.float_residuals(L, sq)
    budget = {'processes': len(procs), 'wall_seconds_max_process': round(wall, 1), 'per_process': {}}
    for name, s in sums:
        d = {k: s[k] for k in ('wall_seconds', 'minutes', 'status', 'termination_reason', 'frozen') if k in s}
        if 'per_cell' in s:
            d['starts'] = sum(v['starts'] for v in s['per_cell'].values())
            d['energy_evals'] = sum(v['energy_evals'] for v in s['per_cell'].values())
            d['per_cell'] = {c: {k: v[k] for k in ('np', 'starts', 'cpu_seconds', 'best_L', 'q05', 'median', 'within_1em6_of_best', 'best_disc')} for c, v in s['per_cell'].items()}
        if 'trials' in s:
            d['release_trials'] = s['trials']
        if 'episodes' in s:
            d.update({k: s[k] for k in ('episodes', 'polishes', 'total_mc_sweeps', 'per_family')})
        d['cells'] = s.get('cells')
        d['families'] = s.get('families')
        budget['per_process'][name] = d
    rec = {
        'schema_version': 1, 'status': 'EXECUTED', 'campaign_id': f'TEAM-B-CONS-SYM-{bid}', 'family': spec['family'],
        'producer_commit': None, 'producer_commit_note': f'runner files uncommitted at run time; working tree based on {BASE}; spawner fills the commit',
        'runner_path': spec['runner'], 'seed': seeds, 'start_family': spec['start_family'], 'uses_E1_geometry': False,
        'free_variables': spec['free_variables'], 'imposed_restrictions': spec['restrictions'], 'actual_budget': budget,
        'termination_reason': 'wall-time budget exhausted in every process (bounded batch)',
        'candidate_paths': [f'{REL}runs/{bid}/{p.name}/top.json' for p in procs] + [f'{REL}runs/{bid}/{p.name}/results.jsonl' for p in procs],
        'best_numerical_side': f"{best[0]['Lf']:.17g}", 'best_candidate_source': {'file': best[1], 'list': best[2]},
        'minimum_wall_residual': w, 'minimum_pair_residual': pr,
        'residual_convention': 'best candidate re-validated by tools/geom.py float_residuals: wall = min over 68 vertices of (x, y, L-x, L-y); '
                               'pair = min over 136 pairs of max over the 4 edge normals of max(min(B)-max(A), min(A)-max(B)); nonnegative = feasible (float, discovery level)',
        'exact_check': {'status': 'see pool/exact exports', 'input_commit': None, 'output_path': None},
        'independent_audit': {'status': 'not_run', 'commit': None}, 'master_acceptance': 'not_requested',
        'lower_bound_implication': 'none', 'outcome': 'no_improvement_found' if best[0]['Lf'] > 4.67553009360455 else 'CANDIDATE_BELOW_U_SEE_FROZEN',
        'next_experiment': None,
    }
    out = ROOT / 'campaigns' / f'{bid}.json'
    out.write_text(json.dumps(rec, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(out, rec['best_numerical_side'], w, pr)


if __name__ == '__main__':
    main()
