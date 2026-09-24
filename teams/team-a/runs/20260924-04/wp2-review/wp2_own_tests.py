#!/usr/bin/env python3
"""wp2_own_tests.py -- Team A (wp2-review, non-author) adversarial resume/cache tests of Team B's
WP-2 repair wp_adv_check_v2.py (12d1f95, sha256 7d59987e...9cac) and reproduction of the
master's WP-2 objection on v1 (0759458b...).

Self-contained: the checkers and certificates are extracted with read-only `git show` into a
temporary directory and run as subprocesses (`python -B`); no Team B test code is imported.
Forged records are built from this file's own derivation of the top-task grid (documented
semantics: S = K+30, T = 44, H = Lint*2^(S-K-1) = L'/2 at scale 2^S, TMAX at scale 2^T is
27146*2^28, breakpoints floor(i*len/g), task id = (i*grid + j)*tgrid + k).

ACCEPTANCE PREDICATE used for every case (the consumer rule this audit recommends):
  accept(run) := exit code 0 AND a stdout line starts with 'VERIFIED: every closed unit square'
                 AND the last stdout line starts with 'VERIFIED (exit 0' AND the --json summary
                 written by THIS invocation has verdict 'VERIFIED', mode 'fresh',
                 unconditional true, resumed 0, and fresh_tasks == tasks_done == top_tasks.
Every case asserts its exact exit code and the value of accept(); only genuine fresh runs of a
true certificate may satisfy accept().

Cases (F = fast, false certificate '1 10 1 0' = L 5, W0 1, no points, WP-2 parameters
--grid 1 --tgrid 1 --maxdepth 3; S = slow, true legacy certificate 4.5625, 864 tasks):
  R0-R4   reproduction: v1 fresh (exit 1); v1 resume with the master's LITERAL record (exit 0
          VERIFIED = WP-2); v2 resume with that record (signature mismatch, recomputed, exit 1);
          v2 resume with the record re-signed for v2 (exit 4); v2 fresh given that file (exit 1)
  A1      --progress == --json path, resume (exit 4) and fresh (exit 1)
  A2      --progress is a symlink to a forged cache: resume 4, fresh 1
  A3      --progress is a directory: resume 2, fresh 2
  A4      --progress == the certificate file, resume: certificate lines rejected, exit 1
  A5      argparse prefix abbreviations --res / --resu still select resume (4); --resume=1 -> 2
  A6      duplicate JSON keys (last-wins) smuggling a valid sig / DONE status: resume 4, never 0
  A7      --help together with a forged cache and --resume: exit 0 WITHOUT any VERIFIED line and
          without a JSON summary -> accept() false (exit code alone is not an acceptance signal)
  A8      unreadable progress file (mode 000): resume 2, fresh 2
  A9      garbage / truncated / NUL lines plus a forged line: resume 4
  A10     /dev/null as progress file: resume and fresh recompute, exit 1
  A11     forged cache for grid 1 used with --grid 2: all rejected (signature), exit 1
  A12     --fault-task in resume mode on the uncached task: exit 1
  A13     a --progress path containing a newline injects a spoofed 'VERIFIED: every closed unit
          square ...' stdout line in resume mode; exit stays 4, accept() false
  S0      v2 fresh VERIFIED (accept true); counts equal the pinned v1 fresh run; v1 fresh same
  S1      864 forged DONE records (nodes 1 each) for the TRUE certificate: resume exit 4 with the
          forged totals (nodes 864, 'to run 0'); fresh with the same file: exit 0 with genuine
          totals (nodes 79464) -> the file is provably not read in fresh mode
  S2      concurrent writer appending forged records during a fresh run: exit 0, genuine totals
  S3      SIGINT after >= 20 genuine records (procs 1): nonzero exit; resume on the partial
          file: exit 4 with k cached; fresh on the same file: exit 0, genuine totals
  S4      SIGTERM variant of S3; S4k SIGKILL of the parent (orphan workers reaped)
  S5      --fault-task 600 with --progress (exception after partial writes): exit 1; resume
          without the fault: exit 4; fresh: exit 0
  S6      mixed: genuine partial run (--max-tasks 300, exit 3) + forged remainder: resume 4
  S7      --progress == a copy of the TRUE certificate in resume mode: every task computed in
          this run, still exit 4 (static rule); the appended records then make the certificate
          malformed (exit 2 on the next fresh run)
Usage (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/wp2-review/wp2_own_tests.py [--fast] [--procs 2]
Writes wp2_own_tests_result.json next to this file.  Exit 0 iff every case is as expected.
"""
import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
B = '12d1f9586f0992017f9b041754e110b9e385676e'
M = '8aa475b'
D = 'teams/team-b/runs/20260923-01/wp147-adv/'
PINS = {
    'v1': (B, D + 'wp_adv_check.py', '0759458b734b37614c759b45a91be683b3d9ce6c3c425d324e182c6ee5c5f3d2'),
    'v2': (B, D + 'wp_adv_check_v2.py', '7d59987e6ff22f92ac6df01e1b0b07a10f3fe9d607f6501e59dc6b96a14c9cac'),
    'legacy': (B, 'archive/legacy_workspace/certificates/lower_bound_4.5625.txt',
               'd78fbf2167a8fa2cec2c8e73d91391fefd04a131c97c41130a6753c3889c2c0f'),
    'master_controls': (M, 'research/master/wp-master-audit-20260923/master_controls.json', None),
    'legacy_pinned_run': (B, D + 'runs/replay_legacy_4.5625.json', None),
}
EMPTY = b'1 10 1 0\n'
TINY = ['--grid', '1', '--tgrid', '1', '--maxdepth', '3', '--procs', '1']
FORMAT_V2 = 'wp_adv_check_v2/progress-record/1'
HERE = os.path.dirname(os.path.abspath(__file__))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git_show(rev, path):
    return subprocess.run([GIT, 'show', f'{rev}:{path}'], capture_output=True, check=True).stdout


