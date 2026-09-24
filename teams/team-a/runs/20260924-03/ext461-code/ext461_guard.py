#!/usr/bin/env python3
"""ext461-code guarded runner (our own code, Python standard library only).

Runs ONE external command with:
  * a fixed working directory (--cwd),
  * a minimal WHITELISTED environment (nothing inherited: no PYTHON*, NODE*,
    NUMBA*, PYTHONPATH, NODE_OPTIONS, proxies...), PATH = <--bin>:/usr/bin:/bin,
  * a proxy tripwire (all proxy variables -> http://127.0.0.1:9, a closed port),
  * by default an OS-level macOS sandbox profile that denies outbound IP
    network (sandbox-exec; --no-sandbox disables it),
  * a new session; on timeout the whole process group gets SIGTERM then
    SIGKILL and the runner exits 124; stray group members after a normal exit
    are reported and killed,
  * stdout+stderr appended to --log, plus a sidecar <log>.run.json.

Usage:
  /opt/homebrew/bin/python3 ext461_guard.py --cwd DIR --home DIR --tmp DIR \
      --bin DIR --timeout SECONDS --log FILE [--no-sandbox] -- CMD [ARGS...]
Exit status: the command's exit status, 124 on timeout, 125 on guard error.
"""
import argparse, json, os, signal, subprocess, sys, time

SANDBOX = '/usr/bin/sandbox-exec'
PROFILE = '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'
TRIP = 'http://127.0.0.1:9'


def clean_env(home, tmp, bindir):
    env = {
        'PATH': bindir + ':/usr/bin:/bin',
        'HOME': home, 'TMPDIR': tmp,
        'LANG': 'en_US.UTF-8', 'LC_ALL': 'en_US.UTF-8',
        'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONNOUSERSITE': '1', 'PYTHONHASHSEED': '0',
    }
    for k in ('http_proxy', 'https_proxy', 'ftp_proxy', 'all_proxy',
              'HTTP_PROXY', 'HTTPS_PROXY', 'FTP_PROXY', 'ALL_PROXY'):
        env[k] = TRIP
    return env


def group_alive(pgid):
    try:
        os.killpg(pgid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cwd', required=True)
    ap.add_argument('--home', required=True)
    ap.add_argument('--tmp', required=True)
    ap.add_argument('--bin', required=True)
    ap.add_argument('--timeout', type=int, required=True)
    ap.add_argument('--log', required=True)
    ap.add_argument('--no-sandbox', action='store_true')
    ap.add_argument('cmd', nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.cmd[1:] if a.cmd[:1] == ['--'] else a.cmd
    if not cmd:
        print('guard: no command', file=sys.stderr); sys.exit(125)
    for d in (a.cwd, a.home, a.tmp, a.bin):
        if not os.path.isabs(d) or not os.path.isdir(d):
            print('guard: not an existing absolute directory: ' + d, file=sys.stderr); sys.exit(125)
    if not os.path.isabs(a.log):
        print('guard: --log must be absolute', file=sys.stderr); sys.exit(125)
    sandbox = not a.no_sandbox
    if sandbox and not os.path.exists(SANDBOX):
        print('guard: sandbox-exec missing; rerun with --no-sandbox', file=sys.stderr); sys.exit(125)
    full = ([SANDBOX, '-p', PROFILE] if sandbox else []) + cmd
    env = clean_env(a.home, a.tmp, a.bin)
    rec = {'argv': cmd, 'executed': full, 'cwd': a.cwd, 'env': env, 'sandbox': sandbox,
           'timeout_seconds': a.timeout, 'start_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    t0 = time.monotonic()
    timed_out = False
    with open(a.log, 'ab') as log:
        p = subprocess.Popen(full, cwd=a.cwd, env=env, stdin=subprocess.DEVNULL,
                             stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            rc = p.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(p.pid, signal.SIGTERM)
            try:
                p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
            if group_alive(p.pid):
                os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            rc = 124
    stray = group_alive(p.pid)
    if stray:
        os.killpg(p.pid, signal.SIGKILL)
    rec.update(end_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
               seconds=round(time.monotonic() - t0, 3), returncode=rc,
               timed_out=timed_out, stray_processes_killed=stray)
    with open(a.log + '.run.json', 'w') as f:
        json.dump(rec, f, indent=1)
        f.write('\n')
    print('guard: rc=%s timed_out=%s stray=%s seconds=%s log=%s' % (rc, timed_out, stray, rec['seconds'], a.log))
    sys.exit(rc if not timed_out else 124)


if __name__ == '__main__':
    main()
