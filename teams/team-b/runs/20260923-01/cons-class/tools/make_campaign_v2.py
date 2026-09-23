"""cons-class: campaign record builder, version 2 (CONSTRUCTION_RULES_v2 provenance fields).
New file (tools/make_campaign.py, used for C01-M01, is left unchanged).

Usage: python tools/make_campaign_v2.py campaigns/CID SPEC.json
Numerical fields are computed from the sub-batch outputs (starts.jsonl, summary.json); floats are
discovery data only. Adds per batch: sha256 of every executable file used (runner snapshot, exporter,
certify wrapper, master verifier, reference), algorithm version, seeds and RNG convention, deterministic
budgets and termination per sub-batch (wall-clock-limited sub-batches are labelled), retention results.
Writes campaigns/CID/campaign.json only if it does not exist (never overwrites an earlier record).
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def sha(p):
    p = HERE / p
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def main():
    cdir = HERE / sys.argv[1]
    spec = json.loads((HERE / sys.argv[2]).read_text(encoding='utf-8'))
    out = cdir / 'campaign.json'
    if out.exists():
        raise SystemExit('campaign.json exists; refusing to overwrite')
    subs = sorted(p for p in cdir.iterdir() if p.is_dir() and (p / 'starts.jsonl').exists())
    per_sub, best = {}, None
    tot_starts = tot_min = 0
    wall = 0.0
    retained = []
    for s in subs:
        rs = [json.loads(line) for line in open(s / 'starts.jsonl', encoding='utf-8')]
        summ = json.loads((s / 'summary.json').read_text(encoding='utf-8')) if (s / 'summary.json').exists() else {}
        ok = [r for r in rs if r.get('ok')]
        tot_starts += len(rs)
        tot_min += sum(r['stats'].get('minimizations', 0) + ((r.get('meta') or {}).get('prefix_minimizations') or 0) for r in rs)
        wall = max(wall, summ.get('wall_seconds', 0))
        for r in rs:
            retained += r.get('retained', [])
        # caphom phase retentions are listed only in summary.json (retained_files), not in the start records
        for f in summ.get('retained_files', []):
            if not any(x.endswith(f) for x in retained):
                retained.append(f)
        hist = {}
        for r in ok:
            ci = r.get('class_info_slp') or r.get('class_info')
            key = f"{r['L_best']:.7f}|wW={ci['wide_count_W']}|wM={ci['wide_count_M']}"
            hist[key] = hist.get(key, 0) + 1
        sb = min(ok, key=lambda r: r['L_best']) if ok else None
        pref = [r['meta']['L_prefix'] for r in rs if (r.get('meta') or {}).get('L_prefix') is not None]
        term = summ.get('termination')
        per_sub[s.name] = {
            'seed': summ.get('seed'), 'family': summ.get('family'), 'n': summ.get('n'), 'tau': summ.get('tau'),
            'starts_requested': summ.get('starts_requested'), 'first': summ.get('first'),
            'starts_done': len(rs), 'feasible_starts': len(ok), 'termination': term,
            'budget_label': ('wall-clock experiment; prefix-reproducible only' if term == 'wall_time_limit' else
                             'deterministic budget (fixed start list; per-start budgets in params; RNG makeRng(seed, start))'),
            'wall_seconds': summ.get('wall_seconds'), 'params': summ.get('params'),
            'runner_sha256_reported_by_runner': summ.get('runner_sha256'), 'algo_version': summ.get('algo_version'),
            'best_L': sb['L_best'] if sb else None, 'best_start': sb['start'] if sb else None,
            'best_class_info': (sb.get('class_info_slp') or sb.get('class_info')) if sb else None,
            'best_residuals': (sb.get('res_slp') or sb.get('res_repaired')) if sb else None,
            'lowest_10_levels': sorted(hist.items())[:10],
            'free_prefix_min_L (all squares free; not a class packing)': min(pref) if pref else None,
            'demote': summ.get('demote'), 'demoteSets': summ.get('demoteSets'), 'seedcfg': summ.get('seedcfg'),
        }
        if sb and (best is None or sb['L_best'] < best[1]['L_best']):
            best = (s.name, sb)
    snap = 'runner_snapshot.js'
    rec = {
        'schema_version': 1,
        'status': 'EXECUTED',
        'campaign_id': spec['campaign_id'],
        'family': spec.get('family', 'B-CONS/cons-class: wide-count class search N(n,tau) -- LABELLED RESTRICTED EXPERIMENT (designated-narrow classes; not exhaustive)'),
        'restricted_experiment_label': 'cons-class formulation: n DESIGNATED squares restricted to width <= tau (class N(n,tau)); a labelled restricted experiment, not an accepted constraint; nothing here is exhaustive',
        'producer_commit': spec.get('producer_commit', 'uncommitted worktree on codex/team-b (spawner commits); runner snapshot + sha256 in campaign dir'),
        'runner_path': f'teams/team-b/runs/20260923-01/cons-class/{Path(sys.argv[1]).as_posix()}/{snap}',
        'runner_sha256': (cdir / 'runner_sha256.txt').read_text().strip() if (cdir / 'runner_sha256.txt').exists() else None,
        'runner_version_source': spec.get('runner_version_source'),
        'algorithm_version': spec.get('algorithm_version'),
        'pinned_executables_sha256': {
            'runner_snapshot.js': sha(Path(sys.argv[1]) / snap),
            'runner/exact_class.py (exporter)': sha('runner/exact_class.py'),
            'runner/certify.py (export + verifier wrapper)': sha('runner/certify.py'),
            'inputs/verify_rational_packing.py (master verifier, from ba22bc4)': sha('inputs/verify_rational_packing.py'),
            'inputs/reference_U.json': sha('inputs/reference_U.json'),
            ('tools/launch_v2.sh' if (cdir / 'pinned_hashes.txt').exists() else 'tools/launch.sh (v1 launcher)'): sha('tools/launch_v2.sh' if (cdir / 'pinned_hashes.txt').exists() else 'tools/launch.sh'),
            'tools/make_campaign_v2.py': sha('tools/make_campaign_v2.py'),
        },
        'seed': {k: v['seed'] for k, v in per_sub.items()},
        'rng': 'per start k: makeRng(seed, k) = xoshiro128** seeded by splitmix32 (seedA = seed, seedB = k); v2 records log the initial state words (rng_init)',
        'start_family': spec.get('start_family'),
        'uses_E1_geometry': spec.get('uses_E1_geometry', False),
        'independence_note': 'This worker is NOT an independent-of-E1 formulation (it may seed from E1/E1V and pools). ' + spec.get('independence_extra', ''),
        'free_variables': spec.get('free_variables', ['all centre coordinates', 'signed angles of the 17-n free squares (unrestricted)',
                                                      'phi of the n designated-narrow squares (theta = TCAP sin phi)', 'designation (label swaps, where enabled)', 'container side']),
        'imposed_restrictions': spec.get('imposed_restrictions'),
        'actual_budget': {'wall_seconds_max_process': wall, 'processes': len(subs), 'starts': tot_starts, 'local_minimizations_incl_prefix': tot_min},
        'termination_reason': {k: v['termination'] for k, v in per_sub.items()},
        'budget_labels': {k: v['budget_label'] for k, v in per_sub.items()},
        'commands': (cdir / 'commands.txt').read_text().splitlines() if (cdir / 'commands.txt').exists() else None,
        'per_sub_batch': per_sub,
        'candidate_paths': [f'teams/team-b/runs/20260923-01/cons-class/{Path(sys.argv[1]).as_posix()}/{k}/starts.jsonl' for k in per_sub] + spec.get('extra_candidate_paths', []),
        'best_numerical_side': best[1]['L_best'] if best else None,
        'best_sub_batch': best[0] if best else None,
        'best_start': best[1]['start'] if best else None,
        'minimum_wall_residual': (best[1].get('res_slp') or best[1].get('res_repaired'))['wall'] if best else None,
        'minimum_pair_residual': (best[1].get('res_slp') or best[1].get('res_repaired'))['pair'] if best else None,
        'residual_convention': 'nonnegative means feasible; wall = min over 68 vertices of min(x, y, L-x, L-y); pair = min over 136 pairs of max over the 4 edge normals of max(minB-maxA, minA-maxB); values of the best record after SLP (or dilation repair)',
        'retention': spec.get('retention', {'rule': 'CONSTRUCTION_RULES_v2 s.1 (runner v2 retention path at every stage)', 'retained_files': retained,
                                             'apparent_improvements': sum(1 for x in retained if 'FROZEN' in x.split('/')[0]),
                                             'near_threshold': sum(1 for x in retained if 'NEAR_U' in x.split('/')[0])}),
        'exact_check': spec.get('exact_check', {'status': 'not_run', 'input_commit': None, 'output_path': None}),
        'independent_audit': {'status': 'not_run', 'commit': None},
        'master_acceptance': 'not_requested',
        'lower_bound_implication': 'none',
        'outcome': spec.get('outcome'),
        'next_experiment': spec.get('next_experiment'),
    }
    with open(out, 'x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(rec, indent=1) + '\n')
    print(json.dumps({'campaign': spec['campaign_id'], 'best': rec['best_numerical_side'], 'sub': rec['best_sub_batch'], 'starts': tot_starts,
                      'retained': len(retained)}))


if __name__ == '__main__':
    main()
