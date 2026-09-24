#!/usr/bin/env python3
"""Self-test of ext461_guard_v2.py (stdlib; runs no EXT461 code).

Usage: /opt/homebrew/bin/python3 -B guard_v2_selftest.py WORKDIR
WORKDIR must be a fresh directory (under the scratchpad). Cases:
  T1 normal exit 0 under the sandbox           -> rc 0, sidecar, no stray
  T2 exit 3                                     -> rc 3
  T3 timeout, process tree (bash + 2 sleeps)    -> rc 124, sidecar, no member left
  T4 timeout with os.killpg forced to raise PermissionError for every call
     (monkeypatched in-process; exercises the v1 crash path)  -> rc 124,
     per-member fallback in kill_log, no member left
  T5 sandbox: outbound connect to TEST-NET 192.0.2.1 is refused with PermissionError
  T6 environment is whitelisted (env printed by the child has only the keys)
Prints SELFTEST PASS/FAIL and writes WORKDIR/selftest.json.
"""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
GUARD = os.path.join(HERE, 'ext461_guard_v2.py')
PY = '/opt/homebrew/bin/python3'


def main():
    w = os.path.abspath(sys.argv[1])
    if os.path.exists(w):
        sys.exit('WORKDIR exists')
    dirs = {k: os.path.join(w, k) for k in ('cwd', 'home', 'tmp', 'bin', 'logs')}
    for d in dirs.values():
        os.makedirs(d)
    res, fails = {}, []

    def guard(name, timeout, cmd, patch=False):
        log = os.path.join(dirs['logs'], name + '.log')
        base = ['--cwd', dirs['cwd'], '--home', dirs['home'], '--tmp', dirs['tmp'], '--bin', dirs['bin'],
                '--timeout', str(timeout), '--log', log, '--']
        if patch:
            code = ('import os,sys,runpy\n'
                    'def bad(pg,sig):\n    raise PermissionError(1,"forced EPERM")\n'
                    'os.killpg=bad\nsys.argv=[%r]+%r\nrunpy.run_path(%r,run_name="__main__")\n'
                    % (GUARD, base + cmd, GUARD))
            argv = [PY, '-B', '-c', code]
        else:
            argv = [PY, '-B', GUARD] + base + cmd
        t = time.monotonic()
        p = subprocess.run(argv, capture_output=True, text=True)
        side = json.load(open(log + '.run.json'))
        out = open(log).read()
        return p.returncode, side, out, round(time.monotonic() - t, 2), p.stdout + p.stderr

    rc, s, o, t, g = guard('T1', 30, ['/bin/echo', 'hello'])
    res['T1'] = dict(rc=rc, seconds=t, sandbox=s['sandbox'], remaining=s['remaining_members_after'])
    if not (rc == 0 and 'hello' in o and s['sandbox'] and not s['timed_out'] and s['remaining_members_after'] == []):
        fails.append('T1')
    rc, s, o, t, g = guard('T2', 30, ['/bin/sh', '-c', 'exit 3'])
    res['T2'] = dict(rc=rc)
    if rc != 3 or s['returncode'] != 3:
        fails.append('T2')
    tree = ['/bin/bash', '-c', 'trap "" TERM; /bin/sleep 300 & /bin/sleep 300 & wait']
    for name, patch in (('T3', False), ('T4', True)):
        rc, s, o, t, g = guard(name, 3, tree, patch=patch)
        res[name] = dict(rc=rc, seconds=t, timed_out=s['timed_out'], kill_log=s['kill_log'][:8],
                         remaining=s['remaining_members_after'], guard_line=g.strip()[-160:])
        if not (rc == 124 and s['timed_out'] and s['remaining_members_after'] == [] and t < 60):
            fails.append(name)
        if patch and not any(e.startswith('kill(') and e.endswith(' ok') for e in s['kill_log']):
            fails.append(name + ' no per-member fallback')
    # Outbound connect to 192.0.2.1 (RFC 5737 TEST-NET-1, never routed): the sandbox must refuse it
    # locally with EPERM (PermissionError) instead of a timeout; no real host is ever contacted.
    rc, s, o, t, g = guard('T5', 60, [PY, '-B', '-c',
                                      'import socket\n'
                                      'try:\n socket.create_connection(("192.0.2.1",9),timeout=5); print("NET_OK")\n'
                                      'except PermissionError as e: print("NET_BLOCKED", type(e).__name__)\n'
                                      'except Exception as e: print("NET_OTHER", type(e).__name__)'])
    res['T5'] = dict(rc=rc, out=o.strip()[-120:])
    if 'NET_BLOCKED' not in o or 'NET_OK' in o:
        fails.append('T5')
    rc, s, o, t, g = guard('T6', 30, ['/usr/bin/env'])
    keys = sorted(l.split('=', 1)[0] for l in o.splitlines() if '=' in l)
    res['T6'] = dict(rc=rc, keys=keys)
    allowed = set(s['env']) | {'__CF_USER_TEXT_ENCODING', 'PWD', 'SHLVL', '_'}
    if rc != 0 or not set(keys) <= allowed:
        fails.append('T6')
    time.sleep(1)
    ps = subprocess.run(['/bin/ps', '-axo', 'pid=,command='], capture_output=True, text=True).stdout
    left = [l for l in ps.splitlines() if '/bin/sleep 300' in l]
    res['leftover_sleep_processes'] = len(left)
    if left:
        fails.append('leftover sleeps')
    res['status'] = 'SELFTEST PASS' if not fails else 'SELFTEST FAIL'
    res['fails'] = fails
    json.dump(res, open(os.path.join(w, 'selftest.json'), 'w'), indent=1)
    print(res['status'], fails)
    for k in ('T3', 'T4'):
        print(k, res[k]['rc'], res[k]['kill_log'], res[k]['remaining'])
    print('T5', res['T5']['out'])
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
