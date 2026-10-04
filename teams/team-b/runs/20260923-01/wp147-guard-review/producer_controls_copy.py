#!/usr/bin/env python3
"""[COPY by wp147-guard-review: only WDIR/HERE/OUTDIR and the output path changed]
Regression controls for the WP-1 repair (queue task B-20260923-003).

Runs the repaired programs wp_verify_v2.py and wp_recheck_v2.py on inputs that MUST be
rejected, and checks that each is rejected FOR THE RIGHT REASON (reason code on the final
'NOT VERIFIED: <code>' line and the exit code).  It also re-runs the four WP-1 cases of
research/master/wp-review-20260923/check_cli_objection.py against the frozen v1 programs to
show that the controls are live (v1 must still false-accept them; this file never writes
into research/master).  Python 3.12 standard library only; no network.

Usage (from the repository root or anywhere):
    python teams/team-b/runs/20260922-01/wpoint/tests/test_v2_controls.py [--quick]
Writes tests/v2_controls_result.json (deterministic apart from the 'seconds' fields).
Expected final line: ALL CONTROLS OK
"""
import sys, os, json, re, time, subprocess, signal, tempfile
from fractions import Fraction

OUTDIR = os.path.dirname(os.path.abspath(__file__))   # guard-review copy: results go here
WDIR = os.path.abspath(os.path.join(OUTDIR, '..', '..', '20260922-01', 'wpoint'))
HERE = os.path.join(WDIR, 'tests')
sys.path.insert(0, WDIR)
import wp_verify_v2 as V2          # noqa: E402

PY = sys.executable
V1 = os.path.join(WDIR, 'wp_verify.py')
R1 = os.path.join(WDIR, 'wp_recheck.py')
VV = os.path.join(WDIR, 'wp_verify_v2.py')
RV = os.path.join(WDIR, 'wp_recheck_v2.py')
POS = os.path.join(WDIR, 'certs', 'WP_L1176_256.txt')
POS_SHA = 'b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f'
NEG_W0 = os.path.join(HERE, 'neg_W0_up.txt')


# ---- module-level task functions used for the worker-failure controls (picklable) ----
def raising_solve(task):
    if task[0] == 3:
        raise RuntimeError('injected worker exception (regression control)')
    return V2.solve_task(task)


def dying_solve(task):
    if task[0] == 3:
        os._exit(7)                      # the worker process dies without a result
    return V2.solve_task(task)


def run(prog, args, timeout=900):
    t = time.time()
    p = subprocess.run([PY, prog, *args], capture_output=True, text=True, timeout=timeout)
    last = [ln for ln in p.stdout.splitlines() if ln.strip()]
    return {'rc': p.returncode, 'last': last[-1] if last else '', 'stdout': p.stdout,
            'stderr': p.stderr[-2000:], 'seconds': round(time.time() - t, 1)}


def reason(out):
    m = re.match(r'NOT VERIFIED: ([a-z-]+)', out['last'])
    return m.group(1) if m else ('VERIFIED' if out['last'].startswith('VERIFIED') else '?')


