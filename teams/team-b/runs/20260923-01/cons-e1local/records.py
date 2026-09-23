"""Write campaign records (schema of campaign.example.json) from campaigns/<c>/results.jsonl + meta.json.

Replay: python records.py   (from this directory)  -> campaigns/<c>/campaign_record.json, campaigns/SUMMARY.json
Floats only; the record describes a numerical search.  lower_bound_implication is always "none".
"""
import json, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
U_FLOAT = 4.675530093604551

INFO = {
    'B0-smallkick': ('local-optimality probe: small Gaussian kicks of all 51 variables of E1', 'seeds 5000*s+7, s=1..30, sigma in {1e-4,1e-3,1e-2}', 'none (all 51 variables and L free)'),
    'B1-release1': ('release one E1 contact (pair or square-wall) to a margin, re-optimise, then drop the constraint and re-optimise; disjunction flips at the corner-corner contacts', 'deterministic (no randomness)', 'stage 0 only: one extra constraint (contact margin >= delta or forced separating face); stage 1: none'),
    'B2-release2': ('release two E1 contacts simultaneously, then drop constraints and re-optimise', 'deterministic', 'stage 0 only: two extra margin constraints; stage 1: none'),
    'B3-flip': ('orientation sign flips of tilted squares (theta -> -theta, centres kept) and tilts of axis squares', 'deterministic', 'none'),
    'B4-permute': ('exchange of centres between axis and tilted squares (single and seeded double swaps)', 'rng seed 20260923 for double swaps', 'none'),
    'B5-kick': ('large Gaussian kicks of all centres and angles of E1', 'seeds 1000*s+round(100*sigma), s=1..40', 'none'),
    'B6-rattler': ('relocation of rattler square 9 to seeded random positions/angles; slides of squares 4, 13, 2', 'rng seed 777', 'none'),
    'B7-basinhop': ('basin-hopping chains from E1 (moves: kick sigma in {0.05,0.1,0.15,0.25} / axis-tilted swap + kick 0.02 / flip + kick 0.02; Metropolis T=0.004 on L). DEFECT (recorded, not hidden): xorshift32 seeded with nearby integers made the move-type draw nearly constant per chain, so chain 1 used only swaps+kicks, chain 2 only kicks, chain 3 only flips; corrected in B8', 'rng(seed*100003+step), seeds 7001..7003', 'none'),
    'B8-basinhop-mixed': ('basin-hopping chains from E1, same moves and T as B7, with hashed seeds (rngMix) so move types are mixed', 'rngMix(seed*100003+step), seeds 8001..8003, 100 steps each', 'none'),
    'C1-cluster-angle': ('continuation: common angle of the six equally tilted squares fixed at theta0+delta, delta in [-15,15] deg, step 0.5, warm start', 'deterministic', 'six angles fixed at each step'),
    'C2-sq7-angle': ('continuation: angle of square 7 fixed at theta7+delta, delta in [-15,15] deg, step 0.5, warm start', 'deterministic', 'one angle fixed at each step'),
    'C3-release-continuation': ('continuation: one E1 contact forced open to margin delta in [0,0.4] step 0.02, warm start', 'deterministic', 'one extra margin constraint per step'),
}


def final_of(r):
    if 'final_L' in r:
        st = r['stages'][-1]
        return r['final_L'], st.get('min_wall_residual'), st.get('min_pair_residual'), st.get('dist_E1')
    if 'L' in r:
        return r['L'], r.get('min_wall_residual'), r.get('min_pair_residual'), r.get('dist_E1')
    return None, None, None, None


