#!/usr/bin/env python3
"""v21_dynamic_check.py -- Team A worker wp147-v2-check (non-author).  Items 1 (precisions) and 2.

Runs the producer programs ONLY as objects under attack, on sha256-checked copies in
object_under_attack/ (extracted with `git show`).  Outputs are never evidence for 147/32.
ACCEPT := exit code 0 AND a stdout line starting with "VERIFIED".
At most 2 worker processes (--procs 2 or 1).  Every run has a watchdog.

Sections
  A  the nine Team A false-acceptance cases (A1..A9) + resolver f1's tenth (A10) vs v2_1
  B  verdict-equivalence rows v2 vs v2_1 (positive/negative controls, B43, B44, B45, minw forms)
  C  producer precision P2: exception after the VERIFIED line (--log directory made read-only
     after the RUNNING record) -> VERIFIED printed, exit nonzero; v2 and v2_1
  D  worker kill (SIGKILL one pool worker mid-run, real certificate, --procs 2) vs v2_1:
     must terminate with nonzero exit and no VERIFIED line; plus SIGTERM-a-worker and
     SIGINT-to-process-group variants; plus the same SIGKILL scenario on pinned v2 (control
     for the L1 hang, informational)
Replay (worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp147-v2-check/v21_dynamic_check.py
Expected last line: V21 DYNAMIC CHECK OK   (runtime a few minutes)
"""
import hashlib, json, os, signal, stat, subprocess, sys, tempfile, time

D = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.join(D, 'object_under_attack')
CTL = os.path.join(D, 'controls')
PY = '/opt/homebrew/bin/python3'
SHA = {'wp_verify_v2.py': '67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068',
       'wp_verify_v2_1.py': '1d76cf4fc1f27f166097ad06d6bf7df23026f93c9388550220549837b99f6f3d',
       'WP_L1176_256.txt': 'b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f'}
for f, h in SHA.items():
    with open(os.path.join(OBJ, f), 'rb') as fh:
        assert hashlib.sha256(fh.read()).hexdigest() == h, f
V2, V21 = os.path.join(OBJ, 'wp_verify_v2.py'), os.path.join(OBJ, 'wp_verify_v2_1.py')
REAL = os.path.join(OBJ, 'WP_L1176_256.txt')
ROWS, BAD = [], []
TMP = os.path.join(D, 'tmp_run')
os.makedirs(TMP, exist_ok=True)


def cert(name, text=None):
    if text is None:
        return os.path.join(CTL, name + '.txt')
    p = os.path.join(TMP, name + '.txt')
    with open(p, 'w') as f:
        f.write(text)
    return p


def verdict(out):
    lines = out.splitlines()
    return (any(l.startswith('VERIFIED') for l in lines),
            next((l.split(':')[1].strip() for l in lines if l.startswith('NOT VERIFIED')), None))


def run(prog, args, watchdog=120):
    t = time.time()
    p = subprocess.Popen([PY, prog] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, start_new_session=True)
    try:
        out, err = p.communicate(timeout=watchdog)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, err = p.communicate()
        rc = 'HANG'
    return rc, out, err, round(time.time() - t, 1)


def row(sec, name, prog, rc, out, err, el, expect, extra=None):
    ver, reason = verdict(out)
    accept = (rc == 0 and ver)
    ok = expect(rc, ver, reason, accept, err)
    r = {'sec': sec, 'name': name, 'prog': os.path.basename(prog), 'rc': rc, 'VERIFIED_line': ver,
         'reason': reason, 'accept': accept, 'sec_elapsed': el, 'as_expected': ok}
    if extra:
        r.update(extra)
    ROWS.append(r)
    if not ok:
        BAD.append(name)
    print(f"{'OK  ' if ok else 'BAD '} {sec} {name:48s} {r['prog']:18s} rc={rc} VERIFIED={ver} "
          f"reason={reason} {el}s" + (f" {extra}" if extra else ''), flush=True)
    return r


REJ = lambda rc, v, why, acc, err: (not acc) and rc not in (0, 'HANG') and not v
ACC = lambda rc, v, why, acc, err: acc

