#!/usr/bin/env python3
"""ext461-code guarded runner (our own code, Python standard library only).

v2 (ext461-replay-2, run 20260924-04): the ONLY change against the approved
ext461_guard.py (sha256 c9f4dcd2...091f) is the kill path (OBJ-R1). On Darwin,
os.killpg(pgid, sig) can raise PermissionError (EPERM) for a group whose only
remaining members are zombies/unsignalable; v1 let that escape on timeout
(exit 1, no sidecar). v2: every killpg goes through kill_group(), which catches
ProcessLookupError/PermissionError and falls back to signalling each live
(non-zombie) group member individually, found with /bin/ps; liveness is
decided by /bin/ps (non-zombie members of the pgid), not by the EPERM of
killpg(pgid, 0); the sidecar is written in a finally block; the sidecar gets
the extra fields guard_version, kill_log and remaining_members_after.
Environment whitelist, empty cwd, proxy tripwire and sandbox-exec profile are
unchanged.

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


def group_members(pgid):
    """Live (non-zombie) processes whose process-group id is pgid, via /bin/ps."""
    try:
        out = subprocess.run(['/bin/ps', '-axo', 'pid=,pgid=,stat='], capture_output=True,
                             text=True, timeout=30).stdout
    except Exception:
        return None  # unknown
    mem = []
    for line in out.splitlines():
        f = line.split()
        if len(f) >= 3 and f[1] == str(pgid) and not f[2].startswith('Z'):
            mem.append(int(f[0]))
    return mem


def group_alive(pgid):
    m = group_members(pgid)
    if m is not None:
        return bool(m)
    try:  # fallback only if ps itself failed
        os.killpg(pgid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def kill_group(pgid, sig, klog):
    """Signal the group; never raises. Falls back to per-member signalling."""
    try:
        os.killpg(pgid, sig)
        klog.append('killpg(%d,%d) ok' % (pgid, sig))
        return
    except (ProcessLookupError, PermissionError) as e:
        klog.append('killpg(%d,%d) %s' % (pgid, sig, type(e).__name__))
    for pid in (group_members(pgid) or []):
        try:
            os.kill(pid, sig)
            klog.append('kill(%d,%d) ok' % (pid, sig))
        except (ProcessLookupError, PermissionError) as e:
            klog.append('kill(%d,%d) %s' % (pid, sig, type(e).__name__))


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
    rec['guard_version'] = 'v2'
    t0 = time.monotonic()
    timed_out = False
    klog = []
    rc, stray, remaining, p = 125, False, None, None
    try:
        with open(a.log, 'ab') as log:
            p = subprocess.Popen(full, cwd=a.cwd, env=env, stdin=subprocess.DEVNULL,
                                 stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                rc = p.wait(timeout=a.timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                kill_group(p.pid, signal.SIGTERM, klog)
                try:
                    p.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    pass
                if group_alive(p.pid):
                    kill_group(p.pid, signal.SIGKILL, klog)
                p.wait()
                rc = 124
        stray = group_alive(p.pid)
        if stray:
            kill_group(p.pid, signal.SIGKILL, klog)
            time.sleep(2)
        remaining = group_members(p.pid)
    finally:
        rec.update(end_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                   seconds=round(time.monotonic() - t0, 3), returncode=rc,
                   timed_out=timed_out, stray_processes_killed=stray,
                   kill_log=klog, remaining_members_after=remaining)
        with open(a.log + '.run.json', 'w') as f:
            json.dump(rec, f, indent=1)
            f.write('\n')
    print('guard: rc=%s timed_out=%s stray=%s seconds=%s remaining=%s log=%s'
          % (rc, timed_out, stray, rec['seconds'], remaining, a.log))
    sys.exit(rc if not timed_out else 124)


if __name__ == '__main__':
    main()
