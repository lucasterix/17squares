"""cons-obst campaign record writer, version make_campaign_v1 (schema of inputs/campaign.example.json).
usage: python tools/make_campaign_v1.py SPEC.json
SPEC.json: {"campaign_id", "family", "runner_path", "runner_files": [paths to hash], "seed", "start_family",
            "uses_E1_geometry", "free_variables", "imposed_restrictions", "result_files": [jsonl], "pool_file",
            "termination_reason", "exact_index", "next_experiment", "extra": {...}, "out": path}
Budget and best side are recomputed from the result files (place_v1/v2 records or cons-free runner records)."""
import json, sys, os, hashlib

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U_FLOAT = 4.675530093604551


def sha(p):
    return hashlib.sha256(open(os.path.join(B, p), 'rb').read()).hexdigest()


def main():
    spec = json.load(open(sys.argv[1]))
    recs = []
    for f in spec['result_files']:
        for l in open(os.path.join(B, f)):
            if l.strip():
                recs.append(json.loads(l))
    evals = sum(r.get('evals', 0) for r in recs)
    mins = sum(r.get('minimizations', r.get('stats', {}).get('minimizations', 0)) for r in recs)
    ms = sum(r.get('ms', 0) for r in recs)
    best, bw, bp, bsrc = None, None, None, None
    for r in recs:
        if r.get('runner', '').startswith('place_'):
            L, w, p = r['final']['L'], r['final']['wall'], r['final']['pair']
            src = r['id']
        else:
            if not r.get('ok'):
                continue
            if 'L_slp' in r:
                L, w, p = r['L_slp'], r['res_slp']['wall'], r['res_slp']['pair']
            else:
                L, w, p = r['L_repaired'], r['res_repaired']['wall'], r['res_repaired']['pair']
            src = '%s-%s-%s' % (r['family'], r['seed'], r['start'])
        if best is None or L < best:
            best, bw, bp, bsrc = L, w, p, src
    rec = {
        'schema_version': 1, 'status': 'EXECUTED', 'campaign_id': spec['campaign_id'], 'family': spec['family'],
        'producer_commit': 'uncommitted worktree on codex/team-b (base 130cce63; spawner commits); executable sha256 pinned below',
        'runner_path': spec['runner_path'], 'runner_files_sha256': {p: sha(p) for p in spec['runner_files']},
        'seed': spec['seed'], 'start_family': spec['start_family'], 'uses_E1_geometry': spec['uses_E1_geometry'],
        'free_variables': spec['free_variables'], 'imposed_restrictions': spec['imposed_restrictions'],
        'actual_budget': {'records': len(recs), 'local_minimizations': mins, 'energy_evaluations_in_lbfgs': evals, 'cpu_ms_sum_of_records': ms,
                          'budget_kind': 'deterministic per-record iteration budgets (no wall-clock limit)',
                          'result_files': {f: sha(f) for f in spec['result_files']}},
        'termination_reason': spec['termination_reason'], 'candidate_paths': spec['result_files'] + ([spec['pool_file']] if spec.get('pool_file') else []),
        'best_numerical_side': best, 'best_numerical_side_minus_U_float': (best - U_FLOAT) if best is not None else None, 'best_record': bsrc,
        'minimum_wall_residual': bw, 'minimum_pair_residual': bp,
        'residual_convention': 'floats; unit squares; wall = min over the 68 vertices of min(x, y, L-x, L-y); pair = min over pairs of max over the 4 edge normals of max(min B - max A, min A - max B); nonnegative = feasible; values given for the best record',
        'exact_check': spec.get('exact_check', {'status': 'not_run', 'input_commit': None, 'output_path': None}),
        'independent_audit': {'status': 'not_run', 'commit': None}, 'master_acceptance': 'not_requested',
        'lower_bound_implication': 'none', 'outcome': spec.get('outcome', 'no_improvement_found (search outcome only; excludes nothing)'),
        'next_experiment': spec['next_experiment'], 'extra': spec.get('extra', {}),
        'record_tool': 'tools/make_campaign_v1.py', 'record_tool_sha256': sha('tools/make_campaign_v1.py'),
    }
    out = os.path.join(B, spec['out'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({'campaign': spec['campaign_id'], 'records': len(recs), 'best': best, 'evals': evals, 'mins': mins, 'cpu_ms': ms}))


if __name__ == '__main__':
    main()
