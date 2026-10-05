"""capped_run.py CAP_CPU_S WALL_S SUMMARY.json -- cmd ...
Runs cmd (already niced by the caller) in its own session; polls the CPU of the whole process group every 5 s (ps);
kills the group (SIGTERM, then SIGKILL) when the polled CPU exceeds CAP_CPU_S or the wall exceeds WALL_S.
Writes {rc, wall, cpu_rusage (wait4 of the direct child, incl. reaped descendants), cpu_poll_max, killed}."""
import os, sys, time, json, signal, subprocess
cap, wall, summ = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
cmd = sys.argv[sys.argv.index('--') + 1:]
t0 = time.time()
p = subprocess.Popen(cmd, start_new_session=True)
pg = p.pid; killed = None; pmax = 0.0
open(summ + '.pid', 'w').write(str(pg) + chr(10))     # process group of the child (kill -TERM -pgid)

def tree_cpu():
    try:
        out = subprocess.run(['ps', '-g', str(pg), '-o', 'time='], capture_output=True, text=True).stdout
    except Exception:
        return 0.0
    s = 0.0
    for l in out.split():
        parts = l.replace('-', ':').split(':')
        v = 0.0
        for x in parts:
            v = v * 60 + float(x)
        s += v
    return s

rus = None
while True:
    r = os.wait4(p.pid, os.WNOHANG)
    if r[0] != 0:
        rus = r; break
    c = tree_cpu(); pmax = max(pmax, c)
    if c > cap or time.time() - t0 > wall:
        killed = 'cpu' if c > cap else 'wall'
        try:
            os.killpg(pg, signal.SIGTERM)
        except ProcessLookupError:
            pass
        for _ in range(20):
            r = os.wait4(p.pid, os.WNOHANG)
            if r[0] != 0:
                rus = r; break
            time.sleep(0.5)
        if rus is None:
            try:
                os.killpg(pg, signal.SIGKILL)
            except ProcessLookupError:
                pass
            rus = os.wait4(p.pid, 0)
        break
    time.sleep(5)
st, ru = rus[1], rus[2]
rc = os.waitstatus_to_exitcode(st)
res = dict(cmd=' '.join(cmd)[:300], rc=rc, wall=round(time.time() - t0, 1), cpu_rusage=round(ru.ru_utime + ru.ru_stime, 1),
           cpu_poll_max=round(pmax, 1), killed=killed)
res['cpu'] = max(res['cpu_rusage'], res['cpu_poll_max'])
json.dump(res, open(summ, 'w')); print(json.dumps(res))
sys.exit(0)
