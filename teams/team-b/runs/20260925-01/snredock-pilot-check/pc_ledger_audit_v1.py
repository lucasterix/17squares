"""snredock-pilot-check: own audit of the raw SN-REDOCK pilot ledger (non-author; Python 3.12 stdlib; never -O).

Reads ONLY (never writes) ../snredock/: ledger/pilot_ledger.jsonl, prereg.json, prereg.sha256, prereg_final_limits.json
(+ .sha256), stages/*/jobs, stages/*/records, stages/*/admission/*_sn_decision.json, controls/results/*.json.
Writes pc_ledger_audit_v1.json in this directory.  Own code throughout; the producer's parser/summariser is not imported.

Checks (explicit raises collect into FAIL entries; the script exits 1 if any check fails):
  L1  hash chain: line i has seq i and prev_sha256 = sha256(line_{i-1} + LF) ('genesis' for i = 0); t_utc monotone
  L2  ordering: prereg written/mtime < first stage CPU; final limits frozen (seq, mtime, written_utc) after the last smoke
      event and before the first Stage-P start; prereg/final-limit hashes unchanged and equal to the ledger values
  L3  final limits recomputed from the ledger's smoke COST events with the preregistered formula
  L4  caps: per-stage CPU, total CPU, elapsed from the final meter and from every metered event; no cap events
  L5  serial tasks (no task_begin while another task is open), no spawn failure, no lingering process
  L6  order/scope: Stage-P and smoke start ids, seeds and caps equal the prereg lists in order; job files match
  L7  recounts per stratum from start_end events; cross-check record/decision file hashes and fields
  L8  CPU accounting: sum of task CPU + controller CPU = invocation CPU
"""
import hashlib, json, math, os, sys, datetime
from fractions import Fraction as F

if not __debug__:
    raise SystemExit('never run with -O')

HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.normpath(os.path.join(HERE, '..', 'snredock'))
FAILS, NOTES = [], []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
    return cond


def sha(b):
    return hashlib.sha256(b).hexdigest()


def shaf(rel):
    with open(os.path.join(SN, *rel.split('/')), 'rb') as f:
        return sha(f.read())


def t(s):
    return datetime.datetime.fromisoformat(s)


def mtime_utc(rel):
    return datetime.datetime.fromtimestamp(os.stat(os.path.join(SN, *rel.split('/'))).st_mtime, datetime.timezone.utc)


out = {'tool': 'pc_ledger_audit_v1.py', 'scope': 'raw-ledger audit of the executed SN-REDOCK pilot (read-only)'}

# ---------------------------------------------------------------- L1 chain
raw = open(os.path.join(SN, 'ledger', 'pilot_ledger.jsonl'), 'rb').read()
out['ledger_sha256'] = sha(raw)
check(raw.endswith(b'\n'), 'ledger does not end with LF')
lines = raw.split(b'\n')[:-1]
ev = []
prev = 'genesis'
for i, ln in enumerate(lines):
    e = json.loads(ln.decode('utf-8'))
    check(e['seq'] == i, f'seq mismatch at line {i}')
    check(e['prev_sha256'] == prev, f'chain broken at line {i}')
    prev = sha(ln + b'\n')
    ev.append(e)
for a, b in zip(ev, ev[1:]):
    check(t(b['t_utc']) >= t(a['t_utc']), f"t_utc not monotone at seq {b['seq']}")
out['L1'] = {'n_events': len(ev), 'chain_ok': not FAILS, 'invocations': sorted({e['invocation'] for e in ev})}
check(len(out['L1']['invocations']) == 1, 'more than one invocation in the ledger')

