#!/usr/bin/env python3
"""resolve/wp1-repaired-check-f0: executes the PRODUCER's wp_verify_v2.py (sha256-checked copy in
object_under_attack/) ONLY as the object under attack, to exhibit exact counterexamples to three
literal sentences of WP147_PROOF.tex (W1, W2, W3) and the platform dependence of one control
claim (L1).  Nothing printed by the producer's program is used as evidence for 147/32.

Own harness.  At most 2 worker processes.  Every child runs in its own session and the whole
group is SIGKILLed on timeout, so no orphaned pool worker survives.  Never run with python -O.

Replay (from the worktree root; about 1-3 minutes):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/resolve/wp1-repaired-check-f0/run_counterexamples.py
Expected last line: "COUNTEREXAMPLE RUN: <k> rows, 0 unexpected"
"""
import contextlib
import hashlib
import io
import json
import multiprocessing
import os
import signal
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.join(HERE, 'object_under_attack')
V2 = os.path.join(OBJ, 'wp_verify_v2.py')
V2_SHA = '67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068'
PY = sys.executable
CDIR = os.path.join(HERE, 'certs')
CERT_A = os.path.join(CDIR, 'A_one_point_w17.txt')    # "2 6 1 1 / 3 3 17"
CERT_B = os.path.join(CDIR, 'B_one_point_w1.txt')     # "2 6 1 1 / 3 3 1"
CERT_C = os.path.join(CDIR, 'C_long_token.txt')       # 5000-digit K

if OBJ not in sys.path:
    sys.path.insert(0, OBJ)
import wp_verify_v2 as m   # noqa: E402  (module import only; main() is guarded)


# --------------------------------------------------- picklable helpers for the in-process modes
def dying_solve(task):
    if task[0] == int(os.environ.get('F0_DIE_AT', '3')):
        os._exit(7)                      # this worker process dies without a result
    return m.solve_task(task)


def init_no_term(pts, K, Lint, W0):
    """Causal control: identical to worker_init except that SIGTERM is NOT ignored."""
    for name in ('SIGINT', 'SIGBREAK'):
        sig = getattr(signal, name, None)
        if sig is not None:
            signal.signal(sig, signal.SIG_IGN)
    m.init_globals(pts, K, Lint, W0)


def mode_die(mutant, secs):
    if mutant:
        m.worker_init = init_no_term
    with open(CERT_B, 'rb') as f:
        K, Lint, W0, pts = m.parse_cert_bytes(f.read())
    tb, _, _ = m.build_tasks(K, Lint, 2, 2)                       # 8 top-level tasks
    S = K + m.EXTRA
    T = m.TMD_LOG + m.EXTRA
    hang = []

    def watchdog():
        hang.append(True)
        for p in multiprocessing.active_children():
            p.kill()                                              # SIGKILL unblocks the join
    tm = threading.Timer(secs, watchdog)
    tm.start()
    t = time.time()
    res, err = m.traverse(tb, (pts, K, Lint, W0), 2, 2 ** (S - 23), 2 ** (T - 23), 1, None,
                          solve=dying_solve, progress=False)
    tm.cancel()
    v, code, det, st, _ = m.decide(tb, res, err)
    print(json.dumps({'hang': bool(hang), 'verdict': v, 'code': code,
                      'returned': len(res), 'seconds': round(time.time() - t, 1)}))


def mode_sigint():
    orig = m.traverse
    seen = []

    def traverse_then_sigint(*a, **k):
        r = orig(*a, **k)
        os.kill(os.getpid(), signal.SIGINT)      # a real SIGINT to the verifier process
        t0 = time.time()
        while not m.INTERRUPTED and time.time() - t0 < 5:
            time.sleep(0.01)
        seen.append([str(s) for s in m.INTERRUPTED])
        return r
    m.traverse = traverse_then_sigint           # main() looks traverse up at call time
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = m.main([CERT_B, '--procs', '1', '--grid', '1', '--tgrid', '1'])
    lines = buf.getvalue().splitlines()
    print(json.dumps({'rc': rc, 'interrupted_recorded': seen,
                      'verified': [ln[:60] for ln in lines if ln.startswith('VERIFIED')]}))


# --------------------------------------------------- orchestration
def run_group(argv, timeout):
    p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                         start_new_session=True)
    try:
        out, errt = p.communicate(timeout=timeout)
        return p.returncode, out, errt, False
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, errt = p.communicate()
        return None, out, errt, True


ROWS = []
UNEXPECTED = []


def row(name, ok, info):
    ROWS.append({'case': name, 'as_expected': ok, 'info': info})
    print(('OK   ' if ok else 'UNEXPECTED ') + name + ' :: ' + info)
    if not ok:
        UNEXPECTED.append(name)


def cli(name, args, expect_verified, expect_rc, timeout=300, extra=None):
    rc, out, errt, to = run_group([PY, V2, *args], timeout)
    lines = [ln for ln in out.splitlines() if ln.strip()]
    ver = [ln for ln in lines if ln.startswith('VERIFIED')]
    nver = [ln for ln in lines if ln.startswith('NOT VERIFIED')]
    ok = (not to) and rc == expect_rc and (bool(ver) == expect_verified)
    if extra is not None:
        ok = ok and extra(lines, errt)
    info = (f'rc={rc} timeout={to} VERIFIED-lines={len(ver)} NOT-VERIFIED-lines={len(nver)} '
            f'last={lines[-1][:110] if lines else "<no stdout>"!r}')
    row(name, ok, info)
    return lines, errt


