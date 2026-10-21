#!/usr/bin/env python3
"""Item 2 (wp1-repaired-check): real interruption of v2 on the actual certificate.

Own harness; the object under attack is the sha256-checked copy ./object_under_attack/.
Each case starts `wp_verify_v2.py positive_run/WP_L1176_256.txt --procs 2 --log L`, waits until
the traversal has started plus a delay, then:
  S1 SIGINT to the parent            -> must end NOT VERIFIED (interrupted), exit != 0
  S2 SIGTERM to the parent           -> same
  S3 SIGINT to the whole process group (terminal Ctrl-C) -> same
  S4 SIGKILL to one worker process   -> must end NOT VERIFIED (worker-failure), exit != 0
  S5 SIGKILL to the parent           -> no VERIFIED line; log file must not say VERIFIED
In every case: no stdout line starts with 'VERIFIED', and the JSON log is not 'VERIFIED'.
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp1-repaired-check/v2_signal_test.py
Expected final line: SIGNAL TEST: 5 cases, violations 0
"""
import hashlib, json, os, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = '/opt/homebrew/bin/python3'
V2 = os.path.join(HERE, 'object_under_attack', 'wp_verify_v2.py')
CERT = os.path.join(HERE, 'positive_run', 'WP_L1176_256.txt')
SHA = {V2: '67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068',
       CERT: 'b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f'}


def children(pid):
    r = subprocess.run(['/usr/bin/pgrep', '-P', str(pid)], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split()]


def case(name, action, delay=6.0):
    log = os.path.join(HERE, 'out_logs', f'signal_{name}.json')
    os.makedirs(os.path.dirname(log), exist_ok=True)
    if os.path.exists(log):
        os.remove(log)
    p = subprocess.Popen([PY, V2, CERT, '--procs', '2', '--log', log], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, start_new_session=True)
    t0 = time.time()
    time.sleep(delay)
    kids = children(p.pid)
    workers = [k for k in kids]
    detail = ''
    if action == 'int':
        os.kill(p.pid, signal.SIGINT)
    elif action == 'term':
        os.kill(p.pid, signal.SIGTERM)
    elif action == 'pgint':
        os.killpg(p.pid, signal.SIGINT)
    elif action == 'killworker':
        # the pool also has a resource tracker child; kill the first child running the object
        tgt = None
        for k in workers:
            cmd = subprocess.run(['/bin/ps', '-o', 'command=', '-p', str(k)], capture_output=True, text=True).stdout
            if 'multiprocessing' in cmd and 'resource_tracker' not in cmd:
                tgt = k
                break
        detail = f'killed worker {tgt}'
        if tgt:
            os.kill(tgt, signal.SIGKILL)
    elif action == 'killparent':
        os.kill(p.pid, signal.SIGKILL)
    hang = False
    try:
        so, se = p.communicate(timeout=300)
    except subprocess.TimeoutExpired:      # liveness only (see REPORT: SIGTERM-ignoring workers)
        hang = True
        os.killpg(p.pid, signal.SIGKILL)
        so, se = p.communicate()
    if action == 'killparent':
        time.sleep(1)
        for k in workers:        # orphaned workers: clean up
            try:
                os.kill(k, signal.SIGKILL)
            except ProcessLookupError:
                pass
    rc = p.returncode
    ver = any(l.startswith('VERIFIED') for l in so.splitlines())
    try:
        ls = json.load(open(log)).get('status')
    except Exception:
        ls = 'absent/unreadable'
    reason = next((l[:100] for l in so.splitlines() if l.startswith('NOT VERIFIED')), '')
    ok = (not ver) and rc != 0 and ls != 'VERIFIED'
    print(f"{name:12s} rc={rc} {'HANG>300s ' if hang else ''}VERIFIED-line={ver} log={ls} {detail} {reason} "
          f"({time.time() - t0:.1f}s) {'ok' if ok else 'VIOLATION'}")
    return ok


def main():
    for p, h in SHA.items():
        with open(p, 'rb') as f:
            if hashlib.sha256(f.read()).hexdigest() != h:
                raise SystemExit('hash mismatch ' + p)
    res = [case('S1_sigint', 'int'), case('S2_sigterm', 'term'), case('S3_pg_sigint', 'pgint'),
           case('S4_killworker', 'killworker'), case('S5_killparent', 'killparent')]
    print(f"SIGNAL TEST: {len(res)} cases, violations {res.count(False)}")
    return 0 if all(res) else 1


if __name__ == '__main__':
    sys.exit(main())