# ---------------------------------------------------------------- L2 ordering
pr_raw = open(os.path.join(SN, 'prereg.json'), 'rb').read()
pr = json.loads(pr_raw)
pr_sha = sha(pr_raw)
fl_raw = open(os.path.join(SN, 'prereg_final_limits.json'), 'rb').read()
fl = json.loads(fl_raw)
fl_sha = sha(fl_raw)
inv = ev[0]
check(inv['event'] == 'invocation_start' and inv['command'] == 'pilot', 'first event is not the pilot invocation start')
check(inv['prereg_sha256'] == pr_sha, 'prereg hash in ledger differs from file')
check(open(os.path.join(SN, 'prereg.sha256'), encoding='utf-8').read().split()[0] == pr_sha, 'prereg.sha256 differs')
check(pr_sha == 'ae0d62fa31e8b0ceb58a575cfe4fe9f52ca9872f06509ebde2f49ad0a4389435', 'prereg hash differs from the producer-reported value')
first_stage = next(e for e in ev if e['event'] == 'stage_begin')
first_task = next(e for e in ev if e['event'] == 'task_begin')
pr_written = t(pr['written_utc'])
pr_mtime = mtime_utc('prereg.json')
check(pr_written < t(inv['t_utc']) and pr_mtime < t(inv['t_utc']), 'prereg.json does not predate the invocation')
fz = [e for e in ev if e['event'] == 'final_limits_frozen']
check(len(fz) == 1, 'final_limits_frozen count != 1')
fz = fz[0]
check(fz['sha256'] == fl_sha, 'final-limit hash in ledger differs from file')
check(open(os.path.join(SN, 'prereg_final_limits.json.sha256'), encoding='utf-8').read().split()[0] == fl_sha, '.sha256 differs')
check(fl['prereg_sha256'] == pr_sha, 'final limits reference another prereg')
smoke_ev = [e for e in ev if e.get('stage') == 'smoke']
sp_begin = [e for e in ev if e.get('stage') == 'stageP' and e['event'] == 'start_begin']
sp_task = next(e for e in ev if e['event'] == 'task_begin' and e['task'].startswith(('P1-', 'P2-')))
check(max(e['seq'] for e in smoke_ev) < fz['seq'] < min(e['seq'] for e in sp_begin), 'freeze not between smoke and Stage P (seq)')
fl_mtime = mtime_utc('prereg_final_limits.json')
check(fl_mtime <= t(sp_task['t_utc']) and t(fl['written_utc']) <= t(sp_task['t_utc']), 'final limits file newer than first Stage-P task')
m_fz = fz['meter']
m_before = ev[fz['seq'] - 1]['meter']
check(m_fz['stage_cpu'].get('stageP') is None, 'Stage-P CPU metered before freeze')
out['L2'] = {'prereg_sha256': pr_sha, 'prereg_written_utc': pr['written_utc'], 'prereg_mtime_utc': pr_mtime.isoformat(),
             'invocation_start_utc': inv['t_utc'], 'first_stage_begin_utc': first_stage['t_utc'], 'first_task_utc': first_task['t_utc'],
             'final_limits_sha256': fl_sha, 'final_limits_written_utc': fl['written_utc'], 'final_limits_mtime_utc': fl_mtime.isoformat(),
             'freeze_seq': fz['seq'], 'last_smoke_seq': max(e['seq'] for e in smoke_ev), 'first_stageP_start_seq': min(e['seq'] for e in sp_begin),
             'first_stageP_task_utc': sp_task['t_utc'], 'stageP_cpu_at_freeze': m_fz['stage_cpu'].get('stageP')}

# ---------------------------------------------------------------- L3 final limits
rule = pr['final_limits_rule']
ceil_ids, min_ids = set(pr['smoke']['ceiling_ids']), set(pr['smoke']['minimal_ids'])
sm_end = {e['id']: e for e in ev if e.get('stage') == 'smoke' and e['event'] == 'start_end'}
cpu_ceil = sum(F(repr(sm_end[i]['cost']['engine_cpu_s'])) for i in ceil_ids)
ev_ceil = sum(sm_end[i]['evals'] for i in ceil_ids)
c_eval = cpu_ceil / ev_ceil
c_start = max(F(repr(sm_end[i]['cost']['engine_cpu_s'])) for i in min_ids)
adm = [e for e in ev if e['event'] == 'admission_cost_sample']
check(len(adm) == 3 and all(a['status'] == 'exited' and a['exit'] == 0 for a in adm), 'admission cost samples incomplete')
c_adm = F(repr(rule['admission_factor'])) * max(F(repr(a['cpu_s'])) for a in adm)
cum_cpu = F(repr(fl['inputs_cost_only']['cum_total_cpu_before_s']))
cum_el = F(repr(fl['inputs_cost_only']['cum_elapsed_before_s']))
check(abs(float(cum_cpu) - m_before['invocation_cpu']) < 1.0 and abs(float(cum_el) - m_before['invocation_elapsed']) < 1.0,
      'freeze cumulative inputs inconsistent with the ledger meter')
