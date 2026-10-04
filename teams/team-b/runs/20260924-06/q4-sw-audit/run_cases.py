"""q4-sw-audit: run the master's solver (byte copy) on the seven supplied controls
and the five extra instances.  ONE solver process at a time, hard 60 s wall
timeout per case (subprocess.run(..., timeout=60)).  A cap is INCONCLUSIVE and
is never rerun (resume rule); after a cap no case with more obstacles is run.

Decisions are compared with ORACLE.json (preregistered, hash checked) and every
emitted witness is re-verified by the auditor's own_exact.py (no master code).

Replay: python run_cases.py   (writes run/*, RUNS.json; prints RUNS DONE)
"""
import json, hashlib, pathlib, shutil, subprocess, sys, time
from own_exact import verify_witness, AuditError

HERE = pathlib.Path(__file__).resolve().parent
RUN = HERE / 'run'
CAP = 60
ORACLE_SHA = 'bda41bae3479938cf8b56b962e5e71d0487dcd0d80e29bbf6a85552f33c32672'
CONTROLS = ['empty_container', 'too_small_container', 'four_square_block', 'rotated_only',
            'isolated_quadratic', 'orientation_lens', 'E1V_missing15']
EXTRAS = ['X5_isolated_unequal', 'X2_fr_tangent', 'X1_strip_endpoint', 'X4_strip_negative', 'X3_grid_hole']


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def wjson(p, obj):
    with open(p, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(obj, indent=2) + '\n')


def main():
    if sha(HERE / 'ORACLE.json') != ORACLE_SHA:
        raise AuditError('ORACLE.json changed after preregistration')
    oracle = json.loads((HERE / 'ORACLE.json').read_text(encoding='utf-8'))['instances']
    inputs = json.loads((HERE / 'INPUTS.json').read_text(encoding='utf-8'))
    want = {f['copy']: f['sha256'] for f in inputs['files']}
    RUN.mkdir(exist_ok=True)
    for f in ('solver.py', 'rational_poly.py'):
        src = HERE / 'inputs' / f
        if sha(src) != want['inputs/' + f]:
            raise AuditError('input copy changed: ' + f)
        shutil.copyfile(src, RUN / f)
        if sha(RUN / f) != want['inputs/' + f]:
            raise AuditError('run copy differs: ' + f)
    runs_path = HERE / 'RUNS.json'
    runs = json.loads(runs_path.read_text(encoding='utf-8')) if runs_path.exists() else {'cases': {}}
    runs['oracle_sha256'] = ORACLE_SHA
    runs['solver_sha256'] = sha(RUN / 'solver.py')
    runs['rational_poly_sha256'] = sha(RUN / 'rational_poly.py')
    runs['cap_seconds'] = CAP
    runs['python'] = sys.version.split()[0]
    cap_obstacles = None
    for c in runs['cases'].values():
        if c.get('status') == 'inconclusive':
            cap_obstacles = c['obstacles'] if cap_obstacles is None else min(cap_obstacles, c['obstacles'])
    for name in CONTROLS + EXTRAS:
        inp = HERE / ('inputs/controls/%s.json' % name if name in CONTROLS else 'extra/%s.json' % name)
        inst = json.loads(inp.read_text(encoding='utf-8'))
        m = len(inst['obstacles'])
        prev = runs['cases'].get(name)
        if prev and prev.get('status') in ('feasible', 'infeasible', 'inconclusive', 'implementation_failure'):
            print(name, 'already recorded:', prev['status'], flush=True)
            continue
        if cap_obstacles is not None and m > cap_obstacles:
            runs['cases'][name] = {'status': 'not_run_after_cap', 'obstacles': m}
            wjson(runs_path, runs)
            continue
        out = RUN / (name + '_result.json')
        rec = {'input': inp.relative_to(HERE).as_posix(), 'input_sha256': sha(inp), 'obstacles': m,
               'oracle_claim': oracle[name]['claim']}
        t0 = time.monotonic()
        try:
            p = subprocess.run([sys.executable, '-B', str(RUN / 'solver.py'), str(inp), str(out)],
                               capture_output=True, text=True, timeout=CAP, cwd=str(RUN))
        except subprocess.TimeoutExpired:
            rec.update({'status': 'inconclusive', 'complete': False, 'reason': 'hard 60 s wall cap'})
            cap_obstacles = m if cap_obstacles is None else min(cap_obstacles, m)
        else:
            with open(RUN / (name + '.stdout.txt'), 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(p.stdout + p.stderr)
            if p.returncode:
                rec.update({'status': 'implementation_failure', 'returncode': p.returncode,
                            'stderr_tail': p.stderr[-2000:]})
            else:
                res = json.loads(out.read_text())
                rec.update({'status': res['status'], 'complete': res['complete'], 'stats': res['stats'],
                            'witness': res['witness']})
                if res['witness'] is not None:
                    try:
                        rec['own_witness_check'] = verify_witness(inst, res['witness'])
                    except AuditError as exc:
                        rec['own_witness_check'] = {'admissible': None, 'error': str(exc)}
        rec['wall_seconds_display_only'] = round(time.monotonic() - t0, 3)
        st = rec['status']
        rec['agrees_with_oracle'] = (st == 'feasible' and rec['oracle_claim'] == 'FEASIBLE') or \
                                    (st == 'infeasible' and rec['oracle_claim'] == 'INFEASIBLE')
        if st == 'feasible':
            rec['agrees_with_oracle'] = rec['agrees_with_oracle'] and rec['own_witness_check'].get('admissible') is True
        if name in CONTROLS:
            master = json.loads((HERE / ('inputs/controls/%s_result.json' % name)).read_text(encoding='utf-8'))
            rec['master_status'] = master['status']
            rec['same_status_as_master'] = master['status'] == st
            rec['same_witness_as_master'] = master.get('witness') == rec.get('witness')
            rec['same_stats_as_master'] = master.get('stats') == rec.get('stats')
        runs['cases'][name] = rec
        wjson(runs_path, runs)
        print(name, st, 'oracle', rec['oracle_claim'], 'agree', rec['agrees_with_oracle'],
              rec['wall_seconds_display_only'], 's', flush=True)
    wjson(runs_path, runs)
    print('RUNS DONE')


if __name__ == '__main__':
    main()
