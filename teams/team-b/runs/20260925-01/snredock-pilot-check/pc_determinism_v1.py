"""snredock-pilot-check: compare the checker's determinism reruns with the pilot's stored engine records (stdlib; never -O).

The reruns were made (one node process at a time, serially) with the pinned engine and the pilot's own job files:
  node ../snredock/sn_redock_v1.js start ../snredock/stages/stageP/jobs/<ID>.json rerun/<ID>.rerun.json
for the ids drawn in pc_determinism_selection_v1.json.  Every record field must be identical except the run-time
measurements cpu_us and wall_ms.  Usage: python pc_determinism_v1.py <cpu_s P1 rerun> <cpu_s P2 rerun>
Writes pc_determinism_v1.json.
"""
import hashlib, json, os, sys

if not __debug__:
    raise SystemExit('never run with -O')
HERE = os.path.dirname(os.path.abspath(__file__))
SN = os.path.normpath(os.path.join(HERE, '..', 'snredock'))
sel = json.load(open(os.path.join(HERE, 'pc_determinism_selection_v1.json'), encoding='utf-8'))
cpu = {'P1': float(sys.argv[1]), 'P2': float(sys.argv[2])}
RUNTIME = {'cpu_us', 'wall_ms'}
ev = [json.loads(l) for l in open(os.path.join(SN, 'ledger', 'pilot_ledger.jsonl'), encoding='utf-8')]
out = {'tool': 'pc_determinism_v1.py', 'selection': sel, 'results': []}
ok_all = True
for arm in ('P1', 'P2'):
    sid = sel[arm]
    orig_b = open(os.path.join(SN, 'stages', 'stageP', 'records', f'{sid}.json'), 'rb').read()
    new_b = open(os.path.join(HERE, 'rerun', f'{sid}.rerun.json'), 'rb').read()
    le = next(e for e in ev if e['event'] == 'start_end' and e['id'] == sid)
    o, n = json.loads(orig_b), json.loads(new_b)
    diff = sorted(k for k in set(o) | set(n) if k not in RUNTIME and o.get(k) != n.get(k))
    same = not diff
    ok_all = ok_all and same and hashlib.sha256(orig_b).hexdigest() == le['record_sha256']
    out['results'].append({'id': sid, 'orig_sha256': hashlib.sha256(orig_b).hexdigest(), 'ledger_record_sha256': le['record_sha256'],
                           'rerun_sha256': hashlib.sha256(new_b).hexdigest(), 'differing_fields_excluding_runtime': diff,
                           'identical_except_runtime': same, 'E_hex': n['best']['E_hex'], 'evals': n['evals'], 'steps': n['steps'],
                           'stop_reason': n['stop_reason'], 'rigid_zero_overlap': n['rigid_zero_overlap'],
                           'rerun_cpu_s_measured': cpu[arm], 'orig_engine_cpu_s_ledger': le['cost']['engine_cpu_s']})
out['PASS'] = ok_all
out['total_rerun_cpu_s'] = sum(cpu.values())
with open(os.path.join(HERE, 'pc_determinism_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
    f.write('\n')
print(json.dumps(out, indent=1))
sys.exit(0 if ok_all else 1)
