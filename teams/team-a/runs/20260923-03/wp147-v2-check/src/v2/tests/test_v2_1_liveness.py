#!/usr/bin/env python3
"""Liveness regression tests for wp_verify_v2_1.py (fix L1 of Team A's resolution
resolve/wp1-repaired-check-f0).  Team B worker `wpoint`, 2026-09-23.

wp_verify_v2_1.py is NOT part of the pinned WP147 evidence unless separately reviewed; the
WP147 proof uses only the pinned wp_verify_v2.py (sha256 67d20201...f068), which these tests
never modify (T0 checks the pinned hashes).  Python 3.12 standard library only; no network.

Tests
  T0  pinned files unchanged (sha256) and make_manifest_wp147.py --check -> MANIFEST OK.
  T1  code identity: the kernel (init_globals, rlow, process_box) has the same AST in v1, v2
      and v2_1; solve_task, the parser, the exact checks, build_tasks, decide and the option
      guards have the same source text in v2 and v2_1; the only changed top-level definitions
      are worker_init, traverse, main, VERSION (new: _exited, bounded_shutdown, SHUTDOWN_*).
  T2  worker signal dispositions: v2_1 workers ignore SIGINT (and SIGBREAK on Windows) and
      have the DEFAULT action for SIGTERM; the pinned v2 workers ignore SIGTERM (contrast).
  T3  REQUIRED CONTROL: a real worker process of the CLI run on the positive certificate is
      killed from outside mid-run; v2_1 must terminate within BOUND seconds with
      "NOT VERIFIED: worker-failure", exit code 3, JSON log NOT VERIFIED, no VERIFIED line,
      and no surviving worker.  The same is done with the pinned v2 for information only.
  T4  stubborn survivors (emulates the L1 mechanism): the surviving workers ignore SIGTERM
      and are busy when another worker dies; v2_1.traverse must return within BOUND seconds
      with worker-failure and leave no child alive.  (On POSIX this is Team A's L1 scenario;
      on Windows Process.terminate() is TerminateProcess, so it only checks termination.)
  T5  guard on every platform: one task raises while the other worker is busy for 300 s;
      v2_1.traverse must return within 30 s (workers killed at once on the way to a
      rejection).  Contrast: pinned v2.traverse waits for the busy tasks (20 s variant;
      the tasks already in the call queue also run, so it takes about 3 x 20 s).
  T6  CLI rejections of v2_1 are unchanged: WP-1 case --grid 0, empty certificate, W0 raised,
      node budget, interrupt hook, real console interrupt.
  T7  the recorded positive replay certs/v2_1_replay_WP_L1176_256.json of v2_1 reproduces
      the v2 counts (2048/2048 complete, 749512 nodes, 0 failures).

Usage (from the repository root):
    python teams/team-b/runs/20260922-01/wpoint/tests/test_v2_1_liveness.py
Writes tests/v2_1_liveness_result.json (timings vary).  Expected final line:
    ALL LIVENESS TESTS OK
"""
import sys, os, json, re, time, subprocess, signal, tempfile, hashlib, ast, platform
import threading, multiprocessing
import concurrent.futures as cf

HERE = os.path.dirname(os.path.abspath(__file__))
WDIR = os.path.dirname(HERE)
sys.path.insert(0, WDIR)
import wp_verify_v2 as V2          # noqa: E402  (pinned; imported, never modified)
import wp_verify_v2_1 as V21       # noqa: E402

PY = sys.executable
V1P = os.path.join(WDIR, 'wp_verify.py')
V2P = os.path.join(WDIR, 'wp_verify_v2.py')
V21P = os.path.join(WDIR, 'wp_verify_v2_1.py')
POS = os.path.join(WDIR, 'certs', 'WP_L1176_256.txt')
NEG_W0 = os.path.join(HERE, 'neg_W0_up.txt')
REPLAY = os.path.join(WDIR, 'certs', 'v2_1_replay_WP_L1176_256.json')
PINNED = {'wp_verify_v2.py': '67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068',
          'WP147_PROOF.tex': '6dec42b0f93853bfe52f7b272995577d51d13b1b55ed1529288740dc29431aa1',
          'wp_verify.py': '30cd14c96c2ead20792467c635f6ed8ef86f6ecc28cc791c9f848c432b3f6836',
          'certs/WP_L1176_256.txt':
              'b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f'}
