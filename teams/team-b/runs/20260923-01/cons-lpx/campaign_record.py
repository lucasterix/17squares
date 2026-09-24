"""Write a campaign record (master schema campaign.example.json) for a cons-lpx batch.
python campaign_record.py CAMPAIGN_ID KIND CONFIG1.json [CONFIG2.json ...] --exact EXACT_INDEX.json --next "text"
KIND: walk | scan.  Reads the batch JSONL logs referenced by the configs; residual convention stated below."""
import json, sys, os, glob
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESIDUAL = ('nonnegative means feasible (float discovery values): wall residual = min over squares of '
            'x_i-h_i, L-x_i-h_i, y_i-h_i, L-y_i-h_i with h_i=(|cos|+|sin|)/2 (exact support half-width, equivalent to the '
            '4 vertex-wall conditions); pair residual = min over pairs of max over the 8 separating half-axes '
            'sg*<n, a_j-a_i> - (1+|cosD|+|sinD|)/2, which equals max over the 4 edge normals of the projection gap '
            'min(B)-max(A) or min(A)-max(B) (DERIVATION.tex Thm 1, Step 0). Exact certification: exact_lpx.py + master verifier.')


def main():
    args = sys.argv[1:]
    cid, kind = args[0], args[1]
    cfgs, exact_idx, nxt = [], None, None
    k = 2
    while k < len(args):
        if args[k] == '--exact':
            exact_idx = args[k + 1]; k += 2
        elif args[k] == '--next':
            nxt = args[k + 1]; k += 2
        else:
            cfgs.append(args[k]); k += 1
    seeds, budgets, reasons, best, wmin, pmin, cands = [], [], {}, None, None, None, []
    starts_total, hits_total, moves_total = 0, 0, 0
    free, restr, start_family = None, None, None
    for cp in cfgs:
        cfg = json.load(open(cp, encoding='utf-8'))
        seeds.append(cfg['seed'])
        logp = HERE / cfg['out_dir'] / (cfg['campaign_id'] + '.jsonl')
        for line in open(logp, encoding='utf-8'):
            r = json.loads(line)
            t = r.get('type')
            if t == 'start':
                starts_total += 1
                reasons[r['reason']] = reasons.get(r['reason'], 0) + 1
            if t in ('record', 'refined'):
                L = r.get('L', r.get('L_refined'))
                res = r['residuals']
                if best is None or L < best:
                    best = L
                wmin = res['wall'] if wmin is None else min(wmin, res['wall'])
                pmin = res['pair'] if pmin is None else min(pmin, res['pair'])
            if t == 'summary':
                budgets.append({'campaign_id': r['campaign_id'], 'wall_s': r.get('wall_s'), 'moves': r.get('totalMoves'),
                                'lp_solves': (r.get('lp') or {}).get('solves'), 'starts': r.get('starts'),
                                'points': len(r['points']) if 'points' in r else None})
                hits_total += r.get('hits_le_hitL', 0) or 0
                moves_total += r.get('totalMoves', 0) or 0
            if t == 'point':
                budgets.append({'point': r['id'], 'coldStarts': r['coldStarts'], 'seededStarts': r['seededStarts'], 'moves': r['moves']})
                starts_total += r['coldStarts'] + r['seededStarts']
    exact = None
    if exact_idx:
        exact = json.load(open(exact_idx, encoding='utf-8'))
        cands = [e.get('candidate_path') for e in exact if e.get('candidate_path')]
    first = json.load(open(cfgs[0], encoding='utf-8'))
    rec = {
        'schema_version': 1, 'status': 'EXECUTED', 'campaign_id': cid,
        'family': 'B-CONS-LPX: exact fixed-angle branch-LP contact-system walk (parallel tempering in L over branch cells); construction only',
        'producer_commit': 'working tree of codex/team-b (spawner commits); base 904860c',
        'runner_path': 'teams/team-b/runs/20260923-01/cons-lpx/' + ('walk.js' if kind == 'walk' else 'scan.js (+walkcore.js, lpx.js)'),
        'config_paths': ['teams/team-b/runs/20260923-01/cons-lpx/' + Path(c).relative_to(HERE).as_posix() if Path(c).is_absolute() else 'teams/team-b/runs/20260923-01/cons-lpx/' + c for c in cfgs],
        'seed': seeds,
        'start_family': first.get('start', 'random') if kind == 'walk' else 'per grid point: seeded (pool/neighbour transfer) and/or cold random layouts, see configs',
        'uses_E1_geometry': ('E1V angle multiset (exact rational angles of E1V); positions random' if kind == 'walk' else
                             'stratum grid centred on E1 angles; seeds from this worker\'s gate (b) cold-start records where configured'),
        'free_variables': ['all 34 centre coordinates', 'container side L', 'branch (separating half-axis) of every pair'],
        'imposed_restrictions': ['angles fixed to the stratum (exact rational half-angle tangents); narrow squares exactly 0',
                                 'class counts fixed per stratum'],
        'actual_budget': {'batches': budgets, 'starts_total': starts_total, 'moves_total': moves_total},
        'termination_reason': reasons if reasons else 'time budget per config',
        'candidate_paths': ['teams/team-b/runs/20260923-01/cons-lpx/' + c for c in cands],
        'best_numerical_side': best,
        'minimum_wall_residual': wmin, 'minimum_pair_residual': pmin,
        'residual_convention': RESIDUAL,
        'exact_check': {'status': 'run' if exact else 'not_run', 'input_commit': None,
                        'output_path': 'teams/team-b/runs/20260923-01/cons-lpx/' + exact_idx if exact_idx else None,
                        'summary': [{k: e.get(k) for k in ('candidate_path', 'L_float', 'compare_U', 'master_verifier')} for e in (exact or [])]},
        'independent_audit': {'status': 'not_run', 'commit': None},
        'master_acceptance': 'not_requested',
        'lower_bound_implication': 'none',
        'next_experiment': nxt,
    }
    os.makedirs(HERE / 'campaigns', exist_ok=True)
    out = HERE / 'campaigns' / (cid + '.json')
    json.dump(rec, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
    print(out)


if __name__ == '__main__':
    main()
