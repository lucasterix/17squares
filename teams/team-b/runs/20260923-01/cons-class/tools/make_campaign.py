"""cons-class: build a campaign record (master schema of campaign.example.json) from a campaign directory.

Usage: python tools/make_campaign.py campaigns/CID SPEC.json
SPEC.json supplies the descriptive fields (campaign_id, family, start_family, imposed_restrictions,
next_experiment, exact_check, ...). Numerical fields are computed from the sub-batch outputs
(starts.jsonl, summary.json). Floats are discovery data only. Writes campaigns/CID/campaign.json.
"""
import json
import sys
from pathlib import Path


def main():
    cdir = Path(sys.argv[1])
    spec = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
    subs = sorted(p for p in cdir.iterdir() if p.is_dir() and (p / 'starts.jsonl').exists())
    per_sub = {}
    best = None
    tot_starts = tot_min = 0
    wall = 0.0
    for s in subs:
        rs = [json.loads(line) for line in open(s / 'starts.jsonl', encoding='utf-8')]
        summ = json.loads((s / 'summary.json').read_text(encoding='utf-8')) if (s / 'summary.json').exists() else {}
        ok = [r for r in rs if r.get('ok')]
        tot_starts += len(rs)
        tot_min += sum(r['stats'].get('minimizations', 0) for r in rs)
        wall = max(wall, summ.get('wall_seconds', 0))
        hist = {}
        for r in ok:
            ci = r.get('class_info_slp') or r.get('class_info')
            key = f"{r['L_best']:.7f}|wW={ci['wide_count_W']}|wM={ci['wide_count_M']}"
            hist[key] = hist.get(key, 0) + 1
        sb = min(ok, key=lambda r: r['L_best']) if ok else None
        per_sub[s.name] = {
            'seed': summ.get('seed'), 'family': summ.get('family'), 'n': summ.get('n'), 'tau': summ.get('tau'),
            'starts_done': len(rs), 'feasible_starts': len(ok), 'termination': summ.get('termination'),
            'wall_seconds': summ.get('wall_seconds'), 'best_L': sb['L_best'] if sb else None,
            'best_start': sb['start'] if sb else None,
            'best_class_info': (sb.get('class_info_slp') or sb.get('class_info')) if sb else None,
            'best_residuals': (sb.get('res_slp') or sb.get('res_repaired')) if sb else None,
            'lowest_10_levels': sorted(hist.items())[:10],
            'demote': summ.get('demote'), 'seedcfg': summ.get('seedcfg'),
        }
        if sb and (best is None or sb['L_best'] < best[1]['L_best']):
            best = (s.name, sb)
    rec = {
        'schema_version': 1,
        'status': 'EXECUTED',
        'campaign_id': spec['campaign_id'],
        'family': spec.get('family', 'B-CONS/cons-class: wide-count class search N(n,tau)'),
        'producer_commit': spec.get('producer_commit', 'uncommitted worktree on codex/team-b (spawner commits); runner snapshot + sha256 in campaign dir'),
        'runner_path': f'teams/team-b/runs/20260923-01/cons-class/{cdir.as_posix()}/runner_snapshot.js',
        'runner_sha256': (cdir / 'runner_sha256.txt').read_text().strip() if (cdir / 'runner_sha256.txt').exists() else None,
        'seed': {k: v['seed'] for k, v in per_sub.items()},
        'start_family': spec.get('start_family'),
        'uses_E1_geometry': spec.get('uses_E1_geometry', False),
        'independence_note': 'This worker is NOT an independent-of-E1 formulation (it may seed from E1/E1V and pools). '
                             + spec.get('independence_extra', ''),
        'free_variables': spec.get('free_variables', ['all centre coordinates', 'signed angles of the 17-n free squares (unrestricted)',
                                                      'phi of the n designated-narrow squares (theta = TCAP sin phi)', 'designation (label swaps)', 'container side']),
        'imposed_restrictions': spec.get('imposed_restrictions'),
        'actual_budget': {'wall_seconds_max_process': wall, 'processes': len(subs), 'starts': tot_starts, 'local_minimizations': tot_min},
        'termination_reason': {k: v['termination'] for k, v in per_sub.items()},
        'commands': (cdir / 'commands.txt').read_text().splitlines() if (cdir / 'commands.txt').exists() else None,
        'per_sub_batch': per_sub,
        'candidate_paths': [f'teams/team-b/runs/20260923-01/cons-class/{cdir.as_posix()}/{k}/starts.jsonl' for k in per_sub] + spec.get('extra_candidate_paths', []),
        'best_numerical_side': best[1]['L_best'] if best else None,
        'best_sub_batch': best[0] if best else None,
        'best_start': best[1]['start'] if best else None,
        'minimum_wall_residual': (best[1].get('res_slp') or best[1].get('res_repaired'))['wall'] if best else None,
        'minimum_pair_residual': (best[1].get('res_slp') or best[1].get('res_repaired'))['pair'] if best else None,
        'residual_convention': 'nonnegative means feasible; wall = min over 68 vertices of min(x, y, L-x, L-y); pair = min over 136 pairs of max over the 4 edge normals of max(minB-maxA, minA-maxB); values of the best record after SLP (or dilation repair)',
        'exact_check': spec.get('exact_check', {'status': 'not_run', 'input_commit': None, 'output_path': None}),
        'independent_audit': {'status': 'not_run', 'commit': None},
        'master_acceptance': 'not_requested',
        'lower_bound_implication': 'none',
        'outcome': spec.get('outcome'),
        'next_experiment': spec.get('next_experiment'),
    }
    (cdir / 'campaign.json').write_text(json.dumps(rec, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'campaign': spec['campaign_id'], 'best': rec['best_numerical_side'], 'sub': rec['best_sub_batch'], 'starts': tot_starts}))


if __name__ == '__main__':
    main()