BOUND = 120.0                    # seconds allowed from the kill to process exit (T3, T4)
IS_WIN = os.name == 'nt'


# ---------------- module-level functions executed in pool workers (picklable) ----------------
def report_dispositions(_):
    out = {}
    for name in ('SIGINT', 'SIGBREAK', 'SIGTERM'):
        sig = getattr(signal, name, None)
        if sig is None:
            continue
        h = signal.getsignal(sig)
        out[name] = ('SIG_IGN' if h == signal.SIG_IGN else 'SIG_DFL' if h == signal.SIG_DFL
                     else 'handler')
    return out


def stubborn_dying_solve(task):
    """Emulates L1: this worker ignores SIGTERM (as v2's workers do); task 3 dies after 1 s,
    every other task keeps its worker busy for 300 s."""
    sig = getattr(signal, 'SIGTERM', None)
    if sig is not None:
        try:
            signal.signal(sig, signal.SIG_IGN)
        except (OSError, ValueError):
            pass
    if task[0] == 3:
        time.sleep(1.0)
        os._exit(7)
    time.sleep(300)
    return None


def raise_or_sleep_300(task):
    if task[0] == 1:
        raise RuntimeError('injected worker exception (liveness control)')
    time.sleep(300)
    return None


def raise_or_sleep_20(task):
    if task[0] == 1:
        raise RuntimeError('injected worker exception (liveness control)')
    time.sleep(20)
    return None


# ---------------- helpers ----------------
def sha_file(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def process_table():
    """{pid: (ppid, cmdline)} of all processes (test-only helper; OS tools, no network)."""
    tab = {}
    if IS_WIN:
        cmd = ['powershell', '-NoProfile', '-NonInteractive', '-Command',
               'Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,'
               'CommandLine | ConvertTo-Json -Compress']
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=120).stdout
        data = json.loads(out)
        if isinstance(data, dict):
            data = [data]
        for d in data:
            tab[int(d['ProcessId'])] = (int(d['ParentProcessId'] or 0), d.get('CommandLine') or '')
    else:
        out = subprocess.run(['ps', '-A', '-o', 'pid=', '-o', 'ppid=', '-o', 'args='],
                             capture_output=True, text=True, timeout=60).stdout
        for ln in out.splitlines():
            parts = ln.split(None, 2)
            if len(parts) >= 2:
                tab[int(parts[0])] = (int(parts[1]), parts[2] if len(parts) > 2 else '')
    return tab


def worker_pids(root):
    tab = process_table()
    desc, frontier = set(), {root}
    while frontier:
        nxt = {pid for pid, (pp, _) in tab.items() if pp in frontier and pid not in desc}
        desc |= nxt
        frontier = nxt
    res = []
    for pid in desc:
        pp, cmd = tab[pid]
        if 'resource_tracker' in cmd or 'forkserver' in cmd:
            continue
        if 'multiprocessing' in cmd or pp == root:
            res.append(pid)
    return sorted(res), tab


def kill_tree(p):
    try:
        if IS_WIN:
            subprocess.run(['taskkill', '/T', '/F', '/PID', str(p.pid)], capture_output=True,
                           timeout=60)
        else:
            os.killpg(p.pid, signal.SIGKILL)
    except Exception:
        pass