B_P = min(F(1800), F(3000) - cum_cpu, F(9, 10) * (F(3600) - cum_el))
b = (F(9, 10) * B_P - 200 * (c_start + c_adm)) / 200
max_evals = min(200000, math.floor(b / c_eval))
max_steps = 200 if max_evals == 200000 else max(1, (200 * max_evals) // 200000)
check((max_evals, max_steps, 1000) == (fl['max_evals'], fl['max_steps'], fl['max_local_iter']), 'final limits do not follow the formula')
check(float(c_eval) == fl['inputs_cost_only']['c_eval_s_per_eval'] or abs(float(c_eval) / fl['inputs_cost_only']['c_eval_s_per_eval'] - 1) < 1e-12,
      'c_eval differs')
# every freeze input is a cost field: evals/cpu of preregistered id sets and admission CPU; outcome fields never read here
out['L3'] = {'c_eval': float(c_eval), 'c_start': float(c_start), 'c_adm': float(c_adm), 'B_P': float(B_P), 'b_per_start': float(b),
             'b_over_c_eval': float(b / c_eval), 'max_evals': max_evals, 'max_steps': max_steps,
             'margin_to_ceiling_factor': float(b / c_eval / 200000),
             'note': 'exact Fraction evaluation of the preregistered formula on the logged cost numbers'}

# ---------------------------------------------------------------- L4 caps
last = ev[-1]['meter']
caps = {'stage0': 600, 'smoke': 600, 'stageP': 1800}
for s, c in caps.items():
    check(last['stage_cpu'][s] <= c, f'{s} over cap')
check(last['invocation_cpu'] <= 3000 and last['invocation_elapsed'] <= 3600, 'total cap exceeded')
mx = {'invocation_cpu': 0, 'invocation_elapsed': 0}
for e in ev:
    m = e.get('meter')
    if m:
        for k in mx:
            mx[k] = max(mx[k], m[k])
        for s, c in caps.items():
            check(m['stage_cpu'].get(s, 0) <= c, f'{s} over cap at seq {e["seq"]}')
bad_ev = [e['event'] for e in ev if e['event'] in ('cap_reached', 'STOP_S1', 'STOP_S3', 'STOP_S4', 'STOP_BUDGET', 'torn_tail_recorded')]
check(not bad_ev, f'stop/cap events present: {bad_ev}')
stages_seen = sorted({e.get('stage') for e in ev if e.get('stage')})
check(set(stages_seen) <= {'stage0', 'smoke', 'stageP'}, f'unexpected stage {stages_seen}')
out['L4'] = {'stage_cpu_s': last['stage_cpu'], 'total_cpu_s': last['invocation_cpu'], 'elapsed_s': last['invocation_elapsed'],
             'controller_cpu_s': last['controller_cpu'], 'max_metered': mx, 'stages_seen': stages_seen,
             'caps_min': {'stage0': 10, 'smoke': 10, 'stageP': 30, 'total': 50, 'elapsed': 60},
             'used_min': {s: round(last['stage_cpu'][s] / 60, 3) for s in caps} | {'total': round(last['invocation_cpu'] / 60, 3),
                                                                                   'elapsed': round(last['invocation_elapsed'] / 60, 3)}}

# ---------------------------------------------------------------- L5 processes
open_task = None
statuses = {}
for e in ev:
    if e['event'] == 'task_begin':
        check(open_task is None, f"task {e['task']} began while {open_task} open")
        open_task = e['task']
    elif e['event'] == 'task_end':
        check(open_task == e['task'], f"task_end {e['task']} does not close {open_task}")
        open_task = None
        k = (e['status'], e['exit'], e.get('lingering_killed'))
        statuses[str(k)] = statuses.get(str(k), 0) + 1
        check(e['status'] != 'spawn_failed', 'spawn failure')
        check(not e.get('lingering_killed'), f"lingering process killed after {e['task']}")
        if e['status'] != 'exited':
            check(e['task'] == 'c4_kill' and e['status'] == 'killed_by_design', f"unexpected status {e['status']} for {e['task']}")
check(open_task is None, 'a task was left open')
out['L5'] = {'task_status_counts': statuses, 'serial': True if open_task is None else False,
             'note': 'the ledger shows strictly serial tasks; the <=2 in-job process limit is a Job Object setting (winjob_v1) exercised by control c4_spawn_two, not visible in the ledger'}

# ---------------------------------------------------------------- L6 order and scope
def starts_check(stage, pre, final_caps):
    begins = [e for e in ev if e.get('stage') == stage and e['event'] == 'start_begin']
    check([e['id'] for e in begins] == [s['id'] for s in pre], f'{stage}: executed order differs from prereg')
    for e, s in zip(begins, pre):
        want_caps = final_caps if s['caps'] == 'FINAL' else s['caps']
        check((e['seedA'], e['seedB'], e['arm'], e['caps']) == (s['seedA'], s['seedB'], s['arm'], want_caps), f"{stage} {s['id']}: seed/arm/caps differ")
        jb = open(os.path.join(SN, *e['job'].split('/')), 'rb').read()
        check(sha(jb) == e['job_sha256'], f"{s['id']}: job hash differs")
        j = json.loads(jb)
        check((j['seedA'], j['seedB'], j['arm'], j['caps'], j['L'], j['pieces_sha256']) ==
              (s['seedA'], s['seedB'], s['arm'], want_caps, pr['target']['search_L'], pr['pieces']['sha256']), f"{s['id']}: job content differs")
    return len(begins)


final_caps = {'max_evals': fl['max_evals'], 'max_steps': fl['max_steps'], 'max_local_iter': fl['max_local_iter']}
nP = starts_check('stageP', pr['stageP']['starts'], final_caps)
nS = starts_check('smoke', pr['smoke']['starts'], None)
alt = [s['id'] for s in pr['stageP']['starts']]
check(alt == [f'P{a}-{i:03d}' for i in range(100) for a in (1, 2)], 'prereg Stage-P list is not the balanced alternating order')
out['L6'] = {'stageP_starts_executed_in_prereg_order': nP, 'smoke_starts_executed_in_prereg_order': nS,
             'final_caps': final_caps, 'extra_starts': 0}

# ---------------------------------------------------------------- L7 recounts
recount = {}
succ_ids = []
fail_stop = {}
p2_best = []
for stage, pre in (('smoke', pr['smoke']['starts']), ('stageP', pr['stageP']['starts'])):
    ends = {e['id']: e for e in ev if e.get('stage') == stage and e['event'] == 'start_end'}
    begun = {e['id'] for e in ev if e.get('stage') == stage and e['event'] == 'start_begin'}
    for s in pre:
        key = f"{stage}:{s.get('stratum', s['arm'])}"
        c = recount.setdefault(key, {'preregistered': 0, 'success': 0, 'success_distinct': 0, 'success_packing_duplicate': 0,
                                     'duplicate_start': 0, 'failure': 0, 'unrun': 0, 'interrupted': 0})
        c['preregistered'] += 1
        e = ends.get(s['id'])
        if e is None:
            c['unrun'] += 1
            c['interrupted'] += s['id'] in begun
            continue
        rb = open(os.path.join(SN, *e['record'].split('/')), 'rb').read()
        check(sha(rb) == e['record_sha256'], f"{s['id']}: record hash differs")
        rec = json.loads(rb)
        check(rec['job']['seedA'] == s['seedA'] and rec['job']['seedB'] == s['seedB'], f"{s['id']}: record seeds differ")
        check(rec['rigid_zero_overlap'] == e['rigid_zero_overlap'] and rec['evals'] == e['evals'] and rec['steps'] == e['steps'],
              f"{s['id']}: ledger/record fields differ")
        check(rec['evals'] <= rec['job']['caps']['max_evals'] and rec['steps'] <= rec['job']['caps']['max_steps'], f"{s['id']}: record exceeds caps")
        zero = rec['best']['E_hex'] == '0000000000000000' and rec['best']['fresh_kernel_bit_equal'] is True
        check(zero == rec['rigid_zero_overlap'], f"{s['id']}: zero flag inconsistent with E bits")
        if e['outcome'] == 'SUCCESS':
            check(rec['rigid_zero_overlap'], f"{s['id']}: success without rigid zero")
            db = open(os.path.join(SN, stage == 'smoke' and 'stages/smoke/admission' or 'stages/stageP/admission', f"{s['id']}_sn_decision.json"), 'rb').read()
            check(sha(db) == e['decision_sha256'], f"{s['id']}: decision hash differs")
            d = json.loads(db)
            check(d['decision'] == 'SUCCESS' and d['forced'] is False and d['synthetic_control'] is False and d['L_exact_le_V'] is True
                  and d['master_verifier']['geometry'] == 'PASS' and d['record_sha256'] == e['record_sha256'], f"{s['id']}: decision not a genuine SUCCESS")
            check(F(d['L_exact']) <= F(11689, 2500), f"{s['id']}: L_exact > V")
            if e.get('duplicate_start_of'):
                c['duplicate_start'] += 1
                continue
            c['success'] += 1
            if e.get('duplicate_of'):
                c['success_packing_duplicate'] += 1
            else:
                c['success_distinct'] += 1
            succ_ids.append((stage, s['id'], d['exact_file']['file'], d['exact_file']['sha256'], d['L_exact']))
        elif e['outcome'] == 'FAILURE':
            c['failure'] += 1
            check(not rec['rigid_zero_overlap'] or e['decision'] != 'SUCCESS', f"{s['id']}: failure with SUCCESS decision")
            if stage == 'stageP':
                fail_stop[rec['stop_reason']] = fail_stop.get(rec['stop_reason'], 0) + 1
                p2_best.append((float(rec['best']['E']), s['id']))
        else:
            c['unrun'] += 1
thr = pr['stageP']['thresholds']
gate = {}
for arm in ('P1', 'P2'):
    c = recount[f'stageP:{arm}']
    gate[arm] = 'PASS' if c['success'] >= thr[arm] else ('FAIL' if c['success'] + c['unrun'] < thr[arm] else 'INCOMPLETE')
g_ev = [e for e in ev if e['event'] == 'functionality_gate'][0]
check(g_ev['gate'] == gate, 'ledger gate differs from own recount')
for arm in ('P1', 'P2'):
    mine = recount[f'stageP:{arm}']
    theirs = g_ev['counts'][arm]
    for k in ('preregistered', 'success', 'success_distinct', 'success_packing_duplicate', 'duplicate_start', 'failure', 'unrun', 'interrupted'):
        check(mine[k] == theirs[k], f'{arm} {k}: own {mine[k]} != ledger {theirs[k]}')
p2_best.sort()
out['L7'] = {'recount': recount, 'gate_own': gate, 'gate_ledger': g_ev['gate'], 'thresholds': thr,
             'stageP_failure_stop_reasons': fail_stop, 'P2_best_E_float': p2_best[:3], 'P2_median_E_float': p2_best[len(p2_best) // 2 - 1: len(p2_best) // 2 + 1],
             'claimed_successes': len(succ_ids)}
json.dump([list(x) for x in succ_ids], open(os.path.join(HERE, 'pc_success_list_v1.json'), 'w', encoding='utf-8', newline='\n'), indent=0)

# ---------------------------------------------------------------- L8 CPU accounting
task_cpu = sum(F(repr(e['cpu_s'])) for e in ev if e['event'] == 'task_end')
ctrl = F(repr(last['controller_cpu']))
tot = F(repr(last['invocation_cpu']))
gap = tot - task_cpu - ctrl
per_stage_task = {}
cur = None
for e in ev:
    if e['event'] == 'stage_begin':
        cur = e['stage']
    if e['event'] == 'task_end':
        per_stage_task[cur] = per_stage_task.get(cur, 0) + e['cpu_s']
wall = {}
for e in ev:
    if e['event'] == 'start_end':
        c = e['cost']
        wall[e['stage']] = wall.get(e['stage'], 0.0) + (c['engine_wall_s'] or 0) + (c['admission_wall_s'] or 0)
out['L8'] = {'sum_task_cpu_s': float(task_cpu), 'controller_cpu_s': float(ctrl), 'invocation_cpu_s': float(tot),
             'unattributed_s': float(gap), 'task_cpu_by_stage_s': per_stage_task, 'summed_per_start_wall_s': wall,
             'note': 'unattributed = aux jobs (git rev-parse/status, node --version) metered in their own jobs before the first task'}
check(F(0) <= gap < F(1), 'CPU accounting gap outside [0, 1) s')

out['FAILS'] = FAILS
out['PASS'] = not FAILS
with open(os.path.join(HERE, 'pc_ledger_audit_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps({'PASS': out['PASS'], 'FAILS': FAILS[:20], 'recount': recount, 'gate': gate, 'L3': out['L3'], 'L4': out['L4']['used_min'], 'L8': out['L8']}, indent=1))
sys.exit(0 if not FAILS else 1)
