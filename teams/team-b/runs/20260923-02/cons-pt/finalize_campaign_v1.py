"""Build the campaign record (master schema of campaign.example.json + cons-pt extras) from a finished
pt_runner campaign directory.  usage: python finalize_campaign_v1.py CAMPAIGN_ID [next_experiment text]
Reads campaigns/<id>/{pins.json, spec_p*.json, p*/final.json, p*/polish.jsonl, p*/trace.jsonl};
writes campaigns/<id>/campaign.json (overwrites only its own derived summary; raw outputs untouched)."""
import json, os, sys, glob, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
U_FLOAT = 4.6755300936045509516
cid = sys.argv[1]
nxt = sys.argv[2] if len(sys.argv) > 2 else None
d = os.path.join(HERE, 'campaigns', cid)
pins = json.load(open(os.path.join(d, 'pins.json')))
specs = sorted(glob.glob(os.path.join(d, 'spec_p*.json')))
procs = []
allpol = []
for sp in specs:
    k = os.path.basename(sp)[5:-5]
    spec = json.load(open(sp))
    pdir = os.path.join(d, k)
    fin = json.load(open(os.path.join(pdir, 'final.json')))
    pol = [json.loads(l) for l in open(os.path.join(pdir, 'polish.jsonl'))] if os.path.exists(os.path.join(pdir, 'polish.jsonl')) else []
    for p in pol:
        p['_proc'] = k
    allpol += pol
    c = fin['counters']
    R = len(spec['ladder'])
    acc = {m: [round(c['acc'][m][r] / c['moves'][m][r], 3) if c['moves'][m][r] else None for r in range(R)] for m in c['moves']}
    ulev = [p for p in pol if abs(p['L_out'] - U_FLOAT) < 1e-9]
    procs.append({
        'proc': k, 'seed': spec['seed'], 'sweeps_done': fin['sweeps_done'], 'termination_reason': fin['termination_reason'],
        'wall_seconds': fin['wall_seconds_this_run'], 'quenches': fin['stats']['quenches'], 'energy_evals_in_quenches': fin['stats']['evals'],
        'penalty_distance_evals': fin['stats'].get('penaltyDistEvals', 0), 'seed_rejects': c.get('seedRejects', 0),
        'swap_acceptance_by_pair': [round(a / t, 3) if t else None for a, t in zip(c['swapsAcc'], c['swapsTried'])],
        'swaps_tried_by_pair': c['swapsTried'], 'move_acceptance_by_replica': acc,
        'polishes': c['polishes'], 'polish_skipped_dedup': c['polishSkippedDedup'], 'polish_skipped_dedup_out': c.get('polishSkippedDedupOut', 0),
        'polish_skipped_budget': c['polishSkippedBudget'],
        'best_E_by_replica': fin['bestE'], 'final_E_by_replica': fin['finalE'], 'rng_state_final': fin['rng_state_final'],
        'retention_counts': fin['retention_counts'],
        'U_level_polishes': len(ulev), 'first_U_level_sweep': min([p['sweep'] for p in ulev], default=None),
        'best_polished_side': min([p['L_out'] for p in pol], default=None),
        'runner_provenance': fin['provenance'],
    })
# distinct polished sides (rounded to 1e-9), post-hoc
fam = {}
for p in allpol:
    key = '%.9f' % p['L_out']
    f = fam.setdefault(key, {'L_out_min': p['L_out'], 'count': 0, 'procs': set(), 'min_dist_E1_posthoc': 9, 'nearest_ref_labels': set(), 'first': (p['_proc'], p['sweep'], p['replica'])})
    f['count'] += 1; f['procs'].add(p['_proc'])
    f['min_dist_E1_posthoc'] = min(f['min_dist_E1_posthoc'], p['dist_E1_posthoc'])
    if p.get('label'):
        f['nearest_ref_labels'].add('%s@%.3f' % (p['label']['nearest_ref'], p['label']['dist']))
    if p['L_out'] < f['L_out_min']:
        f['L_out_min'] = p['L_out']
