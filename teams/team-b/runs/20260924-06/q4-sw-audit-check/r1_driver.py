"""q4-sw-audit-check: ONE sandboxed execution of the master's controls.py (or its
R1-repaired variant) with subprocess.run REPLACED by a stub.  The master solver is
never executed: the stub raises TimeoutExpired for the chosen case (simulating the
60 s cap) and otherwise writes that case's expected status as its result.

Usage (called by r1_check.py only): python r1_driver.py <sandbox_dir> <cap_case|none> <log.json>
"""
import json, pathlib, runpy, subprocess, sys

sandbox = pathlib.Path(sys.argv[1]).resolve()
cap_case = sys.argv[2]
log_path = pathlib.Path(sys.argv[3])
EXPECTED = {'empty_container': 'feasible', 'too_small_container': 'infeasible', 'four_square_block': 'infeasible',
            'rotated_only': 'feasible', 'isolated_quadratic': 'feasible', 'orientation_lens': 'infeasible',
            'E1V_missing15': 'feasible'}
calls = []


def fake_run(args, **kw):
    name = pathlib.Path(args[3]).stem
    n_obs = len(json.loads(pathlib.Path(args[3]).read_text())['obstacles'])
    calls.append({'case': name, 'obstacles': n_obs, 'timeout': kw.get('timeout'), 'solver_arg': pathlib.Path(args[2]).name})
    if name == cap_case:
        raise subprocess.TimeoutExpired(args, kw.get('timeout'))
    pathlib.Path(args[4]).write_text(json.dumps({'status': EXPECTED[name], 'complete': True, 'witness': None,
                                                 'stats': {'stub': True}}) + '\n')
    return subprocess.CompletedProcess(args, 0, stdout='stub\n', stderr='')


subprocess.run = fake_run
sys.path.insert(0, str(sandbox))
err = None
try:
    runpy.run_path(str(sandbox / 'controls.py'), run_name='__main__')
except BaseException as exc:          # recorded, then re-raised after logging
    err = repr(exc)
summary_path = sandbox / 'CONTROL_SUMMARY.json'
summary = json.loads(summary_path.read_text()) if summary_path.exists() else None
with open(log_path, 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(json.dumps({'cap_case': cap_case, 'calls': calls, 'error': err, 'summary_controls':
                         None if summary is None else summary['controls']}, indent=1) + '\n')
if err:
    raise SystemExit('driver error: ' + err)