def main():
    with open(V2, 'rb') as f:
        h = hashlib.sha256(f.read()).hexdigest()
    row('object under attack sha256 = pinned 67d20201...f068', h == V2_SHA, h)
    if h != V2_SHA:
        sys.exit(1)
    os.makedirs(CDIR, exist_ok=True)
    with open(CERT_A, 'w') as f:
        f.write('2 6 1 1\n3 3 17\n')
    with open(CERT_B, 'w') as f:
        f.write('2 6 1 1\n3 3 1\n')
    with open(CERT_C, 'w') as f:
        f.write('1' * 5000 + ' 6 1 0\n')

    # W1: literal "VERIFIED only if total < 17 W0" versus the code's total < nsq*W0
    cli('X1a W1 counterexample: A, --nsq 18, grid 1 tgrid 1 -> VERIFIED although total = 17 W0',
        [CERT_A, '--nsq', '18', '--procs', '1', '--grid', '1', '--tgrid', '1'], True, 0,
        extra=lambda L, e: any('total = 17 (= 17.000000 W0, need < 18)' in x for x in L)
        and any('Hence s_18 >= 6/2^2' in x for x in L))
    cli('X1b W1 counterexample (auditor B43): A, --nsq 18, default grid, --procs 2 -> VERIFIED',
        [CERT_A, '--nsq', '18', '--procs', '2'], True, 0)
    cli('X1c control: A with default nsq 17 -> exact-check-failed, exit 1',
        [CERT_A, '--procs', '1', '--grid', '1', '--tgrid', '1'], False, 1,
        extra=lambda L, e: L[-1].startswith('NOT VERIFIED: exact-check-failed'))
    # W2: literal "VERIFIED only if no interrupt ... occurred"
    cli('X2a W2 counterexample: B, grid 1 tgrid 1, --test-interrupt-after 1 (= N) -> VERIFIED',
        [CERT_B, '--procs', '1', '--grid', '1', '--tgrid', '1', '--test-interrupt-after', '1'], True, 0)
    cli('X2b W2 counterexample (auditor B44): B, default grid, --test-interrupt-after 2048 -> VERIFIED',
        [CERT_B, '--procs', '2', '--test-interrupt-after', '2048'], True, 0)
    rc, out, errt, to = run_group([PY, os.path.abspath(__file__), '--mode', 'sigint'], 120)
    try:
        js = json.loads(out.strip().splitlines()[-1])
    except Exception:
        js = {}
    row('X2c W2 counterexample: real SIGINT delivered to the verifier after traverse() -> VERIFIED, 0',
        (not to) and rc == 0 and js.get('rc') == 0 and js.get('verified')
        and js.get('interrupted_recorded') == [[str(int(signal.SIGINT))]], json.dumps(js))
    # W3: literal "Any other outcome prints NOT VERIFIED: <reason> and exits with a nonzero code"
    cli('X3a W3 counterexample: -h -> exit 0, neither VERIFIED nor NOT VERIFIED',
        ['-h'], False, 0, extra=lambda L, e: not any(x.startswith('NOT VERIFIED') for x in L))
    logp = os.path.join(CDIR, 'C_long_token_log.json')
    cli('X3b W3 counterexample: 5000-digit token -> uncaught ValueError, exit 1, no NOT VERIFIED line',
        [CERT_C, '--procs', '1', '--log', logp], False, 1,
        extra=lambda L, e: (not any(x.startswith('NOT VERIFIED') for x in L)) and 'ValueError' in e)
    try:
        with open(logp) as f:
            st = json.load(f).get('status')
    except Exception as ex:
        st = repr(ex)
    row('X3c information: the --log of X3b is left at status RUNNING (never VERIFIED)',
        st == 'RUNNING', f'status={st}')
    # L1: "a worker that dies -> worker-failure"
    for die_at in ('3', '6'):
        os.environ['F0_DIE_AT'] = die_at                  # inherited by the spawned workers
        for mutant in (False, True):
            tag = ('mutant(no SIGTERM ignore)' if mutant else 'v2 as pinned') + f', task {die_at} dies'
            hangs = accepts = 0
            for rep in range(3):
                rc, out, errt, to = run_group([PY, os.path.abspath(__file__), '--mode',
                                               'die_mutant' if mutant else 'die', '--secs', '20'], 120)
                try:
                    js = json.loads(out.strip().splitlines()[-1])
                except Exception:
                    js = {'parse_error': True, 'rc': rc, 'timeout': to, 'stderr': errt[-200:]}
                hangs += 1 if js.get('hang') else 0
                accepts += 1 if js.get('verdict') is True else 0
                row(f'X4 L1 worker death ({tag}) rep {rep}: never VERIFIED',
                    js.get('verdict') is False and not to, json.dumps(js))
            print(f'   L1 summary {tag}: hangs {hangs}/3 (watchdog 20 s), accepts {accepts}')
            ROWS.append({'case': f'L1 summary {tag}', 'hangs': hangs, 'accepts': accepts})
    with open(os.path.join(HERE, 'run_counterexamples_out.json'), 'w') as f:
        json.dump(ROWS, f, indent=1)
    print(f'COUNTEREXAMPLE RUN: {len([r for r in ROWS if "as_expected" in r])} rows, '
          f'{len(UNEXPECTED)} unexpected')


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == '--mode':
        md = sys.argv[2]
        secs = float(sys.argv[4]) if len(sys.argv) >= 5 else 20.0
        if md == 'sigint':
            mode_sigint()
        elif md in ('die', 'die_mutant'):
            mode_die(md == 'die_mutant', secs)
        sys.exit(0)
    main()
