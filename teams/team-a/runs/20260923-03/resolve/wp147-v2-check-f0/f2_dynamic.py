#!/usr/bin/env python3
"""wp147-v2-check-f0 / f2_dynamic.py  (Team A objection resolver; own harness; INFORMATIONAL).

Runs the PINNED verifier wp_verify_v2.py (65d74da, sha256 67d20201...f068) as an OBJECT UNDER
ATTACK on a sha256-checked copy (blobs/wp_verify_v2.py, extracted with git show).  Its output
is not used as evidence for any mathematical claim; it illustrates the static derivation of
f_static_check.py for finding F2.  All scenarios are deterministic (no timing races).

Certificate certs/tiny_center.txt = "2 6 1 1 / 3 3 1": L = 6/4 = 3/2, one point (3/4,3/4) of
weight 1, W0 = 1, total 1 < 17.  It is TRUE: a unit square inside [0,3/2]^2 at angle t has
centre c in [w/2, 3/2-w/2]^2 with w = |cos t|+|sin t| >= 1, so |c-(3/4,3/4)| <= sqrt2/4 < 1/2,
and the point lies in the square's inscribed disc.  (This proves only s_17 >= 3/2.)

Scenarios (--procs 1; S0-S4 with --grid 1 --tgrid 1, S5-S6 with --grid 16 --tgrid 8):
  S0  --log in a writable directory                        (positive control)
  S1  RLIMIT_FSIZE between the RUNNING and the final record  (exception AFTER the verdict line)
  S2  --log in a nonexistent directory                      (exception BEFORE any verdict line)
  S3  --log names an existing READ-ONLY file, writable dir   (file permission is not a trigger)
  S4  <log>.tmp exists as a directory                        (the temporary file is what matters)
  S5  the --log FILE made read-only mid-run (SIGSTOP/SIGCONT) (no exception on POSIX)
  S6  the log DIRECTORY made read-only mid-run                (exception AFTER the verdict line)

Replay (worktree root; about 10 s):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/resolve/wp147-v2-check-f0/f2_dynamic.py
Expected last line: F2 DYNAMIC CHECK OK
"""
import hashlib, json, os, resource, shutil, signal, stat, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = '/opt/homebrew/bin/python3'
VER = os.path.join(HERE, 'blobs', 'wp_verify_v2.py')
PIN = '67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068'
CERT = os.path.join(HERE, 'certs', 'tiny_center.txt')
RUNS = os.path.join(HERE, 'runs')
OPTS = ['--procs', '1', '--grid', '1', '--tgrid', '1']
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
ROWS, BAD = [], []

with open(VER, 'rb') as f:
    h = hashlib.sha256(f.read()).hexdigest()
assert h == PIN, h
os.makedirs(os.path.dirname(CERT), exist_ok=True)
with open(CERT, 'w', newline='\n') as f:
    f.write('2 6 1 1\n3 3 1\n')
shutil.rmtree(RUNS, ignore_errors=True)
os.makedirs(RUNS)


def run(name, log, fsize=None):
    pre = None
    if fsize is not None:
        def pre():
            resource.setrlimit(resource.RLIMIT_FSIZE, (fsize, resource.getrlimit(resource.RLIMIT_FSIZE)[1]))
    p = subprocess.run([PY, VER, CERT, *OPTS, '--log', log], capture_output=True, text=True,
                       env=ENV, preexec_fn=pre, timeout=300)
    lines = p.stdout.splitlines()
    verdict = [l for l in lines if l.startswith('VERIFIED') or l.startswith('NOT VERIFIED')]
    status = None
    if os.path.isfile(log):
        try:
            with open(log, encoding='utf-8') as f:
                status = json.load(f).get('status')
        except ValueError:
            status = 'unparsable'
    tmp = log + '.tmp'
    tmpinfo = None
    if os.path.isdir(tmp):
        tmpinfo = 'directory'
    elif os.path.isfile(tmp):
        tmpinfo = f'file, {os.path.getsize(tmp)} bytes'
    last_err = [l for l in p.stderr.splitlines() if l.strip()][-1:] or ['']
    row = {'scenario': name, 'exit': p.returncode,
           'verdict_line': (verdict[0][:40] + '...') if verdict else None,
           'traceback': 'Traceback' in p.stderr, 'last_stderr_line': last_err[0][:120],
           'log_status': status, 'log_size': os.path.getsize(log) if os.path.isfile(log) else None,
           'tmp': tmpinfo, 'fsize_limit': fsize}
    ROWS.append(row)
    print(json.dumps(row))
    return row


