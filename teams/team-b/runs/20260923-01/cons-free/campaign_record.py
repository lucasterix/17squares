"""cons-free: write a campaign record (schema of campaign.example.json, master ba22bc4) for one batch.

Usage: python campaign_record.py BATCH_DIR SPEC.json
SPEC.json supplies the human fields (campaign_id, family, start families, restrictions, next_experiment,
exact_check); this script fills budgets, seeds, best side and residuals from the runner outputs
(BATCH_DIR/<sub>/summary.json and starts.jsonl) and recomputes residuals with pool.float_residuals.
"""
import glob
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pool import float_residuals, cfg_arrays  # noqa: E402


def main():
    bdir, specf = sys.argv[1], sys.argv[2]
    spec = json.load(open(specf, encoding='utf-8'))
    subs = []
    best = None
    near_best = None
    total_starts = 0
    total_min = 0
    for sfile in sorted(glob.glob(os.path.join(bdir, '*', 'summary.json'))):
        s = json.load(open(sfile, encoding='utf-8'))
        sub = os.path.basename(os.path.dirname(sfile))
        nmin = 0
        nok = 0
        for line in open(os.path.join(os.path.dirname(sfile), 'starts.jsonl'), encoding='utf-8'):
            r = json.loads(line)
            nmin += r['stats']['minimizations']
            if r.get('ok'):
                nok += 1
                key = r.get('L_slp', r['L_repaired'])
                if best is None or key < best[0].get('L_slp', best[0]['L_repaired']):
                    best = (r, sub)
            elif r.get('near'):
                if near_best is None or r['near']['L_after_dilation_repair'] < near_best[0]['near']['L_after_dilation_repair']:
                    near_best = (r, sub)
        total_starts += s['starts_done']
        total_min += nmin
        subs.append({'sub_run': sub, 'seed': s['seed'], 'start_family': s['family'], 'first_start': s['first'], 'starts_done': s['starts_done'],
                     'starts_feasible': nok, 'local_minimizations': nmin, 'wall_seconds': s['wall_seconds'], 'termination': s['termination'],
                     'best_L_repaired': s['best_L_repaired'], 'best_start': s['best_start'], 'params': s['params'], 'L0': s['L0']})
    runner = os.path.join(bdir, 'runner_snapshot.js')
    sha = hashlib.sha256(open(runner, 'rb').read()).hexdigest()
    rec = {'schema_version': 1, 'status': 'EXECUTED', 'campaign_id': spec['campaign_id'], 'family': spec['family'],
           'producer_commit': spec.get('producer_commit'),
           'runner_path': (bdir + '/runner_snapshot.js').replace('\\', '/'), 'runner_sha256_worktree_bytes': sha,
           'seed': [x['seed'] for x in subs], 'start_family': spec['start_family'], 'uses_E1_geometry': False,
           'free_variables': ['all 17 centre coordinates', 'all 17 signed orientations (unrestricted reals; reported folded to [-pi/4,pi/4))', 'container side L (continuation / fixed target)'],
           'imposed_restrictions': spec.get('imposed_restrictions', []),
           'objective': spec['objective'],
           'actual_budget': {'processes': len(subs), 'total_starts': total_starts, 'total_local_minimizations': total_min,
                             'wall_seconds_per_process': [x['wall_seconds'] for x in subs], 'sub_runs': subs},
           'termination_reason': sorted(set(x['termination'] for x in subs)),
           'candidate_paths': spec.get('candidate_paths', []),
           'best_numerical_side': None, 'minimum_wall_residual': None, 'minimum_pair_residual': None,
           'residual_convention': 'nonnegative means feasible. wall = min over 68 vertices of min(x, y, L-x, L-y); pair = min over 136 pairs of max over the 4 edge normals n of the two squares of max(min_B n.v - max_A n.v, min_A n.v - max_B n.v). Floats (discovery), recomputed independently in Python from the 17-significant-digit export after dilation repair.',
           'exact_check': spec.get('exact_check', {'status': 'not_run', 'input_commit': None, 'output_path': None}),
           'independent_audit': {'status': 'not_run', 'commit': None}, 'master_acceptance': 'not_requested',
           'lower_bound_implication': 'none', 'outcome': spec.get('outcome'), 'next_experiment': spec['next_experiment']}
    if best:
        r, sub = best
        cfgb = r.get('config_slp') or r['config']
        L, sq = cfg_arrays(cfgb)
        w, p, worst = float_residuals(L, sq)
        rec['best_numerical_side'] = cfgb['L']
        rec['best_numerical_side_source'] = 'in-line SLP polished configuration (config_slp)' if r.get('config_slp') else 'runner dilation-repaired configuration (config)'
        rec['best_record'] = {'sub_run': sub, 'start': r['start'], 'seed': r['seed'], 'replay': 'node cons_free_search.js --seed %d --family %s --first %d --starts 1 %s' % (r['seed'], r['family'], r['start'], spec.get('replay_flags', ''))}
        rec['minimum_wall_residual'] = w
        rec['minimum_pair_residual'] = p
    if near_best:
        r, sub = near_best
        rec['best_near_feasible_not_a_packing'] = {'sub_run': sub, 'start': r['start'], 'L_target': r['near']['L_target'], 'E': r['near']['E'],
                                                   'residuals_at_target': r['near']['res'], 'L_after_dilation_repair': r['near']['L_after_dilation_repair']}
    for key in ('observations', 'extra'):
        if key in spec:
            rec[key] = spec[key]
    out = os.path.join(bdir, 'campaign.json')
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
        f.write('\n')
    print(out, rec['best_numerical_side'], rec['minimum_wall_residual'], rec['minimum_pair_residual'], total_starts, total_min)


if __name__ == '__main__':
    main()