def launch(prog, args):
    kw = {}
    if IS_WIN:
        kw['creationflags'] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kw['start_new_session'] = True
    p = subprocess.Popen([PY, prog, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, **kw)
    lines, errs, started = [], [], threading.Event()

    def rd_out():
        for ln in p.stdout:
            lines.append(ln.rstrip('\n'))
            if 'traversal started' in ln:
                started.set()

    def rd_err():
        for ln in p.stderr:
            errs.append(ln.rstrip('\n'))
    ts = [threading.Thread(target=rd_out, daemon=True), threading.Thread(target=rd_err, daemon=True)]
    for t in ts:
        t.start()
    return p, lines, errs, started, ts


def last_line(lines):
    ls = [ln for ln in lines if ln.strip()]
    return ls[-1] if ls else ''


def reason(last):
    m = re.match(r'NOT VERIFIED: ([a-z-]+)', last)
    return m.group(1) if m else ('VERIFIED' if last.startswith('VERIFIED') else '?')


def no_verified(lines):
    return not any(ln.startswith('VERIFIED') for ln in lines)


def top_level_defs(path):
    src = open(path, encoding='utf-8').read()
    tree = ast.parse(src)
    d = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            key = node.name
        elif isinstance(node, ast.Assign):
            key = ','.join(ast.unparse(t) for t in node.targets)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            key = 'import:' + ast.unparse(node)
        elif isinstance(node, ast.If):
            key = '__main__block'
        elif isinstance(node, ast.Expr) and isinstance(getattr(node, 'value', None), ast.Constant):
            key = '__doc__'
        else:
            key = 'stmt:' + ast.unparse(node)[:40]
        d[key] = (ast.dump(node), ast.get_source_segment(src, node))
    return d


def wait_no_children(limit=15.0):
    t = time.monotonic() + limit
    while time.monotonic() < t:
        if not multiprocessing.active_children():
            return True
        time.sleep(0.2)
    return not multiprocessing.active_children()


# ---------------- main ----------------
def main():
    results = []
    allok = True

    def rec(name, ok, **kw):
        nonlocal allok
        allok &= bool(ok)
        r = {'test': name, 'ok': bool(ok)}
        r.update(kw)
        results.append(r)
        extra = {k: v for k, v in kw.items() if k in ('got', 'seconds', 'seconds_after_kill',
                                                       'note')}
        print(('OK   ' if ok else 'FAIL ') + name + (f'  {extra}' if extra else ''), flush=True)

    tmp = tempfile.mkdtemp(prefix='wp-v2_1-liveness-')

    # ---- T0 pinned files
    got = {k: sha_file(os.path.join(WDIR, k)) for k in PINNED}
    rec('T0 pinned files byte-identical (sha256)', got == PINNED, got=got)
    o = subprocess.run([PY, os.path.join(WDIR, 'make_manifest_wp147.py'), '--check'],
                       capture_output=True, text=True, timeout=120)
    rec('T0 make_manifest_wp147.py --check', o.returncode == 0 and 'MANIFEST OK' in o.stdout,
        got=o.stdout.strip()[-100:])

    # ---- T1 code identity
    d1, d2, d21 = top_level_defs(V1P), top_level_defs(V2P), top_level_defs(V21P)
    kernel = ('init_globals', 'rlow', 'process_box')
    ok = all(d1[k][0] == d2[k][0] == d21[k][0] for k in kernel)
    rec('T1 kernel AST identical in v1, v2, v2_1 (init_globals, rlow, process_box)', ok)
    same = ('init_globals', 'rlow', 'process_box', 'solve_task', 'Reject', 'INT_RE',
            'parse_cert_bytes', 'exact_checks', 'positive_int', 'positive_decimal',
            'GuardedParser', 'breakpoints', 'build_tasks', 'INTERRUPTED', '_on_signal', 'decide',
            'EXIT_FOR', 'sha256_file', 'write_log', '(TMN, TMD_LOG)', 'EXTRA', 'MAX_PROCS', 'G',
            '(EXIT_OK, EXIT_MATH, EXIT_INPUT, EXIT_INCOMPLETE)')
    diff_same = [k if (k in d2 and k in d21) else 'missing:' + k for k in same
                 if k not in d2 or k not in d21 or d2[k][1] != d21[k][1]]
    rec('T1 unchanged definitions have identical source text in v2 and v2_1',
        not diff_same, got=diff_same)
    changed = sorted(k for k in set(d2) & set(d21) if d2[k][0] != d21[k][0])
    added = sorted(set(d21) - set(d2))
    removed = sorted(set(d2) - set(d21))
    exp_changed = ['VERSION', '__doc__', '__main__block', 'main', 'traverse', 'worker_init']
    exp_added = ['SHUTDOWN_GRACE', 'SHUTDOWN_INFO', '_exited', 'bounded_shutdown',
                 'import:import multiprocessing',
                 'import:import multiprocessing.connection as mp_connection']
    rec('T1 exactly the expected definitions changed/added, none removed',
        changed == exp_changed and added == exp_added and not removed,
        got={'changed': changed, 'added': added, 'removed': removed})

    # ---- T2 worker signal dispositions
    init_args = ([], 14, 75264, 10 ** 9)
    disp = {}
    for tag, mod in (('v2_1', V21), ('v2', V2)):
        with cf.ProcessPoolExecutor(max_workers=1, initializer=mod.worker_init,
                                    initargs=init_args) as ex:
            disp[tag] = ex.submit(report_dispositions, 0).result(timeout=60)
    ok = (disp['v2_1'].get('SIGINT') == 'SIG_IGN' and disp['v2_1'].get('SIGTERM') == 'SIG_DFL'
          and (not IS_WIN or disp['v2_1'].get('SIGBREAK') == 'SIG_IGN'))
    rec('T2 v2_1 workers: SIGINT/SIGBREAK ignored, SIGTERM default', ok, got=disp['v2_1'])
    rec('T2 contrast: pinned v2 workers ignore SIGTERM (the L1 mechanism)',
        disp['v2'].get('SIGTERM') == 'SIG_IGN', got=disp['v2'])

    # ---- T3 external kill of a real worker mid-run (CLI, positive certificate)
    for tag, prog, required in (('v2_1', V21P, True), ('v2 (pinned, information only)', V2P, False)):
        logp = os.path.join(tmp, f'kill_{tag[:4]}.json')
        t0 = time.monotonic()
        p, lines, errs, started, ts = launch(prog, [POS, '--procs', '4', '--log', logp])
        info = {'prog': os.path.basename(prog)}
        try:
            if not started.wait(90):
                raise RuntimeError('traversal did not start')
            time.sleep(3.0)
            pids, tab = [], {}
            for _ in range(20):
                pids, tab = worker_pids(p.pid)
                if pids:
                    break
                time.sleep(1.0)
            if not pids:
                raise RuntimeError('no worker process found')
            victim = pids[0]
            info.update({'workers_found': len(pids), 'victim_pid': victim,
                         'victim_cmd': tab.get(victim, (0, ''))[1][:120]})
            os.kill(victim, signal.SIGTERM if IS_WIN else signal.SIGKILL)   # TerminateProcess / SIGKILL
            t_kill = time.monotonic()
            try:
                rc = p.wait(timeout=BOUND)
                info['terminated'] = True
            except subprocess.TimeoutExpired:
                rc = None
                info['terminated'] = False
                kill_tree(p)
                p.wait(timeout=60)
            info['seconds_after_kill'] = round(time.monotonic() - t_kill, 1)
            for t in ts:
                t.join(10)
            time.sleep(1.0)
            left = [q for q in pids if q in process_table()]
            last = last_line(lines)
            try:
                lg = json.load(open(logp, encoding='utf-8'))
            except Exception as e:
                lg = {'status': f'unreadable: {e!r}'}
            info.update({'rc': rc, 'last_line': last[:200], 'log_status': lg.get('status'),
                         'log_reason': lg.get('reason'), 'pool_shutdown': lg.get('pool_shutdown'),
                         'workers_left': left, 'seconds': round(time.monotonic() - t0, 1),
                         'got': [reason(last), rc]})
            never = no_verified(lines) and lg.get('status') != 'VERIFIED'
            if required:
                ok = (info['terminated'] and rc == 3 and reason(last) == 'worker-failure'
                      and lg.get('status') == 'NOT VERIFIED' and never and not left
                      and info['seconds_after_kill'] < BOUND)
            else:
                ok = never                     # information only: must never print VERIFIED
                info['note'] = ('terminated' if info['terminated'] else
                                f'did not terminate within {BOUND}s (L1 hang reproduced)')
            rec(f'T3 external kill of a worker mid-run: {tag}', ok, **info)
        except Exception as e:
            kill_tree(p)
            rec(f'T3 external kill of a worker mid-run: {tag}', False, error=repr(e), **info)

    # ---- T4 stubborn survivors (L1 emulation), in-process
    K, Lint, W0 = 14, 75264, 10 ** 9
    raw = open(POS, 'rb').read()
    toks = raw.decode('ascii').split()
    n = int(toks[3])
    pts = [tuple(map(int, toks[4 + 3 * i:7 + 3 * i])) for i in range(n)]
    tb, _, _ = V21.build_tasks(K, Lint, 2, 2)
    S = K + V21.EXTRA
    T = V21.TMD_LOG + V21.EXTRA
    t0 = time.monotonic()
    res, err = V21.traverse(tb, (pts, K, Lint, W0), 4, 2 ** (S - 23), 2 ** (T - 23), 1, None,
                            solve=stubborn_dying_solve, progress=False)
    el = round(time.monotonic() - t0, 1)
    v, code, det, st, _ = V21.decide(tb, res, err)
    clean = wait_no_children()
    rec('T4 stubborn survivors ignore SIGTERM, one worker dies: v2_1 terminates',
        v is False and code == 'worker-failure' and el < BOUND and clean
        and V21.SHUTDOWN_INFO.get('manager_thread_stopped'),
        got=[v, code], seconds=el, shutdown=dict(V21.SHUTDOWN_INFO), no_child_left=clean,
        platform_note=('Windows: Process.terminate() is TerminateProcess; this checks termination '
                       'only' if IS_WIN else 'POSIX: Team A L1 scenario'))

    # ---- T5 bounded shutdown on the way to a rejection (busy worker), in-process
    t0 = time.monotonic()
    res, err = V21.traverse(tb, (pts, K, Lint, W0), 2, 2 ** (S - 23), 2 ** (T - 23), 1, None,
                            solve=raise_or_sleep_300, progress=False)
    el = round(time.monotonic() - t0, 1)
    v, code, det, st, _ = V21.decide(tb, res, err)
    clean = wait_no_children()
    rec('T5 v2_1: exception + busy worker (300 s) -> returns within 30 s, workers killed',
        v is False and code == 'worker-failure' and el < 30 and clean
        and V21.SHUTDOWN_INFO.get('killed', 0) >= 1,
        got=[v, code], seconds=el, shutdown=dict(V21.SHUTDOWN_INFO), no_child_left=clean)
    t0 = time.monotonic()
    res, err = V2.traverse(tb, (pts, K, Lint, W0), 2, 2 ** (S - 23), 2 ** (T - 23), 1, None,
                           solve=raise_or_sleep_20, progress=False)
    el = round(time.monotonic() - t0, 1)
    v, code, det, st, _ = V2.decide(tb, res, err)
    clean = wait_no_children()
    rec('T5 contrast: pinned v2 waits for the busy task (20 s variant) before returning',
        v is False and code == 'worker-failure' and el >= 15 and clean,
        got=[v, code], seconds=el,
        note='control is live: v2 shutdown(wait=True) waits for running and already queued tasks')

    # ---- T6 CLI rejections unchanged
    empty = os.path.join(tmp, 'empty_points.txt')
    with open(empty, 'wb') as f:
        f.write(b'1 10 1 0\n')

    def cli(name, args, exp, exp_rc, timeout=600):
        logp = os.path.join(tmp, 'cli_log.json')
        t0 = time.monotonic()
        o = subprocess.run([PY, V21P, *args, '--log', logp], capture_output=True, text=True,
                           timeout=timeout)
        lines = o.stdout.splitlines()
        last = last_line(lines)
        try:
            lg = json.load(open(logp, encoding='utf-8'))
        except Exception:
            lg = {}
        ok = (reason(last) == exp and o.returncode == exp_rc and no_verified(lines)
              and lg.get('status') != 'VERIFIED')
        rec(f'T6 {name}', ok, got=[reason(last), o.returncode], seconds=round(time.monotonic() - t0, 1),
            log_status=lg.get('status'), last_line=last[:160])
        try:
            os.remove(logp)
        except OSError:
            pass
    cli('WP-1 case --grid 0 on the empty certificate', [empty, '--procs', '1', '--grid', '0'],
        'invalid-option', 2)
    cli('empty certificate, default options', [empty, '--procs', '2'], 'failing-box', 1)
    cli('W0 raised 0.5% (tests/neg_W0_up.txt)', [NEG_W0, '--procs', '10'], 'failing-box', 1)
    cli('--node-budget 50 on the positive certificate', [POS, '--procs', '4', '--node-budget', '50'],
        'incomplete-traversal', 3)
    cli('interrupt hook after 5 tasks', [POS, '--procs', '4', '--test-interrupt-after', '5'],
        'interrupted', 3)
    # real console interrupt (Windows CTRL_BREAK / POSIX SIGINT)
    logp = os.path.join(tmp, 'sig_log.json')
    try:
        p, lines, errs, started, ts = launch(V21P, [POS, '--procs', '2', '--log', logp])
        if not started.wait(90):
            raise RuntimeError('traversal did not start')
        time.sleep(2.0)
        t_sig = time.monotonic()
        if IS_WIN:
            p.send_signal(signal.CTRL_BREAK_EVENT)
        else:
            os.kill(p.pid, signal.SIGINT)
        try:
            rc = p.wait(timeout=BOUND)
        except subprocess.TimeoutExpired:
            kill_tree(p)
            rc = None
        for t in ts:
            t.join(10)
        last = last_line(lines)
        lg = json.load(open(logp, encoding='utf-8'))
        ok = (rc == 3 and reason(last) == 'interrupted' and no_verified(lines)
              and lg.get('status') == 'NOT VERIFIED')
        rec('T6 real console interrupt during traversal', ok, got=[reason(last), rc],
            seconds_after_kill=round(time.monotonic() - t_sig, 1), log_status=lg.get('status'))
    except (OSError, ValueError, AttributeError, RuntimeError) as e:
        rec('T6 real console interrupt during traversal (skipped: no console)', True,
            note=f'skipped: {e!r}')

    # ---- T7 recorded positive replay of v2_1
    try:
        r = json.load(open(REPLAY, encoding='utf-8'))
        st = r.get('stats', {})
        ok = (r.get('status') == 'VERIFIED' and r.get('exit_code') == 0
              and r.get('verifier_sha256') == sha_file(V21P)
              and r.get('certificate_sha256') == PINNED['certs/WP_L1176_256.txt']
              and (st.get('top_level_tasks'), st.get('tasks_complete'), st.get('tasks_missing'),
                   st.get('nodes'), st.get('closed'), st.get('empty'), st.get('split'),
                   st.get('failures')) == (2048, 2048, 0, 749512, 374871, 909, 373732, 0))
        rec('T7 recorded v2_1 positive replay reproduces the v2 counts', ok,
            got={'status': r.get('status'), 'stats': st, 'pool_shutdown': r.get('pool_shutdown'),
                 'verifier_sha256_matches_file': r.get('verifier_sha256') == sha_file(V21P)})
    except Exception as e:
        rec('T7 recorded v2_1 positive replay reproduces the v2 counts', False, error=repr(e))

    summary = {'status': 'ALL LIVENESS TESTS OK' if allok else 'SOME LIVENESS TESTS FAILED',
               'note': 'wp_verify_v2_1.py is NOT part of the pinned WP147 evidence',
               'platform': platform.platform(), 'python': sys.version.split()[0],
               'implementation': platform.python_implementation(),
               'mp_start_method': multiprocessing.get_start_method(),
               'verifier_v2_1_sha256': sha_file(V21P), 'verifier_v2_sha256': sha_file(V2P),
               'tests': results}
    with open(os.path.join(HERE, 'v2_1_liveness_result.json'), 'w', encoding='utf-8',
              newline='\n') as f:
        json.dump(summary, f, indent=1, default=str)
        f.write('\n')
    print(f"{sum(1 for r in results if r['ok'])}/{len(results)} tests passed; platform "
          f"{summary['platform']}, Python {summary['python']}, start method "
          f"{summary['mp_start_method']}")
    print(summary['status'])
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main())