fams = sorted(fam.items(), key=lambda kv: kv[1]['L_out_min'])
best = min(allpol, key=lambda p: p['L_out']) if allpol else None
spec0 = json.load(open(specs[0]))
pen = spec0.get('penalty', {'A': 0})
rec = {
    'schema_version': 1, 'status': 'EXECUTED', 'campaign_id': cid,
    'family': 'B-CONS/cons-pt: parallel tempering over the container side (replica exchange between a ladder of sides) with basin-hopping Metropolis moves on the actual-square SAT overlap energy; SLP polish of low-energy replica states',
    'producer_commit': 'uncommitted cons-pt files on codex/team-b (HEAD 106a8fa at start); executable bytes pinned by sha256 in pins.json',
    'runner_path': 'teams/team-b/runs/20260923-02/cons-pt/' + spec0.get('runner', 'pt_runner_v1.js'),
    'pinned_sha256': pins['pinned_sha256_worktree_bytes_LF'],
    'seed': [p['seed'] for p in procs],
    'start_family': 'each replica: 17 centres i.i.d. uniform in [h, L_r - h]^2 and signed angles i.i.d. uniform in [-pi/4, pi/4), quenched at L_r (independent of E1 and of every known structure)' + ('; basin-penalised seeding (resample while B > 0)' if spec0.get('seedPenalty', {}).get('on') else ''),
    'uses_E1_geometry': bool(pen.get('A', 0) > 0) and 'as one of the repulsive reference structures of the basin penalty only' or 'no (E1 used only for post-hoc distance labels)',
    'free_variables': ['all 17 centre coordinates', 'all 17 signed orientations (unrestricted reals)', 'container side: ladder of fixed sides (swaps move configurations between sides); SLP polish minimises the side freely'],
    'imposed_restrictions': ['none on geometry (no class, tilt bound, contact pattern or symmetry)'] + (['SEARCH BIAS (not a restriction): basin penalty A=%s, d0=%s around %s reference structures' % (pen.get('A'), pen.get('d0'), 'refs_v1.json (135 deduplicated structures of cons-free, cons-assembly, cons-sym and E1)')] if pen.get('A', 0) > 0 else []),
    'ladder': spec0['ladder'], 'temperatures': spec0['temps'], 'energy_mode': spec0.get('energyMode', 'log (v1)'), 'raw_temperatures_thermal_move': spec0['rawTemps'],
    'move_weights': spec0['moveWeights'], 'quench_iterations': spec0['qIter'], 'swap_every_sweeps': spec0['swapEvery'],
    'penalty': pen, 'seed_penalty': spec0.get('seedPenalty'), 'polish_policy': spec0['polish'],
    'actual_budget': {'processes': len(procs), 'deterministic_iteration_budget': 'sweeps per process fixed in spec (%d); no wall-clock limit' % spec0['sweeps'],
                      'sweeps': [p['sweeps_done'] for p in procs], 'wall_seconds': [p['wall_seconds'] for p in procs],
                      'quenches': sum(p['quenches'] for p in procs), 'energy_evaluations_in_quenches': sum(p['energy_evals_in_quenches'] for p in procs),
                      'polishes': sum(p['polishes'] for p in procs)},
    'termination_reason': sorted(set(p['termination_reason'] for p in procs)),
    'per_process': procs,
    'candidate_paths': ['campaigns/%s/%s/polish.jsonl' % (cid, p['proc']) for p in procs] + ['FROZEN/%s_%s.jsonl (only if created)' % (cid, p['proc']) for p in procs] + ['NEAR_U/%s_%s.jsonl (only if created)' % (cid, p['proc']) for p in procs],
    'best_numerical_side': best and best['L_out_str'],
    'best_candidate': best and {'proc': best['_proc'], 'sweep': best['sweep'], 'replica': best['replica'], 'L_minus_Ufloat': best['L_minus_Ufloat'], 'dist_E1_posthoc': best['dist_E1_posthoc'], 'label': best.get('label')},
    'minimum_wall_residual': best and best['min_wall'], 'minimum_pair_residual': best and best['min_pair'],
    'residual_convention': 'float; wall = min over squares of min(x-h, L-x-h, y-h, L-y-h) with h=(|cos|+|sin|)/2 (equals the min over the 68 vertices of the wall slack); pair = min over 136 pairs of max over the 4 edge normals u_i,v_i,u_j,v_j of the separation gap |Delta.n| - (1/2 + (|cos phi|+|sin phi|)/2) = max(min(B)-max(A), min(A)-max(B)); nonnegative = feasible',
    'distinct_polished_sides_posthoc': [{'L_out_rounded_1e-9': k, 'count': v['count'], 'procs': sorted(v['procs']), 'min_dist_E1_posthoc': round(v['min_dist_E1_posthoc'], 4), 'nearest_ref_labels': sorted(v['nearest_ref_labels'])[:6], 'first_(proc,sweep,replica)': v['first']} for k, v in fams],
    'exact_check': {'status': 'see exact/INDEX.json (filled by the exact export step)', 'input_commit': None, 'output_path': 'exact/'},
    'independent_audit': {'status': 'not_run', 'commit': None}, 'master_acceptance': 'not_requested',
    'lower_bound_implication': 'none', 'next_experiment': nxt,
}
json.dump(rec, open(os.path.join(d, 'campaign.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
print(json.dumps({'campaign': cid, 'best': rec['best_numerical_side'], 'n_distinct': len(fams), 'U_level': [p['U_level_polishes'] for p in procs], 'first_U': [p['first_U_level_sweep'] for p in procs],
                  'swap': [p['swap_acceptance_by_pair'] for p in procs], 'retained': [p['retention_counts'] for p in procs]}, indent=0))
for k, v in fams[:12]:
    print(k, v['count'], sorted(v['procs']), round(v['min_dist_E1_posthoc'], 3), sorted(v['nearest_ref_labels'])[:2])
