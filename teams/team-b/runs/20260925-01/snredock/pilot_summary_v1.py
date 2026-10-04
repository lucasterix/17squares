"""SN-REDOCK part 2, pilot summary and manifest, version pilot_summary_v1 (Python 3 standard library; never -O).

Read-only over the pilot outputs: derives every number from ledger/pilot_ledger.jsonl (hash chain re-verified with the
pinned controller's read_ledger) and the engine records it names; runs no engine, no admission and no stage.
Writes (write-once):
  PILOT_SUMMARY_v1.json   counts per stratum, gate, costs (CPU / summed per-start wall / elapsed), Stage-0 results,
                          descriptive per-arm diagnostics (float, discovery only), retention, S3/S4 flags;
  MANIFEST_pilot_v1.json  sha256 + bytes of every file of this worker directory (except the manifest itself,
                          checkpoint.json and PILOT_REPORT.md, which are hashed in the final reply).
usage: python pilot_summary_v1.py
"""
import glob, hashlib, json, os, statistics as S, sys, time
sys.dont_write_bytecode = True
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pilot_controller_v1 as PC  # noqa: E402  (only read_ledger / cumulative / stratum_counts / gate are used)

LEDGER = os.path.join(HERE, 'ledger', 'pilot_ledger.jsonl')
OUT_S = os.path.join(HERE, 'PILOT_SUMMARY_v1.json')
OUT_M = os.path.join(HERE, 'MANIFEST_pilot_v1.json')
# mutable or later documents are hashed in the worker's final reply instead of here
SKIP = {os.path.abspath(os.path.join(HERE, x)) for x in ('MANIFEST_pilot_v1.json', 'checkpoint.json', 'PILOT_REPORT.md')}


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def dist(xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return None
    return {'n': len(xs), 'min': min(xs), 'median': S.median(xs), 'max': max(xs), 'sum': sum(xs)}


def main():
    if not __debug__:
        raise SystemExit('never run with -O')
    for p in (OUT_S, OUT_M):
        if os.path.exists(p):
            raise SystemExit(f'{os.path.basename(p)} exists; never rewritten')
    t0 = time.process_time()
    ev, problems, _, torn = PC.read_ledger(LEDGER)
    pr = json.load(open(os.path.join(HERE, 'prereg.json'), encoding='utf-8'))
    inv = [e for e in ev if e.get('event') == 'invocation_start']
    stage_end = {e['stage']: e for e in ev if e.get('event') == 'stage_end'}
    gate_ev = [e for e in ev if e.get('event') == 'functionality_gate']
    fz = [e for e in ev if e.get('event') == 'final_limits_frozen']
    te = [e for e in ev if e.get('event') == 'task_end']
    cum = PC.cumulative(ev)
    wall = {}
    for e in ev:
        if e.get('event') == 'start_end' and e.get('cost'):
            c = e['cost']
            wall[e['stage']] = wall.get(e['stage'], 0.0) + (c.get('engine_wall_s') or 0.0) + (c.get('admission_wall_s') or 0.0)
    # recount strata from the ledger with the pinned functions (must equal the logged stage_end counts)
    recount = {}
    for st, sec in (('smoke', 'smoke'), ('stageP', 'stageP')):
        starts = pr[sec]['starts']
        recount[st] = PC.stratum_counts(ev, st, starts, stage_end.get(st, {}).get('unrun', []))
    recount_matches = all(recount[s] == stage_end[s]['counts'] for s in recount if s in stage_end)
    gate_re = PC.gate(recount['stageP'], pr['stageP']['thresholds'])
    arms = {}
    for arm in ('P1', 'P2'):
        a = [e for e in ev if e.get('event') == 'start_end' and e.get('stage') == 'stageP' and e.get('arm') == arm]
        recs = [json.load(open(os.path.join(HERE, *e['record'].split('/')), encoding='utf-8')) for e in a if e.get('record')]
        arms[arm] = {
            'n_start_end': len(a), 'outcomes': dict(Counter(e['outcome'] for e in a)),
            'stop_reasons': dict(Counter(e.get('stop_reason') for e in a)),
            'evals': dist([e.get('evals') for e in a]), 'basin_hopping_steps': dist([e.get('steps') for e in a]),
            'best_found_at_step': dist([r['best']['found_at_step'] for r in recs]),
            'n_best_found_at_step_ge_150': sum(1 for r in recs if r['best']['found_at_step'] >= 150),
            'final_energy_float': dist([float(e['E']) for e in a]),
            'tight_side_float': dist([float(e['tight_side']) for e in a]),
            'engine_cpu_s': dist([e['cost']['engine_cpu_s'] for e in a]),
            'admission_cpu_s': dist([e['cost']['admission_cpu_s'] for e in a]),
            'per_start_wall_s': dist([e['cost']['engine_wall_s'] + e['cost']['admission_wall_s'] for e in a]),
            'L_exact_values': dict(Counter(e.get('L_exact') for e in a)),
            'duplicate_of': dict(Counter((e.get('duplicate_of') or {}).get('of') for e in a)),
            'duplicate_start_of': dict(Counter(e.get('duplicate_start_of') for e in a)),
            'float_class_initial_k': dict(Counter(e['classification_float_initial']['k'] for e in a)),
            'float_class_initial_edges': dict(Counter(e['classification_float_initial']['n_edges'] for e in a)),
            'float_class_best_k': dict(Counter(e['classification_float_best']['k'] for e in a)),
            'float_class_best_edges': dict(Counter(e['classification_float_best']['n_edges'] for e in a)),
            'float_class_best_n_components': dict(Counter(len(e['classification_float_best']['components']) for e in a)),
            'exact_class_k_edges_components': dict(Counter(f"k={e['classification_exact']['k']},edges={e['classification_exact']['n_edges']},"
                                                           f"components={len(e['classification_exact']['components'])}"
                                                           for e in a if e.get('classification_exact'))),
            'retention_copies': sum(len(e.get('retention') or []) for e in a),
            'S3': any(e.get('S3') for e in a), 'S4': any(e.get('S4') for e in a),
        }
        for k in list(arms[arm]):
            if isinstance(arms[arm][k], dict):
                arms[arm][k] = {str(kk): vv for kk, vv in arms[arm][k].items()}
    retained = sorted(os.path.relpath(p, HERE).replace(os.sep, '/') for p in
                      glob.glob(os.path.join(HERE, 'stages', '*', 'FROZEN', '*')) + glob.glob(os.path.join(HERE, 'stages', '*', 'NEAR_U', '*')))
    summary = {
        'tool': 'pilot_summary_v1.py', 'tool_sha256': sha(os.path.abspath(__file__)),
        'ledger': {'path': 'ledger/pilot_ledger.jsonl', 'sha256': sha(LEDGER), 'n_events': len(ev),
                   'integrity_problems': problems, 'torn_tail': bool(torn), 'last_seq': ev[-1]['seq'] if ev else None},
        'invocations': [{k: e.get(k) for k in ('invocation', 't_utc', 'command', 'prereg_sha256', 'pins_verified', 'git', 'node',
                                                'controller_sha256', 'cumulative_before')} for e in inv],
        'stage0': {'outcome': stage_end.get('stage0', {}).get('outcome'), 'results': stage_end.get('stage0', {}).get('results')},
        'final_limits': {k: fz[-1].get(k) for k in ('file', 'sha256', 'max_evals', 'max_steps', 'max_local_iter', 'stageP_run')} if fz else None,
        'counts_logged': {s: stage_end[s]['counts'] for s in ('smoke', 'stageP') if s in stage_end},
        'counts_recomputed_match_logged': recount_matches,
        'unrun': {s: stage_end[s].get('unrun') for s in ('smoke', 'stageP') if s in stage_end},
        'stops': {s: stage_end[s].get('stop') for s in stage_end},
        'gate_logged': gate_ev[-1]['gate'] if gate_ev else None, 'gate_recomputed': gate_re,
        'S2': gate_ev[-1]['S2'] if gate_ev else None,
        'thresholds': pr['stageP']['thresholds'],
        'costs': {'cpu_s_per_stage': cum['stage_cpu'], 'cpu_s_total': cum['total_cpu'], 'elapsed_controller_s': cum['elapsed'],
                  'summed_per_start_wall_s': wall,
                  'controller_process_cpu_s': [e['meter']['controller_cpu'] for e in ev if e.get('event') == 'invocation_end'],
                  'caps': pr['budgets'], 'task_statuses': dict(Counter(e['status'] for e in te)),
                  'spawn_failures': [e['task'] for e in te if e['status'] == 'spawn_failed'],
                  'lingering_killed': sum(e.get('lingering_killed') or 0 for e in te)},
        'stageP_arms': arms,
        'retained_FROZEN_NEAR_U_files': retained,
        'S3_any': any(e.get('S3') for e in ev if 'S3' in e), 'S4_any': any(e.get('S4') for e in ev if 'S4' in e),
        'stop_events': [e['event'] for e in ev if e.get('event', '').startswith('STOP')],
        'labels': 'float quantities are discovery diagnostics only; exact statements are only those of the admitted exact files',
    }
    summary['cpu_s_self'] = time.process_time() - t0
    with open(OUT_S, 'x', encoding='utf-8', newline='\n') as f:
        json.dump(summary, f, indent=1)
        f.write('\n')
    files = []
    for root, dirs, fs in os.walk(HERE):
        dirs[:] = sorted(d for d in dirs if d != '__pycache__')
        for fn in sorted(fs):
            p = os.path.join(root, fn)
            if os.path.abspath(p) in SKIP:
                continue
            files.append({'path': os.path.relpath(p, HERE).replace(os.sep, '/'), 'sha256': sha(p), 'bytes': os.path.getsize(p)})
    man = {'tool': 'pilot_summary_v1.py', 'directory': 'teams/team-b/runs/20260925-01/snredock/', 'n_files': len(files),
           'total_bytes': sum(x['bytes'] for x in files), 'files': files}
    with open(OUT_M, 'x', encoding='utf-8', newline='\n') as f:
        json.dump(man, f, indent=1)
        f.write('\n')
    print(json.dumps({'gate': summary['gate_logged'], 'gate_recomputed': gate_re, 'recount_matches': recount_matches,
                      'costs': summary['costs']['cpu_s_total'], 'manifest_files': len(files)}))
    return 0 if not problems and recount_matches and gate_re == summary['gate_logged'] else 1


if __name__ == '__main__':
    sys.exit(main())