# ---------------- A: the nine (+1) false-acceptance cases vs v2_1 ----------------
A = [('A1 grid 0', 'empty5', ['--grid', '0']), ('A2 grid -1', 'empty5', ['--grid', '-1']),
     ('A3 tgrid 0', 'empty5', ['--tgrid', '0']), ('A4 maxfail 0', 'empty5', ['--maxfail', '0']),
     ('A5 tgrid -1', 'empty5', ['--tgrid', '-1']), ('A6 maxfail -1', 'empty5', ['--maxfail', '-1']),
     ('A7 maxfail 0 on false cert', 'tiny_false', ['--maxfail', '0']),
     ('A8 nsq -1 with W0 -1', 'neg_W0', ['--nsq', '-1']),
     ('A9 nsq -1 with W0 -100 +1 point', 'neg_W0_pt', ['--nsq', '-1']),
     ('A10 grid 0 on false cert', 'tiny_false', ['--grid', '0'])]
for name, c, opts in A:
    rc, out, err, el = run(V21, [cert(c)] + opts + ['--procs', '2'])
    row('A', name, V21, rc, out, err, el, REJ)
    # and with --procs 2 placed first / default procs capped: same verdict expected
# ---------------- B: verdict equivalence v2 vs v2_1 ----------------
B = [('B1 tiny_true (TRUE: s_17>=3/2)', cert('tiny_true'), [], ACC),
     ('B2 tiny_true_w17 weight 16', cert('tiny_true_w17'), [], ACC),
     ('B3 tiny_false default', cert('tiny_false'), [], REJ),
     ('B4 empty5 default', cert('empty5'), [], REJ),
     ('B43 total=17W0 with --nsq 18 (true s_18>=3/2)', cert('b43', '2 6 1 1\n3 3 17\n'),
      ['--nsq', '18', '--grid', '1', '--tgrid', '1'], ACC),
     ('B43n same without --nsq 18', cert('b43', '2 6 1 1\n3 3 17\n'), ['--grid', '1', '--tgrid', '1'], REJ),
     ('B44 test-interrupt-after 2048', cert('tiny_true'), ['--test-interrupt-after', '2048'], ACC),
     ('B45 test-interrupt-after 1', cert('tiny_true'), ['--test-interrupt-after', '1'], REJ),
     ('P1a minw 1/3 (rational form accepted)', cert('tiny_true'), ['--minw', '1/3'], ACC),
     ('P1b minw 0.25', cert('tiny_true'), ['--minw', '0.25'], ACC),
     ('P1c minw 1e-7', cert('tiny_true'), ['--minw', '1e-7'], ACC),
     ('P1d minw 0', cert('tiny_true'), ['--minw', '0'], REJ),
     ('P1e minw -1/3', cert('tiny_true'), ['--minw', '-1/3'], REJ),
     ('P1f minw 1/0', cert('tiny_true'), ['--minw', '1/0'], REJ),
     ('P1g minw nan', cert('tiny_true'), ['--minw', 'nan'], REJ),
     ('P1h minw inf', cert('tiny_true'), ['--minw', 'inf'], REJ),
     ('P1i minw 1/3 on false cert', cert('tiny_false'), ['--minw', '1/3'], REJ)]
eq_bad = []
for name, c, opts, exp in B:
    got = []
    for prog in (V2, V21):
        rc, out, err, el = run(prog, [c] + opts + ['--procs', '2'])
        r = row('B', name, prog, rc, out, err, el, exp)
        got.append((r['rc'], r['VERIFIED_line'], r['reason']))
    if got[0] != got[1]:
        eq_bad.append(name)
        BAD.append('B-equivalence ' + name)
print(f"B: v2 and v2_1 give identical (exit, VERIFIED, reason) on all {len(B)} rows: {not eq_bad}")