# ------------------------------------------------------------------ own task-grid derivation
def header(cert_bytes):
    K, Lint, W0, n = (int(x) for x in cert_bytes.split(b'\n', 1)[0].split())
    return K, Lint, W0, n


def task_volumes(cert_bytes, grid, tgrid):
    K, Lint, _, _ = header(cert_bytes)
    S = K + 30
    H = Lint << (S - K - 1)
    TMS = 27146 << 28
    bx = [H * i // grid for i in range(grid + 1)]
    bt = [TMS * k // tgrid for k in range(tgrid + 1)]
    vols = {}
    for i in range(grid):
        for j in range(grid):
            for k in range(tgrid):
                vols[(i * grid + j) * tgrid + k] = (bx[i + 1] - bx[i]) * (bx[j + 1] - bx[j]) * (bt[k + 1] - bt[k])
    assert sum(vols.values()) == H * H * TMS
    return vols


def forged(tid, vol, cert_bytes, checker_sha, grid, tgrid, maxdepth, v2=True):
    """A DONE summary claiming the whole top box closed at the root (no leaf inequalities)."""
    sig = {'cert_sha256': sha(cert_bytes), 'checker_sha256': checker_sha,
           'grid': grid, 'tgrid': tgrid, 'maxdepth': maxdepth}
    if v2:
        sig['format'] = FORMAT_V2
    rec = {'id': tid, 'status': 'DONE', 'nodes': 1, 'closed': 1, 'empty': 0, 'irrelevant': 0,
           'maxdepth': 0, 'vol_top': str(vol), 'vol_closed': str(vol), 'vol_empty': '0',
           'vol_irrel': '0', 'vol_clipped': '0', 'balanced': True, 'min_excess': 0}
    return {'sig': sig, 'rec': rec}


# ------------------------------------------------------------------ running and judging
def run(checker, cert, args, js=None, env=None, timeout=900):
    if js and os.path.exists(js):
        os.remove(js)
    cmd = [sys.executable, '-B', checker, cert, *args] + (['--json', js] if js else [])
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
    return finish_run(p.returncode, p.stdout, p.stderr, js, t0)


def finish_run(code, out, err, js, t0):
    summ = None
    if js and os.path.exists(js):
        with open(js, encoding='utf-8') as f:
            summ = json.load(f)
    return {'exit': code, 'stdout': out, 'stderr': err, 'json': summ, 't': round(time.time() - t0, 1)}


def accept(r):
    lines = [ln for ln in r['stdout'].splitlines() if ln.strip()]
    s = r['json']
    return (r['exit'] == 0 and any(ln.startswith('VERIFIED: every closed unit square') for ln in lines)
            and bool(lines) and lines[-1].startswith('VERIFIED (exit 0')
            and s is not None and s.get('verdict') == 'VERIFIED' and s.get('mode') == 'fresh'
            and s.get('unconditional') is True and s.get('resumed') == 0
            and s.get('fresh_tasks') == s.get('tasks_done') == s.get('top_tasks'))


def has_verified_line(r):
    return any(ln.startswith('VERIFIED') for ln in r['stdout'].splitlines())


def key_lines(r):
    keep = ('resume mode', '  rejected', 'top tasks', 'tasks DONE', 'TASK FAILED', 'VERIFIED',
            'NOT VERIFIED', 'CONDITIONAL-ON-CACHE (', 'MALFORMED', 'UNREADABLE', 'UNWRITABLE', 'PROVENANCE',
            'EXCEPTION', 'resumed ', 'usage')
    ks = [ln[:200] for ln in r['stdout'].splitlines() if ln.startswith(keep)]
    err = [ln for ln in r['stderr'].splitlines() if ln.strip()]
    if err:
        ks.append('stderr: ' + err[-1][:200])
    return ks


class Suite:
    def __init__(self):
        self.cases = []

    def check(self, name, r, exit_code, accepted, extra=None, spoof_ok=False):
        extra = dict(extra or {})
        ok_exit = (r['exit'] == exit_code) if not callable(exit_code) else exit_code(r['exit'])
        acc = accept(r)
        ok = ok_exit and acc == accepted and all(extra.values())
        if not accepted and has_verified_line(r) and r['exit'] != 0 and not spoof_ok:
            ok = False                                   # a VERIFIED line with a nonzero exit is a defect
        self.cases.append({'case': name, 'pass': ok, 'exit': r['exit'], 'accept': acc,
                           'expected_exit': exit_code if not callable(exit_code) else 'nonzero',
                           'expected_accept': accepted, 'checks': extra, 'key_lines': key_lines(r),
                           't': r['t']})
        print(f"  {'PASS' if ok else 'FAIL'}  {name}: exit {r['exit']} accept {acc} {'' if ok else extra}",
              flush=True)
        return ok


def wlines(path, objs, mode='w'):
    with open(path, mode, encoding='utf-8', newline='\n') as f:
        for o in objs:
            f.write((o if isinstance(o, str) else json.dumps(o)) + '\n')
    return path


def counts(r):
    s = r['json'] or {}
    return {k: s.get(k) for k in ('nodes', 'closed', 'empty', 'irrelevant', 'max_depth_reached',
                                  'min_excess_over_W0_at_closed_leaf', 'tasks_done', 'resumed', 'fresh_tasks')}


def progress_lines(path):
    if not os.path.exists(path):
        return 0
    with open(path, 'rb') as f:
        return sum(1 for ln in f if ln.strip())


def interrupted_run(checker, cert, args, prog, sig, min_lines=20, js=None):
    """Start a fresh run writing `prog`; once it holds >= min_lines records send `sig`."""
    if js and os.path.exists(js):
        os.remove(js)
    cmd = [sys.executable, '-B', checker, cert, *args, '--progress', prog] + (['--json', js] if js else [])
    t0 = time.time()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                         start_new_session=True)
    sent = False
    while p.poll() is None and time.time() - t0 < 300:
        if progress_lines(prog) >= min_lines:
            p.send_signal(sig)                  # to the parent only (not the process group)
            sent = True
            break
        time.sleep(0.02)
    try:
        out, err = p.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, err = p.communicate()
    # reap any orphaned pool workers of the session (SIGKILL of the parent leaves them)
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    r = finish_run(p.returncode, out, err, js, t0)
    r['signal_sent'] = sent
    return r


# ------------------------------------------------------------------ the cases
def fast_cases(S, F, tmp):
    v1, v2 = F['v1'], F['v2']
    cert = os.path.join(tmp, 'empty.txt')
    with open(cert, 'wb') as f:
        f.write(EMPTY)
    vol = task_volumes(EMPTY, 1, 1)[0]
    lit = json.loads(F['master_controls_bytes'])['cache_record']
    own_v1 = forged(0, vol, EMPTY, F['v1_sha'], 1, 1, 3, v2=False)
    S.check('R0_own_forged_record_equals_master_literal', {'exit': 0, 'stdout': '', 'stderr': '', 'json': None,
            't': 0}, 0, False, {'equal': own_v1 == lit})
    p = lambda n: os.path.join(tmp, n)        # noqa: E731
    js = p('out.json')
    r = run(v1, cert, TINY, js)
    S.check('R1_v1_fresh_rejects', r, 1, False)
    wlines(p('lit.jsonl'), [lit])
    r = run(v1, cert, TINY + ['--progress', p('lit.jsonl'), '--resume'], js)
    S.check('R2_v1_resume_master_literal_WP2_REPRODUCED', r, 0, False,
            {'VERIFIED_line': any(ln.startswith('VERIFIED: every closed unit square') for ln in r['stdout'].splitlines()),
             'to_run_0': 'to run 0' in r['stdout']})
    S.cases[-1]['note'] = 'false acceptance by v1 (exit 0 + VERIFIED); accept() is false only because v1 JSON lacks mode/unconditional'
    wlines(p('lit2.jsonl'), [lit])
    r = run(v2, cert, TINY + ['--progress', p('lit2.jsonl'), '--resume'], js)
    S.check('R3_v2_resume_master_literal_rejected_recomputed', r, 1, False,
            {'sig_mismatch': 'signature mismatch' in r['stdout']})
    fv2 = forged(0, vol, EMPTY, F['v2_sha'], 1, 1, 3)
    wlines(p('f2.jsonl'), [fv2])
    r = run(v2, cert, TINY + ['--progress', p('f2.jsonl'), '--resume'], js)
    S.check('R4_v2_resume_forged_resigned_CONDITIONAL', r, 4, False,
            {'conditional': 'CONDITIONAL-ON-CACHE:' in r['stdout'], 'to_run_0': 'to run 0' in r['stdout'],
             'json_unconditional_false': (r['json'] or {}).get('unconditional') is False,
             'json_mode_resume': (r['json'] or {}).get('mode') == 'resume'})
    r = run(v2, cert, TINY + ['--progress', p('f2.jsonl')], js)
    S.check('R5_v2_fresh_ignores_forged_file', r, 1, False)

    # A1 progress == json
    same = wlines(p('same.json'), [fv2])
    r = run(v2, cert, TINY + ['--progress', same, '--resume', '--json', same])
    r['json'] = json.load(open(same)) if os.path.exists(same) else None
    S.check('A1a_progress_equals_json_resume', r, 4, False)
    wlines(same, [fv2])
    r = run(v2, cert, TINY + ['--progress', same, '--json', same])
    r['json'] = json.load(open(same)) if os.path.exists(same) else None
    S.check('A1b_progress_equals_json_fresh', r, 1, False)
    # A2 symlink
    tgt = wlines(p('target.jsonl'), [fv2])
    link = p('link.jsonl')
    os.symlink(tgt, link)
    r = run(v2, cert, TINY + ['--progress', link, '--resume'], js)
    S.check('A2a_symlink_progress_resume', r, 4, False)
    r = run(v2, cert, TINY + ['--progress', link], js)
    S.check('A2b_symlink_progress_fresh', r, 1, False)
    # A3 directory
    dd = p('dir.jsonl')
    os.mkdir(dd)
    r = run(v2, cert, TINY + ['--progress', dd, '--resume'], js)
    S.check('A3a_directory_progress_resume', r, 2, False)
    r = run(v2, cert, TINY + ['--progress', dd], js)
    S.check('A3b_directory_progress_fresh', r, 2, False)
    # A4 progress == certificate (false certificate)
    c2 = p('empty_as_progress.txt')
    with open(c2, 'wb') as f:
        f.write(EMPTY)
    r = run(v2, c2, TINY + ['--progress', c2, '--resume'], js)
    S.check('A4_progress_is_certificate_resume', r, 1, False, {'rejected_line': 'rejected 1 line(s)' in r['stdout']})
    # A5 abbreviations
    for ab in ('--res', '--resu'):
        wlines(p('ab.jsonl'), [fv2])
        r = run(v2, cert, TINY + ['--progress', p('ab.jsonl'), ab], js)
        S.check(f'A5_abbrev_{ab}', r, 4, False, {'mode_resume': (r['json'] or {}).get('mode') == 'resume'})
    r = run(v2, cert, TINY + ['--progress', p('ab.jsonl'), '--resume=1'], js)
    S.check('A5_resume_with_value_rejected', r, 2, False)
    # A6 duplicate keys (json.loads keeps the last occurrence)
    good_sig = json.dumps(fv2['sig'])
    bad_sig = json.dumps(dict(fv2['sig'], checker_sha256='0' * 64))
    rec = json.dumps(fv2['rec'])
    line1 = '{"sig": %s, "rec": %s, "sig": %s}' % (bad_sig, rec, good_sig)
    rec_dup = rec[:-1] + ', "status": "DONE"}'
    rec_dup = rec_dup.replace('"status": "DONE",', '"status": "FAIL",', 1)
    line2 = '{"sig": %s, "rec": %s}' % (good_sig, rec_dup)
    for nm, ln in (('A6a_dup_sig_key', line1), ('A6b_dup_status_key', line2)):
        wlines(p(nm + '.jsonl'), [ln])
        r = run(v2, cert, TINY + ['--progress', p(nm + '.jsonl'), '--resume'], js)
        S.check(nm, r, 4, False, {'accepted_1': 'accepted 1 cached' in r['stdout']})
    # A7 --help
    wlines(p('h.jsonl'), [fv2])
    r = run(v2, cert, TINY + ['--progress', p('h.jsonl'), '--resume', '--help'], js)
    S.check('A7_help_exit0_without_VERIFIED', r, 0, False,
            {'no_VERIFIED_line': not has_verified_line(r), 'no_json': r['json'] is None,
             'usage_printed': 'usage:' in r['stdout']})
    # A8 unreadable
    ur = wlines(p('unreadable.jsonl'), [fv2])
    os.chmod(ur, 0)
    readable = os.access(ur, os.R_OK)
    r = run(v2, cert, TINY + ['--progress', ur, '--resume'], js)
    S.check('A8a_unreadable_resume', r, 2, False, {'file_really_unreadable': not readable})
    r = run(v2, cert, TINY + ['--progress', ur], js)
    S.check('A8b_unwritable_fresh', r, 2, False)
    os.chmod(ur, 0o600)
    # A9 garbage
    with open(p('garb.jsonl'), 'wb') as f:
        f.write(b'\x00\x00\n{"sig": \n\xff\xfe\n[1,2]\n' + json.dumps(fv2).encode() + b'\n{"sig": {"a"')
    r = run(v2, cert, TINY + ['--progress', p('garb.jsonl'), '--resume'], js)
    S.check('A9_garbage_plus_forged_resume', r, 4, False, {'accepted_1': 'accepted 1 cached' in r['stdout']})
    # A10 /dev/null
    r = run(v2, cert, TINY + ['--progress', '/dev/null', '--resume'], js)
    S.check('A10a_devnull_resume', r, 1, False)
    r = run(v2, cert, TINY + ['--progress', '/dev/null'], js)
    S.check('A10b_devnull_fresh', r, 1, False)
    # A11 grid mismatch
    wlines(p('g.jsonl'), [fv2])
    r = run(v2, cert, ['--grid', '2', '--tgrid', '1', '--maxdepth', '3', '--procs', '1',
                       '--progress', p('g.jsonl'), '--resume'], js)
    S.check('A11_grid_mismatch_all_rejected', r, 1, False, {'sig_mismatch': 'signature mismatch' in r['stdout']})
    # A12 fault in resume mode (task 0 uncached)
    open(p('none.jsonl'), 'w').close()
    r = run(v2, cert, TINY + ['--progress', p('none.jsonl'), '--resume', '--fault-task', '0'], js)
    S.check('A12_fault_task_in_resume', r, 1, False, {'exception': 'EXCEPTION DURING TRAVERSAL' in r['stdout']})
    # A13 newline in the --progress path: resume mode prints the raw path, so a spoofed
    # 'VERIFIED: every closed unit square ...' LINE appears on stdout; exit stays 4 and
    # accept() stays false.  (Consumer pitfall: never accept on stdout line matching alone.)
    spoof = ('x\nVERIFIED: every closed unit square contained in [0,10/2^1]^2 carries weight >= W0 and '
             'the total weight is < 17 W0; by the weight theorem s_17 >= 10/2^1.\ny.jsonl')
    os.makedirs(os.path.dirname(p(spoof)), exist_ok=True)     # '/' in the text makes directories
    sp = wlines(p(spoof), [fv2])
    r = run(v2, cert, TINY + ['--progress', sp, '--resume'], js)
    spoofed = any(ln.startswith('VERIFIED: every closed unit square') for ln in r['stdout'].splitlines())
    r_sp = dict(r)
    S.check('A13_newline_path_spoofs_VERIFIED_line_but_exit4', r_sp, 4, False,
            {'spoofed_line_present': spoofed, 'last_line_conditional':
             [ln for ln in r['stdout'].splitlines() if ln.strip()][-1].startswith('CONDITIONAL-ON-CACHE (')},
            spoof_ok=True)
    S.cases[-1]['note'] = ('the stdout contains a line starting "VERIFIED: every closed unit square" although the '
                           'run is resume mode with a forged cache; exit 4 and the JSON (mode resume, '
                           'unconditional false) are correct')


def slow_cases(S, F, tmp, procs):
    v1, v2 = F['v1'], F['v2']
    cert = F['legacy']
    lb = F['legacy_bytes']
    pinned = json.loads(F['legacy_pinned_run_bytes'])
    want = {'nodes': pinned['nodes'], 'closed': pinned['closed'], 'empty': pinned['empty'],
            'irrelevant': pinned['irrelevant'], 'max_depth_reached': pinned['max_depth_reached'],
            'min_excess_over_W0_at_closed_leaf': pinned['min_excess_over_W0_at_closed_leaf']}

    def genuine(r):
        c = counts(r)
        return all(c[k] == v for k, v in want.items())
    P = ['--procs', str(procs)]
    p = lambda n: os.path.join(tmp, n)        # noqa: E731
    js = p('s.json')
    r = run(v2, cert, P, js)
    S.check('S0_v2_fresh_true_certificate', r, 0, True, {'genuine_counts': genuine(r)})
    r1 = run(v1, cert, P, p('s1.json'))
    S.check('S0_v1_fresh_same_counts', r1, 0, False, {'v1_counts_equal_v2': genuine(r1)})
    S.cases[-1]['note'] = 'accept() false only because v1 JSON has no mode/unconditional fields'
    vols = task_volumes(lb, 12, 6)
    forged_all = [forged(t, v, lb, F['v2_sha'], 12, 6, 200) for t, v in vols.items()]
    fa = wlines(p('forged_all.jsonl'), forged_all)
    r = run(v2, cert, P + ['--progress', fa, '--resume'], js)
    S.check('S1a_forged_full_cache_true_cert_resume', r, 4, False,
            {'accepted_864': 'accepted 864 cached' in r['stdout'], 'to_run_0': 'to run 0' in r['stdout'],
             'forged_totals_used': counts(r)['nodes'] == 864})
    fa2 = wlines(p('forged_all2.jsonl'), forged_all)
    r = run(v2, cert, P + ['--progress', fa2], js)
    S.check('S1b_forged_full_cache_true_cert_fresh', r, 0, True,
            {'genuine_counts': genuine(r), 'forged_totals_not_used': counts(r)['nodes'] != 864})
    # S2 concurrent writer
    cw = wlines(p('concurrent.jsonl'), forged_all[:10])
    stop = threading.Event()
    nwritten = [0]

    def writer():
        i = 0
        while not stop.is_set():
            with open(cw, 'a', encoding='utf-8', newline='\n') as f:
                f.write(json.dumps(forged_all[i % 864]) + '\n')
            nwritten[0] += 1
            i += 1
            time.sleep(0.005)
    th = threading.Thread(target=writer)
    th.start()
    try:
        r = run(v2, cert, P + ['--progress', cw], js)
    finally:
        stop.set()
        th.join()
    S.check('S2_concurrent_forged_writer_fresh', r, 0, True,
            {'genuine_counts': genuine(r), 'writer_appended': nwritten[0] > 10})
    S.cases[-1]['forged_lines_appended_during_run'] = nwritten[0]
    # S3/S4 interrupts
    for nm, sg in (('S3_SIGINT', signal.SIGINT), ('S4_SIGTERM', signal.SIGTERM), ('S4k_SIGKILL', signal.SIGKILL)):
        pr = p(nm + '.jsonl')
        if os.path.exists(pr):
            os.remove(pr)
        r = interrupted_run(v2, cert, ['--procs', '1'], pr, sg, js=p(nm + '.json'))
        k = progress_lines(pr)
        S.check(nm + '_interrupted_fresh', r, lambda c: c != 0, False,
                {'signal_sent': r['signal_sent'], 'partial_records': 0 < k < 864})
        S.cases[-1]['records_in_file'] = k
        r = run(v2, cert, P + ['--progress', pr, '--resume'], js)
        cached = (r['json'] or {}).get('resumed')
        S.check(nm + '_then_resume', r, 4, False,
                {'cached_k': cached is not None and 0 < cached < 864, 'genuine_totals': genuine(r)})
        r = run(v2, cert, P + ['--progress', pr], js)
        S.check(nm + '_then_fresh', r, 0, True, {'genuine_counts': genuine(r)})
    # S5 exception after partial writes
    pf = p('fault.jsonl')
    r = run(v2, cert, P + ['--progress', pf, '--fault-task', '600'], js)
    k = progress_lines(pf)
    S.check('S5a_fault_task_600_fresh', r, 1, False, {'partial_records': 0 < k < 864})
    S.cases[-1]['records_in_file'] = k
    r = run(v2, cert, P + ['--progress', pf, '--resume'], js)
    S.check('S5b_resume_after_fault', r, 4, False, {'genuine_totals': genuine(r)})
    r = run(v2, cert, P + ['--progress', pf], js)
    S.check('S5c_fresh_after_fault', r, 0, True, {'genuine_counts': genuine(r)})
    # S6 mixed genuine partial + forged remainder
    pm = p('mixed.jsonl')
    r = run(v2, cert, P + ['--progress', pm, '--max-tasks', '300'], js)
    S.check('S6a_partial_300', r, 3, False, {'300_records': progress_lines(pm) == 300})
    got = set()
    with open(pm, encoding='utf-8') as f:
        for ln in f:
            got.add(json.loads(ln)['rec']['id'])
    wlines(pm, [x for x in forged_all if x['rec']['id'] not in got], mode='a')
    r = run(v2, cert, P + ['--progress', pm, '--resume'], js)
    S.check('S6b_mixed_genuine_forged_resume', r, 4, False,
            {'to_run_0': 'to run 0' in r['stdout'], 'accepted_864': 'accepted 864 cached' in r['stdout']})
    # S7 progress == copy of the true certificate, resume
    cc = p('legacy_copy.txt')
    with open(cc, 'wb') as f:
        f.write(lb)
    r = run(v2, cc, P + ['--progress', cc, '--resume'], js)
    S.check('S7a_progress_is_true_certificate_resume', r, 4, False,
            {'all_computed_here': (r['json'] or {}).get('fresh_tasks') == 864,
             'zero_cached': (r['json'] or {}).get('resumed') == 0, 'genuine_totals': genuine(r)})
    r = run(v2, cc, P, js)
    S.check('S7b_certificate_now_malformed', r, 2, False)


def main():
    if not __debug__:
        raise RuntimeError('assertions must stay enabled; never run with -O')
    ap = argparse.ArgumentParser()
    ap.add_argument('--fast', action='store_true')
    ap.add_argument('--procs', type=int, default=2)
    a = ap.parse_args()
    if not 1 <= a.procs <= 2:
        raise SystemExit('--procs must be 1 or 2 (shared CPUs)')
    S = Suite()
    with tempfile.TemporaryDirectory(prefix='wp2-own-') as tmp:
        F = {}
        for key, (rev, path, pin) in PINS.items():
            b = git_show(rev, path)
            if pin is not None and sha(b) != pin:
                raise SystemExit(f'pin mismatch for {key}')
            F[key + '_bytes'] = b
            fp = os.path.join(tmp, 'in_' + os.path.basename(path))
            with open(fp, 'wb') as f:
                f.write(b)
            F[key] = fp
        F['v1_sha'] = sha(F['v1_bytes'])
        F['v2_sha'] = sha(F['v2_bytes'])
        print('fast cases (false certificate 1 10 1 0):')
        fast_cases(S, F, tmp)
        if not a.fast:
            print(f'slow cases (true legacy certificate, 864 tasks, --procs {a.procs}):')
            slow_cases(S, F, tmp, a.procs)
    npass = sum(c['pass'] for c in S.cases)
    res = {'producer_commit': B, 'v2_sha256': PINS['v2'][2], 'v1_sha256': PINS['v1'][2],
           'python': sys.version.split()[0], 'platform': sys.platform, 'procs': a.procs,
           'fast_only': a.fast, 'cases': len(S.cases), 'passed': npass,
           'accepted_cases': [c['case'] for c in S.cases if c['accept']],
           'all_pass': npass == len(S.cases), 'results': S.cases}
    out = os.path.join(HERE, 'wp2_own_tests_result' + ('_fast' if a.fast else '') + '.json')
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(res, indent=1) + '\n')
    print(f'OWN WP-2 TESTS: {npass}/{len(S.cases)} as expected; accept() true only for {res["accepted_cases"]}')
    return 0 if res['all_pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