def main():
    quick = '--quick' in sys.argv
    tmp = tempfile.mkdtemp(prefix='wp-v2-controls-')
    results = []
    allok = True

    def record(name, why, out, exp_code, exp_rc, extra=None):
        nonlocal allok
        got = reason(out)
        ok = (got == exp_code and out['rc'] == exp_rc and '\nVERIFIED' not in '\n' + out['stdout'])
        allok &= ok
        r = {'control': name, 'right_reason': why, 'expected': [exp_code, exp_rc],
             'got': [got, out['rc']], 'last_line': out['last'][:300], 'seconds': out.get('seconds'),
             'ok': ok}
        if extra:
            r.update(extra)
        results.append(r)
        print(('OK   ' if ok else 'FAIL ') + f"{name}: {got} rc={out['rc']}  | {out['last'][:110]}")

    def cert(name, text, binary=False):
        path = os.path.join(tmp, name)
        with open(path, 'wb') as f:
            f.write(text if binary else text.encode('ascii'))
        return path

    # ---------------------------------------------------------------- inputs
    with open(POS, 'rb') as f:
        raw = f.read()
    import hashlib
    assert hashlib.sha256(raw).hexdigest() == POS_SHA, 'positive certificate bytes changed'
    toks = raw.decode('ascii').split()
    K, Lint, W0, n = map(int, toks[:4])
    pts = [tuple(map(int, toks[4 + 3 * i:7 + 3 * i])) for i in range(n)]

    def dump(K_, L_, W_, P_):
        return f"{K_} {L_} {W_} {len(P_)}\n" + ''.join(f"{x} {y} {w}\n" for x, y, w in P_)

    empty = cert('empty_points.txt', '1 10 1 0\n')     # the WP-1 certificate: L=5, W0=1, n=0

    # ---------------------------------------------------------------- A. WP-1 cases
    wp1 = [['--grid', '0'], ['--grid', '-1'], ['--tgrid', '0'], ['--maxfail', '0']]
    for args in wp1:
        o1 = run(V1, [empty, '--procs', '1', *args], timeout=60)
        live = o1['rc'] == 0 and '\nVERIFIED:' in '\n' + o1['stdout']
        allok &= live
        results.append({'control': f'v1 frozen still false-accepts {args} (control is live)',
                        'got': ['VERIFIED' if live else reason(o1), o1['rc']], 'ok': live})
        print(('OK   ' if live else 'FAIL ') + f"v1 {args}: false acceptance reproduced={live}")
        record(f'WP-1 v2 {" ".join(args)}', 'nonpositive option rejected before traversal',
               run(VV, [empty, '--procs', '1', *args], timeout=60), 'invalid-option', 2)
    for args in (['--procs', '0'], ['--procs', '-3'], ['--procs', '62'], ['--nsq', '0'],
                 ['--minw', '0'], ['--minw', '-1e-7'], ['--minw=-1e-7'], ['--minw', 'nan'],
                 ['--minw', 'inf'], ['--grid=-2'], ['--nsq', '-17'],
                 ['--node-budget', '0'], ['--grid', 'abc'], ['--grid', '1.5'], ['--tgrid', '-5'],
                 ['--maxfail', '-1'], ['--test-interrupt-after', '0']):
        record(f'guard v2 {" ".join(args)}', 'invalid option rejected before traversal',
               run(VV, [empty, *args], timeout=60), 'invalid-option', 2)
    for args in (['--grid', '0'], ['--grid', '-1']):
        o1 = run(R1, [empty, '--procs', '1', *args], timeout=60)
        live = o1['rc'] == 0 and 'VERIFIED (independent recheck)' in o1['stdout']
        allok &= live
        results.append({'control': f'recheck v1 frozen still false-accepts {args}',
                        'got': ['VERIFIED' if live else reason(o1), o1['rc']], 'ok': live})
        print(('OK   ' if live else 'FAIL ') + f"recheck v1 {args}: false acceptance reproduced={live}")
        record(f'WP-1 recheck_v2 {" ".join(args)}', 'nonpositive grid rejected',
               run(RV, [empty, '--procs', '1', *args], timeout=60), 'invalid-option', 2)
    record('guard recheck_v2 --procs 0', 'nonpositive procs rejected',
           run(RV, [empty, '--procs', '0'], timeout=60), 'invalid-option', 2)

    # ---------------------------------------------------------------- B. empty grid / no tasks
    try:
        V2.build_tasks(1, 10, 0, 8)
        got = 'accepted'
    except V2.Reject as r:
        got = r.code
    ok = got == 'invalid-option'
    allok &= ok
    results.append({'control': 'build_tasks(grid=0) called directly', 'got': got, 'ok': ok})
    print(('OK   ' if ok else 'FAIL ') + f'build_tasks grid=0 -> {got}')
    v, code, det, st, _ = V2.decide([], [], None)
    ok = (v is False and code == 'accounting-mismatch')
    allok &= ok
    results.append({'control': 'decide() with an empty task list', 'got': [v, code, det], 'ok': ok})
    print(('OK   ' if ok else 'FAIL ') + f'decide(empty task list) -> {v} {code}')

    # ---------------------------------------------------------------- C. synthetic accounting
    boxes = [(0, 1, 0, 1, 0, 1), (1, 2, 0, 1, 0, 1), (0, 1, 1, 2, 0, 1)]

    def good(tid):
        return {'id': tid, 'box': boxes[tid], 'status': 'complete', 'nodes': 3, 'closed': 2,
                'empty': 0, 'split': 1, 'fails': [], 'nfails': 0, 'left_on_stack': 0}
    cases = [('all complete (sanity: must ACCEPT)', [good(0), good(1), good(2)], None, 'verified'),
             ('one task missing', [good(0), good(2)], None, 'incomplete-traversal'),
             ('duplicate task instead of another', [good(0), good(0), good(2)], None,
              'accounting-mismatch'),
             ('unknown task id', [good(0), good(1), good(2), dict(good(2), id=9)], None,
              'accounting-mismatch'),
             ('box echo mismatch', [good(0), dict(good(1), box=boxes[2]), good(2)], None,
              'accounting-mismatch'),
             ('node budget exhausted', [good(0), dict(good(1), status='budget-exhausted',
                                                      left_on_stack=2), good(2)], None,
              'incomplete-traversal'),
             ('tree identity violated (a subtree skipped)', [good(0), dict(good(1), closed=1),
                                                             good(2)], None, 'accounting-mismatch'),
             ('stack not empty', [good(0), dict(good(1), left_on_stack=1), good(2)], None,
              'accounting-mismatch'),
             ('interrupted with all results present', [good(0), good(1), good(2)],
              ('interrupted', 'test'), 'interrupted'),
             ('worker failure', [good(0), good(1)], ('worker-failure', 'test'), 'worker-failure'),
             ('failing box', [good(0), dict(good(1), status='failed', nfails=1,
                                            fails=[(0, 1, 0, 1, 0, 1, 0)]), good(2)], None,
              'failing-box')]
    for name, res, err, exp in cases:
        v, code, det, st, _ = V2.decide(boxes, res, err)
        ok = (code == exp) and (v is (exp == 'verified'))
        allok &= ok
        results.append({'control': f'decide(): {name}', 'expected': exp, 'got': [v, code], 'ok': ok})
        print(('OK   ' if ok else 'FAIL ') + f'decide(): {name} -> {v} {code}')

    # ---------------------------------------------------------------- D. worker failures (real pool)
    tb, _, _ = V2.build_tasks(K, Lint, 2, 2)
    S = K + V2.EXTRA; T = V2.TMD_LOG + V2.EXTRA
    for fn, name in ((raising_solve, 'exception inside a worker'),
                     (dying_solve, 'worker process dies (os._exit)')):
        res, err = V2.traverse(tb, (pts, K, Lint, W0), 2, 2 ** (S - 23), 2 ** (T - 23), 1, None,
                               solve=fn, progress=False)
        v, code, det, st, _ = V2.decide(tb, res, err)
        ok = (v is False and code == 'worker-failure')
        allok &= ok
        results.append({'control': f'traverse(): {name}', 'got': [v, code, det[:200]], 'ok': ok})
        print(('OK   ' if ok else 'FAIL ') + f'traverse(): {name} -> {v} {code}')

    # ---------------------------------------------------------------- E. early stop / interrupt (CLI)
    record('early stop: --node-budget 50 on the positive certificate',
           'tasks stopped before their stack was empty are incomplete',
           run(VV, [POS, '--procs', '4', '--node-budget', '50']), 'incomplete-traversal', 3)
    logp = os.path.join(tmp, 'interrupt_log.json')
    o = run(VV, [POS, '--procs', '4', '--test-interrupt-after', '5', '--log', logp])
    lg = json.load(open(logp, encoding='utf-8'))
    record('interrupt hook after 5 tasks on the positive certificate',
           'interrupted traversal never accepted; log status NOT VERIFIED',
           o, 'interrupted', 3, {'log_status': lg.get('status'), 'tasks_complete':
                                 lg.get('stats', {}).get('tasks_complete')})
    allok &= lg.get('status') == 'NOT VERIFIED'
    # real console signal (Windows CTRL_BREAK / POSIX SIGINT); skipped if no console is available
    sig_rec = {'control': 'real interrupt signal during traversal of the positive certificate'}
    try:
        kw = {}
        if os.name == 'nt':
            kw['creationflags'] = subprocess.CREATE_NEW_PROCESS_GROUP
        t0 = time.time()
        p = subprocess.Popen([PY, VV, POS, '--procs', '2', '--log', logp], stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True, **kw)
        line = ''
        while 'traversal started' not in line:
            line = p.stdout.readline()
            if not line:
                break
        time.sleep(2.0)
        p.send_signal(signal.CTRL_BREAK_EVENT if os.name == 'nt' else signal.SIGINT)
        out, err = p.communicate(timeout=300)
        lines = [ln for ln in out.splitlines() if ln.strip()]
        o = {'rc': p.returncode, 'last': lines[-1] if lines else '', 'stdout': out,
             'stderr': err[-500:], 'seconds': round(time.time() - t0, 1)}
        lg = json.load(open(logp, encoding='utf-8'))
        if reason(o) == 'interrupted':
            record(sig_rec['control'], 'signal -> interrupted, never VERIFIED', o, 'interrupted', 3,
                   {'log_status': lg.get('status')})
        else:
            # the signal may also terminate the process group; acceptable only if not VERIFIED
            ok = '\nVERIFIED' not in '\n' + out and p.returncode != 0 and lg.get('status') != 'VERIFIED'
            allok &= ok
            sig_rec.update({'got': [reason(o), p.returncode], 'log_status': lg.get('status'),
                            'ok': ok, 'note': 'process terminated by the console event'})
            results.append(sig_rec)
            print(('OK   ' if ok else 'FAIL ') + f"real signal: rc={p.returncode} {o['last'][:80]}")
    except (OSError, ValueError, AttributeError) as e:
        sig_rec.update({'skipped': f'cannot deliver a console signal here: {e!r}', 'ok': True})
        results.append(sig_rec)
        print(f'SKIP real signal: {e!r}')

    # ---------------------------------------------------------------- F. malformed certificates
    for name, text, exp, rc in (
            ('trailing token', '1 10 1 0 7\n', 'malformed-certificate', 2),
            ('missing point line', '1 10 1 1\n', 'malformed-certificate', 2),
            ('underscore integer (int() would accept 1_0)', '1 1_0 1 0\n', 'malformed-certificate', 2),
            ('plus sign', '+1 10 1 0\n', 'malformed-certificate', 2),
            ('decimal point', '1 10 1.0 0\n', 'malformed-certificate', 2),
            ('K negative', '-1 10 1 0\n', 'malformed-certificate', 2),
            ('Lint zero', '1 0 1 0\n', 'malformed-certificate', 2),
            ('W0 zero', '1 10 0 0\n', 'malformed-certificate', 2),
            ('W0 negative', '1 10 -5 0\n', 'malformed-certificate', 2),
            ('n negative', '1 10 1 -1\n', 'malformed-certificate', 2),
            ('fewer than 4 tokens', '1 10 1\n', 'malformed-certificate', 2),
            ('zero weight at the centre', '1 10 1 1\n5 5 0\n', 'exact-check-failed', 1),
            ('point outside the container', '1 10 1 1\n11 11 1\n', 'exact-check-failed', 1),
            ('L < 3/2', '2 5 1 0\n', 'exact-check-failed', 1)):
        record(f'certificate: {name}', 'rejected before traversal',
               run(VV, [cert('m.txt', text)]), exp, rc)
    record('certificate: non-ASCII bytes', 'rejected before traversal',
           run(VV, [cert('m.txt', b'1 10 1 0\n\xff\n', binary=True)]), 'malformed-certificate', 2)
    record('recheck_v2 certificate: underscore integer', 'rejected before traversal',
           run(RV, [cert('m.txt', '1 1_0 1 0\n')]), 'malformed-certificate', 2)

    # ---------------------------------------------------------------- G. mathematical negatives
    record('empty certificate (n=0) with DEFAULT options',
           'a box with weight 0 < W0 is found (mathematical failure, not a guard)',
           run(VV, [empty, '--procs', '2']), 'failing-box', 1)
    record('recheck_v2: empty certificate with default options', 'failing box',
           run(RV, [empty, '--procs', '2']), 'failing-box', 1)
    record('W0 raised 0.5% (tests/neg_W0_up.txt)', 'failing box (weight < raised W0)',
           run(VV, [NEG_W0, '--procs', '10']), 'failing-box', 1)
    if not quick:
        record('recheck_v2: W0 raised 0.5%', 'failing box',
               run(RV, [NEG_W0, '--procs', '10']), 'failing-box', 1)
    Wlow = sum(w for _, _, w in pts) // 17
    record('W0 lowered so that total >= 17 W0', 'total-weight check fails',
           run(VV, [cert('wlow.txt', dump(K, Lint, Wlow, pts))]), 'exact-check-failed', 1)
    record('one point removed (D4 invariance broken)', 'invariance check fails',
           run(VV, [cert('drop.txt', dump(K, Lint, W0, pts[1:]))]), 'exact-check-failed', 1)
    wmax = max(w for _, _, w in pts)
    heavy = [(x, y, 1 if w == wmax else w) for x, y, w in pts]
    record('heaviest D4 orbit (8 points) reduced to weight 1',
           'failing box (weight deficit), invariance and total still pass',
           run(VV, [cert('heavy.txt', dump(K, Lint, W0, heavy)), '--procs', '10']), 'failing-box', 1)
    # E1-based control: any certificate at L' > U ~ 4.67553 must fail, because E1 dilated to L'
    # gives 17 disjoint closed unit squares.  Scale the positive point set to L' = 1200/256.
    sc = Fraction(76800, Lint)
    scaled = []
    for x, y, w in pts:
        X = int(x * sc + Fraction(1, 2)); Y = int(y * sc + Fraction(1, 2))
        scaled.append((X, Y, w))
    d = {(x, y): w for x, y, w in scaled}
    inv = len(d) == len(scaled) and all(d.get((76800 - x, y)) == w and d.get((y, x)) == w
                                        for x, y, w in scaled)
    assert inv, 'scaled control lost D4 invariance'
    record("points scaled to L' = 1200/256 = 4.6875 > U (E1 negative control)",
           'failing box; a pass would contradict the admissible packing E1',
           run(VV, [cert('scaled1200.txt', dump(K, 76800, W0, scaled)), '--procs', '10']),
           'failing-box', 1)

    summary = {'status': 'ALL CONTROLS OK' if allok else 'SOME CONTROLS FAILED',
               'verifier_sha256': V2.sha256_file(VV), 'recheck_sha256': V2.sha256_file(RV),
               'positive_certificate_sha256': POS_SHA, 'quick': quick, 'controls': results}
    for r in results:
        r.pop('stdout', None)
    with open(os.path.join(OUTDIR, 'logs', 'producer_controls_result.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(summary, f, indent=1)
        f.write('\n')
    print(f"{sum(1 for r in results if r.get('ok'))}/{len(results)} controls behaved as required")
    print(summary['status'])
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main())
