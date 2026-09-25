"""snredock-pilot-check: were the Stage-0 controls genuinely executed in the pilot invocation? (non-author; stdlib)

For each preregistered Stage-0 task: task_begin/task_end present in the hash-chained ledger with pid, exit, CPU and wall;
its stdout/stderr logs exist; its result file (if any) has the ledger hash, PASS true and was written inside the Stage-0
window; every output file under controls/c1..c4, controls/results and stage0/logs has an mtime inside
[invocation start, Stage-0 end] (none pre-existing).  Also summarises the recorded c2/c4 facts quoted by the report.
Writes pc_controls_v1.json.  Replay: python pc_controls_v1.py
"""
import datetime, hashlib, json, os, sys

if not __debug__:
    raise SystemExit('never run with -O')
HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.normpath(os.path.join(HERE, '..', 'snredock'))


def T(s):
    return datetime.datetime.fromisoformat(s)


def mt(path):
    return datetime.datetime.fromtimestamp(os.stat(path).st_mtime, datetime.timezone.utc)


ev = [json.loads(l) for l in open(os.path.join(SN, 'ledger', 'pilot_ledger.jsonl'), encoding='utf-8')]
pr = json.load(open(os.path.join(SN, 'prereg.json'), encoding='utf-8'))
t0 = T(ev[0]['t_utc'])
s0end = next(e for e in ev if e['event'] == 'stage_end' and e['stage'] == 'stage0')
t1 = T(s0end['t_utc'])
problems, rows = [], []
for task in pr['stage0']['tasks']:
    tid = task['id']
    b = [e for e in ev if e['event'] == 'task_begin' and e['task'] == tid]
    en = [e for e in ev if e['event'] == 'task_end' and e['task'] == tid]
    cr = [e for e in ev if e['event'] == 'control_result' and e['task'] == tid]
    if len(b) != 1 or len(en) != 1 or len(cr) != 1:
        problems.append(f'{tid}: ledger events missing')
        continue
    e = en[0]
    r = {'task': tid, 'pid': b[0]['pid'], 'exit': e['exit'], 'status': e['status'], 'cpu_s': e['cpu_s'], 'wall_s': e['wall_s'], 'PASS': cr[0]['PASS']}
    for lg in (e['stdout'], e['stderr']):
        p = os.path.join(SN, *lg.split('/'))
        if not os.path.exists(p) or not (t0 <= mt(p) <= t1):
            problems.append(f'{tid}: log {lg} missing or outside the Stage-0 window')
    if task.get('result'):
        p = os.path.join(SN, *task['result'].split('/'))
        raw = open(p, 'rb').read()
        r['result_sha256_ok'] = hashlib.sha256(raw).hexdigest() == cr[0]['result_sha256']
        r['result_PASS'] = json.loads(raw).get('PASS') is True
        r['result_mtime_in_window'] = t0 <= mt(p) <= t1
        if not (r['result_sha256_ok'] and r['result_PASS'] and r['result_mtime_in_window']):
            problems.append(f'{tid}: result file inconsistent')
    if not cr[0]['PASS'] or e['cpu_s'] <= 0:
        problems.append(f'{tid}: not passed or zero CPU')
    rows.append(r)
outside = []
nfiles = 0
for sub in ('controls/c1', 'controls/c2', 'controls/c3', 'controls/c4', 'controls/results', 'stage0/logs'):
    for dp, dn, fn in os.walk(os.path.join(SN, *sub.split('/'))):
        for f in fn:
            nfiles += 1
            p = os.path.join(dp, f)
            if not (t0 <= mt(p) <= t1):
                outside.append(os.path.relpath(p, SN).replace(os.sep, '/'))
if outside:
    problems.append(f'{len(outside)} control output files outside the Stage-0 window')
c2 = json.load(open(os.path.join(SN, 'controls', 'results', 'c2_admission.json'), encoding='utf-8'))
c4 = json.load(open(os.path.join(SN, 'controls', 'results', 'c4_bounds.json'), encoding='utf-8'))
out = {'tool': 'pc_controls_v1.py', 'stage0_window_utc': [t0.isoformat(), t1.isoformat()], 'tasks': rows,
       'n_output_files_checked': nfiles, 'files_outside_window': outside[:50],
       'c2_checks': c2.get('checks'), 'c4_checks': c4.get('checks'), 'c4_info': c4.get('info'),
       'problems': problems, 'PASS': not problems}
with open(os.path.join(HERE, 'pc_controls_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps(out, indent=1)[:6000])
sys.exit(0 if not problems else 1)