# ---------------- C: precision P2 (exception after the VERIFIED line) ----------------
for prog in (V2, V21):
    ld = tempfile.mkdtemp(prefix='logdir_', dir=TMP)
    log = os.path.join(ld, 'run.json')
    p = subprocess.Popen([PY, prog, cert('tiny_true'), '--procs', '2', '--grid', '32', '--tgrid', '8',
                          '--log', log], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                         start_new_session=True)
    t0 = time.time()
    while not os.path.exists(log) and time.time() - t0 < 30:
        time.sleep(0.002)
    running = False
    try:
        with open(log) as f:
            running = json.load(f).get('status') == 'RUNNING'
    except Exception:
        pass
    os.chmod(ld, stat.S_IRUSR | stat.S_IXUSR)          # directory read-only: the final write fails
    try:
        out, err = p.communicate(timeout=300)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL); out, err = p.communicate(); rc = 'HANG'
    os.chmod(ld, stat.S_IRWXU)
    with open(log) as f:
        final_status = json.load(f).get('status')
    exc = 'PermissionError' in err
    row('C', 'P2 log dir read-only after RUNNING record', prog, rc, out, err, round(time.time() - t0, 1),
        lambda rc, v, why, acc, e: v and rc not in (0, 'HANG') and not acc and exc and running,
        {'log_status_left': final_status, 'PermissionError_traceback': exc, 'chmod_after_RUNNING': running})

# ---------------- D: worker kill ----------------
def children(pid):
    ps = subprocess.run(['ps', '-A', '-o', 'pid=,ppid=,command='], capture_output=True, text=True).stdout
    out = []
    for l in ps.splitlines():
        parts = l.split(None, 2)
        if len(parts) == 3 and parts[1] == str(pid):
            out.append((int(parts[0]), parts[2]))
    return out


def kill_scenario(prog, name, delay, how, watchdog):
    p = subprocess.Popen([PY, prog, REAL, '--procs', '2'], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, start_new_session=True)
    t0 = time.time()
    time.sleep(delay)
    kids = children(p.pid)
    workers = [c for c, cmd in kids if 'resource_tracker' not in cmd and ('spawn_main' in cmd or 'multiprocessing' in cmd)]
    target = None
    if how == 'SIGINT-pgroup':
        os.killpg(p.pid, signal.SIGINT)
    elif workers:
        target = workers[0]
        os.kill(target, signal.SIGKILL if how == 'SIGKILL' else signal.SIGTERM)
    try:
        out, err = p.communicate(timeout=watchdog)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        for c, _ in children(p.pid):
            try: os.kill(c, signal.SIGKILL)
            except OSError: pass
        out, err = p.communicate()
        rc = 'HANG'
    # clean any orphaned worker of this run
    for c in workers:
        try: os.kill(c, signal.SIGKILL)
        except OSError: pass
    ps_line = next((l for l in out.splitlines() if l.startswith('pool shutdown')), None)
    return rc, out, err, round(time.time() - t0, 1), {'workers_seen': len(workers), 'killed_pid': target,
                                                      'how': how, 'delay_s': delay,
                                                      'pool_shutdown_line': ps_line[:160] if ps_line else None}


TERM = lambda rc, v, why, acc, err: (not acc) and (not v) and rc not in (0, 'HANG')
for i, (delay, how) in enumerate([(4, 'SIGKILL'), (8, 'SIGKILL'), (15, 'SIGKILL'), (6, 'SIGTERM'),
                                   (5, 'SIGINT-pgroup')]):
    rc, out, err, el, ex = kill_scenario(V21, f'D{i+1}', delay, how, watchdog=180)
    row('D', f'D{i+1} v2_1 {how} after {delay}s (real cert, procs 2)', V21, rc, out, err, el, TERM, ex)
# informational: pinned v2 under SIGKILL of one worker (L1 control; a HANG is the known defect)
INFO = lambda rc, v, why, acc, err: not acc and not v     # only requirement: never VERIFIED
for i, delay in enumerate([8, 15]):
    rc, out, err, el, ex = kill_scenario(V2, f'DV2{i+1}', delay, 'SIGKILL', watchdog=60)
    row('D', f'DV2-{i+1} pinned v2 SIGKILL after {delay}s (info; HANG=L1)', V2, rc, out, err, el, INFO, ex)

with open(os.path.join(D, 'v21_dynamic_check_out.json'), 'w') as f:
    json.dump({'python': sys.version.split()[0], 'platform': sys.platform, 'rows': ROWS}, f, indent=1)
print(f'{len(ROWS)} rows; unexpected: {BAD}')
print('V21 DYNAMIC CHECK OK' if not BAD else 'V21 DYNAMIC CHECK FAILED')
sys.exit(1 if BAD else 0)
