"""DISCOVERY bookkeeping: build campaign/CAMPAIGNS.json (master campaign schema, one record per
batch file) from campaign/<mode>_<family>_s<seed>.json.  Floats only; no mathematical claim.

usage (from teams/team-b/runs/20260923-01/h16):  python discovery/summarize.py
"""
import glob
import json
import math
import os

V = 11689 / 2500
U = 4.67553009360455
RUNNER = 'teams/team-b/runs/20260923-01/h16/discovery/h16search.js'
BASE = 'teams/team-b/runs/20260923-01/h16/'


def rec_for(path):
    d = json.load(open(path, encoding='utf-8'))
    mode, fam, seed = d['mode'], d['family'], d['seed']
    b = d.get('best') or {}
    res = b.get('residuals', {})
    narrow_tilts = [abs(float(q['theta'])) for q in b.get('squares', []) if not q.get('wide')]
    if mode == 'disk':
        family = 'B-CM9X H16 falsification: 16 narrow squares + open disk of radius 1/2 (NOT a packing)'
        restr = ['16 squares with |tilt| <= t_W = asin(W/sqrt2) - pi/4 (width <= W = 2289/2000) by parametrisation',
                 'one open disk of radius 1/2, disjoint from the square interiors, inside the container']
    else:
        family = 'B-CM9X actual m = 1 packing search: 16 narrow squares + one square of width >= W'
        restr = ['squares 1..16: |tilt| <= t_W (width <= W)', 'square 17: tilt in [t_W, pi/2 - t_W] (width >= W)']
    out = {
        'schema_version': 1,
        'status': 'EXECUTED',
        'campaign_id': 'h16-%s-%s-s%d' % (mode, fam, seed),
        'family': family,
        'producer_commit': None,
        'runner_path': RUNNER,
        'replay': 'cd %sdiscovery && node h16search.js %s %s %d 100000 %d %d ../campaign/%s' % (
            BASE, mode, fam, seed, d['hops_per_start'], int(d['seconds_budget']), os.path.basename(path)),
        'seed': seed,
        'start_family': fam,
        'uses_E1_geometry': fam == 'e1derived',
        'free_variables': ['all centre coordinates', 'all signed orientations (within the restriction)',
                           'disk centre' if mode == 'disk' else 'orientation of square 17', 'container side (continuation)'],
        'imposed_restrictions': restr,
        'actual_budget': {'wall_seconds': d.get('wall_seconds'), 'starts_done': d.get('starts_done'),
                          'hops_per_start': d['hops_per_start'], 'lbfgs_iterations': d.get('lbfgs_iterations'),
                          'time_limit_seconds': d['seconds_budget']},
        'termination_reason': d.get('stop'),
        'per_start_best_L': [r.get('L_best') for r in d['runs']],
        'candidate_paths': [BASE + 'campaign/' + os.path.basename(path)],
        'best_numerical_side': d.get('best_L'),
        'best_below_V': d.get('best_below_V'),
        'best_below_U': d.get('best_below_U'),
        'best_max_narrow_tilt_deg': round(math.degrees(max(narrow_tilts)), 3) if narrow_tilts else None,
        'minimum_wall_residual': res.get('wall'),
        'minimum_pair_residual': res.get('pair'),
        'minimum_disk_residual': res.get('disk'),
        'residual_convention': ('nonnegative means feasible. wall = min over squares of the slack of the '
                                'axis bounding box [x -+ w/2, y -+ w/2] to the walls (and of the disk centre to '
                                '[1/2, L-1/2]); pair = min over pairs of max over the four edge normals of '
                                '|d.n| - (1 + |cos dth| + |sin dth|)/2 (SAT gap); disk = min over squares of '
                                '(Euclidean distance from disk centre to the closed square) - 1/2. '
                                'Float residuals of order -1e-11 are float noise of the penalty optimum.'),
        'exact_check': {'status': 'not_run (no candidate at or below V / U)', 'input_commit': None, 'output_path': None},
        'independent_audit': {'status': 'not_run', 'commit': None},
        'master_acceptance': 'not_requested',
        'lower_bound_implication': 'none',
        'next_experiment': ('tilts in (5.79, 9.03] deg forced near the disk (the only range Theorem R3 of '
                            'H16.tex leaves open); longer budgets for random/rows starts'),
    }
    return out


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    paths = sorted(glob.glob(os.path.join(here, 'campaign', '*_s*.json')))
    recs = [rec_for(p) for p in paths]
    summ = {}
    for r in recs:
        mode = r['campaign_id'].split('-')[1]
        fam = r['start_family']
        key = '%s/%s' % (mode, fam)
        if key not in summ or r['best_numerical_side'] < summ[key]['best_L']:
            summ[key] = {'best_L': r['best_numerical_side'], 'campaign_id': r['campaign_id']}
    doc = {
        'note': 'DISCOVERY ONLY (floats). A failed search proves no lower bound and excludes nothing.',
        'V': V, 'U': U,
        'best_L_per_mode_and_family': summ,
        'best_L_disk_mode': min(r['best_numerical_side'] for r in recs if '-disk-' in r['campaign_id']),
        'best_L_sq17_mode': min(r['best_numerical_side'] for r in recs if '-sq17-' in r['campaign_id']),
        'total_wall_seconds': round(sum(r['actual_budget']['wall_seconds'] for r in recs), 1),
        'records': recs,
    }
    with open(os.path.join(here, 'campaign', 'CAMPAIGNS.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(doc, fh, indent=1)
    print('records:', len(recs), ' best disk L = %.7f  best sq17 L = %.7f  total wall s = %.0f' % (
        doc['best_L_disk_mode'], doc['best_L_sq17_mode'], doc['total_wall_seconds']))
    for k in sorted(summ):
        print('  %-16s %.7f  (%s)' % (k, summ[k]['best_L'], summ[k]['campaign_id']))


if __name__ == '__main__':
    main()