def expect(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        BAD.append(msg)


# S0: positive control
d = os.path.join(RUNS, 'S0'); os.makedirs(d)
r0 = run('S0', os.path.join(d, 'log.json'))
expect(r0['exit'] == 0 and r0['verdict_line'].startswith('VERIFIED') and r0['log_status'] == 'VERIFIED'
       and r0['tmp'] is None and not r0['traceback'], 'S0: VERIFIED, exit 0, log VERIFIED')
F = r0['log_size']

# S1: RLIMIT_FSIZE lets the RUNNING record through but not the final one
d = os.path.join(RUNS, 'S1'); os.makedirs(d)
lim = F - 100
r1 = run('S1', os.path.join(d, 'log.json'), fsize=lim)
expect(r1['verdict_line'] is not None and r1['verdict_line'].startswith('VERIFIED'),
       'S1: the VERIFIED line is printed')
expect(r1['exit'] == 1 and r1['traceback'] and 'Errno 27' in r1['last_stderr_line'],
       'S1: exception after it (EFBIG, errno 27): traceback on stderr, exit code 1')
expect(r1['log_status'] == 'RUNNING' and r1['log_size'] < lim,
       'S1: <log> keeps the RUNNING record written at the start (not replaced)')
expect(r1['tmp'] == f'file, {lim} bytes', 'S1: a truncated <log>.tmp is left behind')

# S2: log in a nonexistent directory -> exception at the INITIAL write, before any verdict line
d = os.path.join(RUNS, 'S2'); os.makedirs(d)
r2 = run('S2', os.path.join(d, 'nodir', 'log.json'))
expect(r2['verdict_line'] is None and r2['exit'] == 1 and r2['traceback'],
       'S2: unwritable from the start -> no verdict line, traceback, exit 1 (exception BEFORE the verdict)')

# S3: the --log file itself is read-only, directory writable -> no exception at all (POSIX rename)
d = os.path.join(RUNS, 'S3'); os.makedirs(d)
lg = os.path.join(d, 'log.json')
with open(lg, 'w') as f:
    f.write('pre-existing read-only file\n')
os.chmod(lg, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
expect(not os.access(lg, os.W_OK), 'S3: the --log file is not writable before the run')
r3 = run('S3', lg)
expect(r3['exit'] == 0 and r3['verdict_line'].startswith('VERIFIED') and r3['log_status'] == 'VERIFIED',
       'S3: read-only --log file (writable dir): VERIFIED, exit 0, file replaced via <log>.tmp + rename')

# S4: <log>.tmp is a directory -> the initial write fails before any verdict line
d = os.path.join(RUNS, 'S4'); os.makedirs(d)
lg = os.path.join(d, 'log.json')
os.makedirs(lg + '.tmp')
r4 = run('S4', lg)
expect(r4['verdict_line'] is None and r4['exit'] == 1 and r4['traceback'],
       'S4: <log>.tmp unusable -> exception at the initial write, no verdict line, exit 1')

# Mid-run scenarios, made deterministic with SIGSTOP/SIGCONT: the harness waits until <log>
# holds the RUNNING record, stops the main process, changes permissions, and resumes it.
def run_midway(name, log, action, undo):
    p = subprocess.Popen([PY, VER, CERT, '--procs', '1', '--grid', '16', '--tgrid', '8', '--log', log],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=ENV)
    st = None
    while p.poll() is None:
        if os.path.isfile(log):
            try:
                with open(log, encoding='utf-8') as f:
                    st = json.load(f).get('status')
            except ValueError:
                st = None
            if st is not None:
                break
        time.sleep(0.002)
    stopped = False
    if p.poll() is None and st == 'RUNNING':
        os.kill(p.pid, signal.SIGSTOP)
        _, wst = os.waitpid(p.pid, os.WUNTRACED)
        stopped = os.WIFSTOPPED(wst)
        with open(log, encoding='utf-8') as f:
            st2 = json.load(f).get('status')
        stopped = stopped and st2 == 'RUNNING'
        action()
        os.kill(p.pid, signal.SIGCONT)
    out, err = p.communicate(timeout=600)
    undo()
    verdict = [l for l in out.splitlines() if l.startswith('VERIFIED') or l.startswith('NOT VERIFIED')]
    with open(log, encoding='utf-8') as f:
        status = json.load(f).get('status')
    last_err = [l for l in err.splitlines() if l.strip()][-1:] or ['']
    row = {'scenario': name, 'stopped_while_RUNNING': stopped, 'exit': p.returncode,
           'verdict_line': (verdict[0][:40] + '...') if verdict else None,
           'traceback': 'Traceback' in err, 'last_stderr_line': last_err[0][:120],
           'log_status': status, 'tmp_left': os.path.exists(log + '.tmp')}
    ROWS.append(row)
    print(json.dumps(row))
    return row


# S5: the --log FILE is made read-only after the RUNNING record (the auditor's example read as
#     a permission change): on POSIX the final rename still replaces it -> no exception at all.
d = os.path.join(RUNS, 'S5'); os.makedirs(d)
lg5 = os.path.join(d, 'log.json')
r5 = run_midway('S5', lg5, lambda: os.chmod(lg5, 0o444), lambda: None)
expect(r5['stopped_while_RUNNING'], 'S5: main process stopped while <log> held RUNNING (deterministic)')
expect(r5['exit'] == 0 and r5['verdict_line'].startswith('VERIFIED') and r5['log_status'] == 'VERIFIED'
       and not r5['traceback'], 'S5: read-only --log FILE mid-run: VERIFIED, exit 0, record replaced (no exception)')

# S6: the log DIRECTORY is made read-only after the RUNNING record (the example of the repair)
d6 = os.path.join(RUNS, 'S6'); os.makedirs(d6)
lg6 = os.path.join(d6, 'log.json')
r6 = run_midway('S6', lg6, lambda: os.chmod(d6, 0o555), lambda: os.chmod(d6, 0o755))
expect(r6['stopped_while_RUNNING'], 'S6: main process stopped while <log> held RUNNING (deterministic)')
expect(r6['exit'] == 1 and r6['verdict_line'] is not None and r6['verdict_line'].startswith('VERIFIED')
       and r6['traceback'] and 'PermissionError' in r6['last_stderr_line'] and r6['log_status'] == 'RUNNING',
       'S6: read-only log DIRECTORY mid-run: VERIFIED printed, PermissionError traceback, exit 1, log RUNNING')

with open(os.path.join(HERE, 'f2_dynamic_out.json'), 'w') as f:
    json.dump({'verifier_sha256': h, 'python': sys.version.split()[0], 'rows': ROWS,
               'unexpected': BAD}, f, indent=1)
print('unexpected:', BAD)
print('F2 DYNAMIC CHECK OK' if not BAD else 'F2 DYNAMIC CHECK FAILED')
