"""Build a campaign record (schema of campaign.example.json, ba22bc4) for one process run.

usage: python make_campaign.py RUN_DIR CAMPAIGN_ID FAMILY_DESCRIPTION NEXT_EXPERIMENT [PARAM_KEY]
Reads RUN_DIR/summary.json and RUN_DIR/results.jsonl written by assembly.js; re-validates the best
configuration with the independent float code of catools.py; writes campaigns/CAMPAIGN_ID.json.
"""
import collections
import hashlib
import json
import sys
from pathlib import Path

import catools

HERE = Path(__file__).resolve().parent
REL = 'teams/team-b/runs/20260923-01/cons-assembly/'


def main():
    run_dir, cid, fam_desc, nxt = sys.argv[1:5]
    pkey = sys.argv[5] if len(sys.argv) > 5 else None
    rd = Path(run_dir).resolve()
    s = json.loads((rd / 'summary.json').read_text(encoding='utf-8'))
    rows = [json.loads(l) for l in (rd / 'results.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    ok = [r for r in rows if r.get('L_best') is not None]
    hist = collections.Counter(round(r['L_best'], 4) for r in ok)
    per = {}
    if pkey:
        for r in ok:
            k = str(r['params'].get(pkey))
            per.setdefault(k, []).append(r['L_best'])
        per = {k: {'starts': len(v), 'best_L': min(v), 'n_below_4.7071': sum(x < 4.70710 for x in v)} for k, v in sorted(per.items())}
    moves = sum(r.get('moves', 0) for r in rows)
    evals = sum(r.get('evals', 0) for r in rows)
    fin = [t for t in s['top'] if isinstance(t.get('L_best'), (int, float))]
    n_nonfinite_top = len(s['top']) - len(fin)
    best = min(fin, key=lambda t: t['L_best']) if fin else None
    val = catools.validate(best['config']) if best else None
    snap = rd.parent / 'runner_snapshot.js'
    rec = {
        'schema_version': 1,
        'status': 'COMPLETED' if s['termination'] != 'running' else 'RUNNING',
        'campaign_id': cid,
        'family': fam_desc,
        'producer_commit': 'base checkout 4ea6138 (codex/team-b); runner not yet committed at run time -> identified by snapshot path + SHA-256',
        'runner_path': REL + 'assembly.js',
        'runner_snapshot': REL + snap.relative_to(HERE).as_posix(),
        'runner_snapshot_sha256': hashlib.sha256(snap.read_bytes()).hexdigest() if snap.exists() else None,
        'seed': {'base_seed': s['base_seed'], 'start_seed_rule': 'mixSeed(base_seed, start_index) in assembly.js',
                 'start_index_range': [s['start_index_first'], s['start_index_next'] - 1]},
        'start_family': s['family'],
        'mode': s.get('mode', 'compress'),
        'uses_E1_geometry': False,
        'free_variables': ['all 17 centre coordinates', 'all 17 signed orientations', 'container side (continuation in L)'],
        'imposed_restrictions': [],
        'restriction_note': 'The family only generates the starting layout; every optimisation step moves all 51 variables freely; no contact graph, angle list, symmetry or pending exclusion (CM9, RP4, FRAME) is imposed.',
        'actual_budget': {'wall_s': s['wall_s'], 'time_limit_s': s['time_limit_s'], 'starts_completed': s['starts_completed'],
                          'starts_failed_or_unsuccessful': s['starts_failed'], 'basin_hopping_moves_total': moves,
                          'penalty_evaluations_total': evals, 'options': s['options'], 'processes': 1, 'node': s['node']},
        'termination_reason': s['termination'],
        'candidate_paths': [REL + (rd / 'summary.json').relative_to(HERE).as_posix()],
        'best_numerical_side': best['L_best'] if best else None,
        'best_start': {'idx': best['idx'], 'seed': best['seed'], 'params': best['params']} if best else None,
        'minimum_wall_residual': val['min_wall_residual_float'] if val else None,
        'minimum_pair_residual': val['min_pair_residual_float'] if val else None,
        'residual_convention': ('nonnegative = feasible (touching allowed). wall = min over the 68 vertices of min(x, y, L-x, L-y); '
                                'pair = max over the 4 edge normals of both squares of max(min(B)-max(A), min(A)-max(B)); '
                                'float values recomputed by catools.validate (vertex-based, independent of the JS formula); '
                                'values of order -1e-11 are float noise of a discovery run, NOT feasibility; feasibility is only claimed for exact exports'),
        'L_best_histogram_rounded_1e-4': {str(k): v for k, v in sorted(hist.items())[:25]},
        'n_starts_below_4.7071': sum(r['L_best'] < 4.70710 for r in ok),
        'per_parameter_best': per,
        'exact_check': {'status': 'not_run', 'input_commit': None, 'output_path': None},
        'independent_audit': {'status': 'not_run', 'commit': None},
        'master_acceptance': 'not_requested',
        'lower_bound_implication': 'none',
        'outcome': 'no_improvement_found' if (best is None or best['L_best'] > 4.6755300936) else 'CANDIDATE_BELOW_U_SEE_FROZEN',
        'next_experiment': nxt,
        'nonfinite_entries_in_retained_top': n_nonfinite_top,
    }
    out = HERE / 'campaigns' / f'{cid}.json'
    out.write_text(json.dumps(rec, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(out.name, rec['best_numerical_side'], rec['actual_budget']['starts_completed'], rec['n_starts_below_4.7071'])


if __name__ == '__main__':
    main()