def main():
    cdir = os.path.join(HERE, 'campaigns')
    summary = {}
    for c in sorted(os.listdir(cdir)):
        f = os.path.join(cdir, c, 'results.jsonl')
        if not os.path.exists(f):
            continue
        rs = [json.loads(l) for l in open(f, encoding='utf-8') if l.strip()]
        meta = json.load(open(os.path.join(cdir, c, 'meta.json'), encoding='utf-8')) if os.path.exists(os.path.join(cdir, c, 'meta.json')) else {}
        fin = [(final_of(r), r['id'], r.get('family')) for r in rs]
        ok = [x for x in fin if x[0][0] is not None]
        failed = len(fin) - len(ok)
        ok.sort(key=lambda x: x[0][0])
        best = ok[0] if ok else None
        values = collections.Counter()
        for (L, w, p, d), _, _ in ok:
            values['%.6f' % (L - U_FLOAT)] += 1
        at_U = sum(1 for (L, w, p, d), _, _ in ok if abs(L - U_FLOAT) < 1e-9)
        below = [x for x in ok if x[0][0] < U_FLOAT]
        wall_s = sum(s.get('wall_s', 0) for s in meta.get('sessions', []))
        stage0 = []
        for r in rs:
            if r.get('stages') and len(r['stages']) > 1 and 'L' in r['stages'][0]:
                stage0.append(r['stages'][0]['L'])
        name, seeds, restr = INFO.get(c, (c, 'see branches.js', 'see branches.js'))
        rec = {
            'schema_version': 1,
            'status': 'COMPLETED' if meta.get('sessions') and meta['sessions'][-1].get('exhausted', 'end' in meta['sessions'][-1]) and 'end' in meta['sessions'][-1] else 'PARTIAL',
            'campaign_id': 'cons-e1local/' + c,
            'family': 'B-CONS labelled LOCAL E1-neighbourhood comparison track: ' + name,
            'producer_commit': None,
            'producer_note': 'runner files uncommitted at run time on base 4ea6138; the spawner commit that adds this directory is the immutable producer; sha256 of runner files recorded per session in meta.json',
            'runner_path': 'teams/team-b/runs/20260923-01/cons-e1local/branches.js (library pack.js)',
            'replay': 'cd teams/team-b/runs/20260923-01/cons-e1local && node branches.js %s --out <fresh dir>' % c,
            'seed': seeds,
            'start_family': 'E1 (archive/legacy_workspace/candidate_data.json, 60-digit data read as doubles) with the listed modification',
            'uses_E1_geometry': True,
            'free_variables': ['all 17 centres', 'all 17 signed orientations', 'container side L'] if not c.startswith('C1') and not c.startswith('C2') else ['all centres', 'all orientations except the fixed ones', 'container side L'],
            'imposed_restrictions': [restr, 'optimizer = feasibility (penalty L-BFGS, only if scaling repair needs kappa>1.02) + SLP (IPM LP on linearised actual constraints, trust region, exact-geometry acceptance with scaling repair so every accepted iterate has all float residuals >= 1e-14); one separating face per pair per LP (randomised among ties)'],
            'actual_budget': {'branches_completed': len(rs), 'branches_failed_to_converge': failed, 'wall_time_s': round(wall_s, 1), 'processes': 1, 'slp_maxit_per_stage': 600, 'sessions': len(meta.get('sessions', []))},
            'termination_reason': 'generator exhausted (all listed branches run)' if meta.get('sessions') and meta['sessions'][-1].get('exhausted', 'end' in meta['sessions'][-1]) and 'end' in meta['sessions'][-1] else 'batch limit reached or in progress; resumable (finished ids skipped)',
            'candidate_paths': ['teams/team-b/runs/20260923-01/cons-e1local/campaigns/%s/results.jsonl' % c, 'teams/team-b/runs/20260923-01/cons-e1local/pool/pool.json'],
            'best_numerical_side': None if not best else repr(best[0][0]),
            'best_L_minus_U_float': None if not best else best[0][0] - U_FLOAT,
            'best_branch': None if not best else best[1],
            'minimum_wall_residual': None if not best else best[0][1],
            'minimum_pair_residual': None if not best else best[0][2],
            'residual_convention': 'nonnegative = feasible (touching allowed). wall residual = min over the 68 vertices of min(x, y, L-x, L-y); pair residual = max over the 4 edge normals of the two squares of max(min(B)-max(A), min(A)-max(B)); reported value = minimum over all walls / all 136 pairs, evaluated in double precision',
            'outcome_counts': {'final_L_equal_U_within_1e-9': at_U, 'final_L_below_U_float': len(below), 'distinct_final_values_L_minus_U_6dp': dict(sorted(values.items(), key=lambda kv: float(kv[0]))[:25])},
            'stage0_constrained_min_L_minus_U': (min(stage0) - U_FLOAT) if stage0 else None,
            'exact_check': {'status': 'pool-level: the 5 best value groups over all B* campaigns were exported exactly (exact/cand_final_rank1..5.json) and passed the master verifier geometry check with comparison_to_reference_U = greater (non-improvements); --require-improvement not run because no numerical candidate had L < U', 'input_commit': None, 'output_path': 'teams/team-b/runs/20260923-01/cons-e1local/exact/verify_final_rank1..5.json'},
            'independent_audit': {'status': 'not_run', 'commit': None},
            'master_acceptance': 'not_requested',
            'lower_bound_implication': 'none',
            'scope': 'LOCAL search near E1; cannot substitute for independent searches far from E1; a failed search excludes nothing',
            'next_experiment': 'none planned inside the E1 neighbourhood (local track saturated at this budget); construction capacity should go to searches far from E1 (cons-free, cons-assembly). Possible local follow-up: exact (algebraic) second-order analysis of the critical cone of E1',
        }
        with open(os.path.join(cdir, c, 'campaign_record.json'), 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(rec, fh, indent=1)
        summary[c] = {'branches': len(rs), 'failed': failed, 'best_L_minus_U': rec['best_L_minus_U_float'], 'best_branch': rec['best_branch'], 'at_U': at_U, 'below_U': len(below), 'wall_s': rec['actual_budget']['wall_time_s'], 'status': rec['status']}
        print(c, summary[c])
    # every branch / step, one line each (TSV): campaign, id, family, final L - U (float), min wall residual, min pair residual, dist_E1
    rows = []
    for c in sorted(os.listdir(cdir)):
        f = os.path.join(cdir, c, 'results.jsonl')
        if not os.path.exists(f):
            continue
        for l in open(f, encoding='utf-8'):
            if not l.strip():
                continue
            r = json.loads(l)
            (L, w, p, d) = final_of(r)
            rows.append('\t'.join([c, r['id'], str(r.get('family')), 'FAILED' if L is None else '%.6e' % (L - U_FLOAT),
                                   '' if w is None else '%.3e' % w, '' if p is None else '%.3e' % p, '' if d is None else '%.4f' % d]))
    with open(os.path.join(cdir, 'ALL_BRANCHES.tsv'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('campaign\tbranch_id\tfamily\tfinal_L_minus_U_float\tmin_wall_residual\tmin_pair_residual\tdist_E1\n')
        fh.write('\n'.join(rows) + '\n')
    with open(os.path.join(cdir, 'SUMMARY.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(summary, fh, indent=1)


if __name__ == '__main__':
    main()
