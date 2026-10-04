"""cons-infl: write a campaign record (schema of ba22bc4:research/master/open-search-20260923/campaign.example.json)
from a spec JSON plus the runner outputs.  The spec supplies the fixed text fields; this tool fills measured fields
(actual budget, best numerical side, residuals, retained records) from the files, so numbers are never hand-typed.
Usage: python tools/campaign_record_v1.py SPEC.json OUT.json
SPEC keys: campaign_id, family, runner_path, runner_files (list), seed, start_family, free_variables,
  imposed_restrictions, termination_reason, sub_runs: [{name, dir, kind: 'gr'|'baseline'|'slp'}], retained_globs,
  exact_check, next_experiment, observations, extra (optional)
"""
import glob, hashlib, json, os, sys

U_FLOAT = 4.675530093604551


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def load(p):
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]


def main(spec_path, out):
    S = json.load(open(spec_path, encoding='utf-8'))
    subs, best, bestrec = [], None, None
    for sr in S['sub_runs']:
        f = os.path.join(sr['dir'], 'starts.jsonl' if sr['kind'] != 'slp' else sr.get('file', 'slp.jsonl'))
        R = load(f)
        summ = os.path.join(sr['dir'], 'summary.json')
        sm = json.load(open(summ, encoding='utf-8')) if os.path.exists(summ) and sr['kind'] != 'slp' else None
        if sr['kind'] == 'gr':
            key = 'L_repaired'
            info = {'records': len(R), 'ms_total': sum(r['ms'] for r in R),
                    'rw_moves_total': sum(r['counters']['moves'] for r in R), 'rw_calls_total': sum(r['counters']['rw_calls'] for r in R),
                    'wp_cycles_total': sum(r['counters']['wp_cycles'] for r in R), 'wp_cap_hits': sum(1 for r in R if r.get('wp') and r['wp'].get('cap_hit')),
                    'rw_cap_hits': sum(r['counters']['rw_cap_hits'] for r in R)}
        elif sr['kind'] == 'baseline':
            key = 'L_repaired'
            info = {'records': len(R), 'feasible': sum(1 for r in R if r.get('ok')), 'ms_total': sum(r['ms'] for r in R),
                    'local_minimizations_total': sum(r['stats'].get('minimizations', 0) for r in R)}
        else:
            key = 'L_slp'
            info = {'records': len(R), 'ms_total': sum(r.get('ms', 0) for r in R)}
        vals = [(r[key], r) for r in R if r.get(key) is not None and (sr['kind'] != 'baseline' or r.get('ok'))]
        vals.sort(key=lambda t: t[0])
        info.update({'name': sr['name'], 'file': f.replace('\\', '/'), 'file_sha256': sha(f), 'best': vals[0][0] if vals else None,
                     'summary': {k: sm[k] for k in ('algo', 'runner_sha256', 'seed', 'family', 'first', 'starts', 'L0', 'params', 'wall_seconds', 'termination', 'protocol', 'starts_done', 'starts_requested') if sm and k in sm} if sm else None})
        subs.append(info)
        if vals and (best is None or vals[0][0] < best):
            best, bestrec = vals[0][0], (sr, vals[0][1])
    retained = {}
    for g in S.get('retained_globs', []):
        for p in sorted(glob.glob(g)):
            R = load(p)
            retained[p.replace('\\', '/')] = {'records': len(R), 'sha256': sha(p), 'min_side': min((r.get('L_raw', r.get('L_slp', 9)) for r in R), default=None)}
    res = None
    if bestrec:
        r = bestrec[1]
        rr = r.get('res_repaired') or r.get('res_slp')
        res = rr
    rec = {
        'schema_version': 1, 'status': 'EXECUTED', 'campaign_id': S['campaign_id'], 'family': S['family'],
        'producer_commit': S.get('producer_commit', 'uncommitted worktree on codex/team-b (spawner commits); runner sha256 pinned below'),
        'runner_path': S['runner_path'], 'runner_files_sha256': {p: sha(p) for p in S['runner_files']},
        'seed': S['seed'], 'start_family': S['start_family'], 'uses_E1_geometry': False,
        'free_variables': S.get('free_variables', ['all centre coordinates', 'all signed orientations', 'container side (common square side in the unit container)']),
        'imposed_restrictions': S.get('imposed_restrictions', []),
        'actual_budget': {'sub_runs': subs, 'ms_total_all': sum(s['ms_total'] for s in subs)},
        'termination_reason': S['termination_reason'],
        'candidate_paths': [s['file'] for s in subs] + list(retained),
        'best_numerical_side': best, 'best_numerical_side_minus_U_float': (best - U_FLOAT) if best else None,
        'best_record': {'sub_run': bestrec[0]['name'], 'start': bestrec[1].get('start'), 'rank': bestrec[1].get('rank'), 'seed': bestrec[1].get('seed')} if bestrec else None,
        'minimum_wall_residual': res['wall'] if res else None, 'minimum_pair_residual': res['pair'] if res else None,
        'residual_convention': 'floats; unit squares; wall = min over the 68 vertices of min(x, y, L-x, L-y); pair = min over pairs of max over the 4 edge normals of the separation gap max(min B - max A, min A - max B); nonnegative = feasible',
        'retained': retained,
        'exact_check': S.get('exact_check', {'status': 'not_run', 'input_commit': None, 'output_path': None}),
        'independent_audit': {'status': 'not_run', 'commit': None}, 'master_acceptance': 'not_requested',
        'lower_bound_implication': 'none', 'outcome': S.get('outcome', 'no_improvement_found (search outcome only; excludes nothing)'),
        'next_experiment': S.get('next_experiment'), 'observations': S.get('observations', []), 'extra': S.get('extra', {}),
        'record_tool': 'tools/campaign_record_v1.py', 'record_tool_sha256': sha(__file__), 'spec_sha256': sha(spec_path)}
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1); f.write('\n')
    print(json.dumps({'best': best, 'subs': [(s['name'], s['records'], s['best']) for s in subs], 'retained': {k: v['records'] for k, v in retained.items()}}))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
