#!/usr/bin/env python3
"""O1 L3-valley RUNNER: adaptive, resumable, parallel driver of g4b's bisector engine (code/s42l3bf, byte-identical).

Every root: window G4B_W=1/10 deg, target U_HI + 2e-5 = 4675550093604551/10^15 (g4b, hard-coded in the engine).
  L1  1-degree FAR root of the cell            far_l3bf.py OUT 10 10 1   70  70  --cells k:l   --maxnodes L1CAP
  L2  if L1 capped: the 4 half-degree FAR roots  far_l3bf.py OUT 10 10 1/2 140 140 --cells k2:l2 --maxnodes L2CAP
  L3  for every capped half: its 4 quarter cells, LOCAL variant (32 frame orthants, the variant g4b measured at
      107-127 CPU-s per quarter cell)        bb_l3bf.py OUT t0 g0 1/4 --maxnodes L3CAP   (cap per orthant root)
  A cell still capped at L3 (or with status 'below' anywhere) is OPEN.  Nothing is retried beyond L3.
Jobs = one engine process each (single-threaded: OMP/OPENBLAS/MKL/NUMBA/VECLIB = 1).  Per job: certificate
jobs/Lx/<job>.jsonl, log jobs/Lx/<job>.log, result jobs/Lx/<job>.done.json (status, nodes, CPU user+sys from wait4).
Resume: jobs with a .done.json are skipped; interrupted jobs are restarted (the engine itself skips finished roots).

usage:
  o1run.py start  [--work DIR] [-j N] [--cells FILE] [--l1-cap N] [--l2-cap N] [--l3-cap N] [--max-level 1|2|3]
                  [--start-level 1|2|3 (TEST ONLY)] [--nice N]
  o1run.py status [--work DIR]
Graceful stop: create the file <work>/STOP (running jobs finish, no new ones start); Ctrl-C / SIGTERM stops at once
(running jobs are killed and restarted at the next start).
"""
import argparse, fcntl, json, os, platform, signal, socket, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import o1lib as L

ENGINE = os.path.join(HERE, 's42l3bf')
DEFAULTS = dict(l1_cap=20000, l2_cap=10000, l3_cap=3000, max_level=3, start_level=1)
ENV1 = dict(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', NUMBA_NUM_THREADS='1',
            VECLIB_MAXIMUM_THREADS='1', G4B_W='1/10', PYTHONDONTWRITEBYTECODE='1')
PRIOR_CPU = {1: 60.0, 2: 40.0, 3: 117.0}   # CPU-s per job before any measurement (L3: g4b P1/M1, 95-127 s)
MAX_ATTEMPTS = 3


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%S')


def wjson(fn, obj):
    tmp = fn + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, fn)


def die(msg):
    print('ERROR: ' + msg, file=sys.stderr)
    sys.exit(2)


# ------------------------------------------------------------------------------------------------------------ config
def load_config(work, a=None):
    fn = os.path.join(work, 'config.json')
    if os.path.exists(fn):
        cfg = json.load(open(fn))
        if a is not None:
            for key in DEFAULTS:
                v = getattr(a, key, None)
                if v is not None and v != cfg[key]:
                    die('%s=%s differs from this work dir (%s=%s, %s). Use a new --work dir.' % (key, v, key, cfg[key], fn))
            if a.cells is not None and L.sha256_file(a.cells) != cfg['cells_sha256']:
                die('--cells differs from the cell list of this work dir (%s)' % fn)
        return cfg
    if a is None:
        die('no config.json in %s (never started?)' % work)
    cells_src = a.cells or os.path.join(ROOT, 'cells', 'valley_203.txt')
    cells = L.read_cells(cells_src)
    os.makedirs(work, exist_ok=True)
    with open(os.path.join(work, 'cells.txt'), 'w') as f:
        f.write(''.join('%d:%d\n' % c for c in cells))
    cfg = {key: (getattr(a, key) if getattr(a, key) is not None else DEFAULTS[key]) for key in DEFAULTS}
    cfg.update(cells_source=os.path.abspath(cells_src), cells_sha256=L.sha256_file(cells_src), n_cells=len(cells),
               python=sys.executable, created=now(), host=socket.gethostname(), platform=platform.platform(),
               window='1/10', target=L.TARGET, engine='code/s42l3bf (g4b, byte-identical)')
    wjson(fn, cfg)
    return cfg


def job_cmd(py, jid, cert, cfg):
    level, a, b = L.parse_job_id(jid)
    if level == 1:
        return [py, '-u', 'far_l3bf.py', cert, '10', '10', '1', '70', '70', '--cells', '%d:%d' % (a, b),
                '--maxnodes', str(cfg['l1_cap'])]
    if level == 2:
        return [py, '-u', 'far_l3bf.py', cert, '10', '10', '1/2', '140', '140', '--cells', '%d:%d' % (a, b),
                '--maxnodes', str(cfg['l2_cap'])]
    t0, g0, _ = L.box(3, a, b)
    return [py, '-u', 'bb_l3bf.py', cert, str(t0), str(g0), '1/4', '--maxnodes', str(cfg['l3_cap'])]


def runs_of(work, jid):
    fn = L.job_paths(work, jid)['dir'] + '/' + jid + '.runs'
    out = []
    if os.path.exists(fn):
        for line in open(fn):
            try:
                out.append(json.loads(line))
            except Exception:
                pass
    return fn, out


# ------------------------------------------------------------------------------------------------------------ estimate
def estimate(cfg, done, need, running_elapsed):
    """remaining CPU-s: queued/running jobs + expected refinements (per-level mean CPU and refine fractions so far)."""
    cpu = {1: [], 2: [], 3: []}
    ref = {1: [0, 0], 2: [0, 0]}
    for r in done.values():
        cpu[r['level']].append(r.get('cpu_s', 0.0))
        if r['level'] in ref:
            ref[r['level']][0] += r['status'] == 'refine'
            ref[r['level']][1] += 1
    avg = {v: (sum(c) / len(c) if c else PRIOR_CPU[v]) for v, c in cpu.items()}
    f = {v: ((n + 0.5) / (m + 1.0)) for v, (n, m) in ref.items()}
    ml = cfg['max_level']
    spawn = {3: 0.0, 2: (f[2] * 4 * avg[3] if ml >= 3 else 0.0)}
    spawn[1] = f[1] * 4 * (avg[2] + spawn[2]) if ml >= 2 else 0.0
    rem = 0.0
    for jid in need:
        lev = L.parse_job_id(jid)[0]
        el = running_elapsed.get(jid)
        base = avg[lev] if el is None else max(avg[lev] - el, 0.1 * avg[lev])
        rem += base + spawn[lev]
    return rem, avg, f


def summarize(work, cfg, done, running_elapsed=None):
    running_elapsed = running_elapsed or {}
    cells = L.read_cells(os.path.join(work, 'cells.txt'))
    info, need = L.plan(cells, done, cfg['max_level'], cfg['start_level'])
    st = {'CLOSED': 0, 'OPEN': 0, 'PENDING': 0}
    per_level = {1: 0, 2: 0, 3: 0}
    for c, i in info.items():
        st[i['state']] += 1
        if i['state'] == 'CLOSED':
            per_level[i['level']] += 1
    jobs = {}
    for lev in (1, 2, 3):
        rs = [r for r in done.values() if r['level'] == lev]
        cnt = {}
        for r in rs:
            cnt[r['status']] = cnt.get(r['status'], 0) + 1
        jobs[lev] = dict(done=len(rs), counts=cnt, cpu_s=sum(r.get('cpu_s', 0.0) for r in rs),
                         nodes=sum(r.get('nodes', 0) for r in rs), queued=sum(1 for j in need if L.parse_job_id(j)[0] == lev))
    rem, avg, f = estimate(cfg, done, need, running_elapsed)
    return dict(cells=len(cells), states=st, closed_per_level=per_level, jobs=jobs, remaining_cpu_s=rem, avg=avg, frac=f,
                open=sorted(['%d:%d %s' % (c[0], c[1], ';'.join(i['reasons'])) for c, i in info.items() if i['state'] == 'OPEN']),
                need=need, info=info)


# ------------------------------------------------------------------------------------------------------------ start
class Job:
    def __init__(self, jid, p, t0, logf):
        self.jid, self.p, self.t0, self.logf = jid, p, t0, logf


class _NoUsage:
    ru_utime = 0.0
    ru_stime = 0.0


def cmd_start(a):
    work = os.path.abspath(a.work)
    os.makedirs(work, exist_ok=True)
    lockf = open(os.path.join(work, '.lock'), 'w')
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        die('another runner is active on %s (lock held)' % work)
    cfg = load_config(work, a)
    # orphans of a runner that was killed hard (SIGKILL / crash): refuse to start duplicates
    rj = os.path.join(work, 'runner.json')
    if os.path.exists(rj):
        try:
            old = json.load(open(rj))
        except Exception:
            old = {}
        alive = []
        for r in old.get('running', []):
            try:
                os.kill(r['pid'], 0)
            except OSError:
                continue
            try:
                cmdl = subprocess.run(['ps', '-o', 'command=', '-p', str(r['pid'])], capture_output=True, text=True).stdout
            except Exception:
                cmdl = ''
            if r['job'] in cmdl or ('.jsonl' in cmdl and ('far_l3bf' in cmdl or 'bb_l3bf' in cmdl)):
                alive.append('%s (pid %d)' % (r['job'], r['pid']))
        if alive:
            die('engine processes of a previous runner are still alive: %s. Kill exactly these PIDs first.' % ', '.join(alive))
    stopfile = os.path.join(work, 'STOP')
    if os.path.exists(stopfile):
        os.remove(stopfile)
        print('note: removed an old STOP file')
    workers = a.jobs or max(1, (os.cpu_count() or 2) - 1)
    py = sys.executable          # the interpreter that runs the runner (the venv); recorded in every job's cmd
    for lev in ('L1', 'L2', 'L3'):
        os.makedirs(os.path.join(work, 'jobs', lev), exist_ok=True)
    cells = L.read_cells(os.path.join(work, 'cells.txt'))
    margin = {c: L.cell_margin(*c) for c in cells}
    logf = open(os.path.join(work, 'runner.log'), 'a')

    quiet = {'on': a.quiet}

    def log(msg):
        line = '%s %s' % (now(), msg)
        logf.write(line + '\n'); logf.flush()
        if not quiet['on']:
            try:
                print(line, flush=True)
            except OSError:            # terminal gone
                quiet['on'] = True

    stop = {'sig': None}

    def on_sig(signum, frame):
        stop['sig'] = signum

    def on_hup(signum, frame):         # terminal closed: keep running, log to runner.log only
        quiet['on'] = True

    signal.signal(signal.SIGINT, on_sig)
    signal.signal(signal.SIGTERM, on_sig)
    signal.signal(signal.SIGHUP, on_hup)
    env = dict(os.environ)
    env.update(ENV1)
    nice = a.nice or 0
    started = time.time()
    running = {}
    done = L.load_done(work)
    log('runner start pid %d workers %d caps L1 %d L2 %d L3 %d max_level %d start_level %d python %s; %d cells, %d jobs done'
        % (os.getpid(), workers, cfg['l1_cap'], cfg['l2_cap'], cfg['l3_cap'], cfg['max_level'], cfg['start_level'], py,
           len(cells), len(done)))
    last_state = 0.0
    reported = {}

    def write_state(state):
        el = {j.jid: time.time() - j.t0 for j in running.values()}
        s = summarize(work, cfg, done, el)
        wjson(rj, dict(pid=os.getpid(), host=socket.gethostname(), started=time.strftime('%Y-%m-%dT%H:%M:%S', time.localtime(started)),
                       updated=now(), state=state, workers=workers, nice=nice,
                       running=[dict(job=j.jid, pid=j.p.pid, started=j.t0) for j in running.values()],
                       states=s['states'], closed_per_level=s['closed_per_level'], remaining_cpu_s=s['remaining_cpu_s']))
        return s

    def prio(jid):
        lev, x, y = L.parse_job_id(jid)
        return (-lev, margin[L.cell_of(lev, x, y)], jid)

    def launch(jid):
        pth = L.job_paths(work, jid)
        n = L.sanitize_job_file(jid, pth['cert'])
        cmd = job_cmd(py, jid, pth['cert'], cfg)
        lf = open(pth['log'], 'ab')
        lf.write(('# %s start %s (resume: %d lines kept) cmd: %s\n' % (now(), jid, n, ' '.join(cmd))).encode()); lf.flush()
        p = subprocess.Popen(cmd, cwd=ENGINE, stdout=lf, stderr=subprocess.STDOUT, env=env, start_new_session=True,
                             preexec_fn=(lambda: os.nice(nice)) if nice else None)
        running[jid] = Job(jid, p, time.time(), lf)
        log('START %s pid %d' % (jid, p.pid))

    def reap(j, status, ru, interrupted=False):
        rc = os.waitstatus_to_exitcode(status)
        j.p.returncode = rc
        wall = time.time() - j.t0
        j.logf.write(('# %s end rc %d wall %.1f s cpu %.1f s%s\n' % (now(), rc, wall, ru.ru_utime + ru.ru_stime,
                                                                     ' (interrupted by runner)' if interrupted else '')).encode())
        j.logf.close()
        pth = L.job_paths(work, j.jid)
        rfn, runs = runs_of(work, j.jid)
        c = L.classify(j.jid, pth['cert'])
        rec = dict(start=j.t0, end=time.time(), rc=rc, cpu_user=ru.ru_utime, cpu_sys=ru.ru_stime, wall=wall,
                   interrupted=interrupted, lines=c.get('lines', 0), result=c['status'])
        with open(rfn, 'a') as f:
            f.write(json.dumps(rec) + '\n')
        runs.append(rec)
        del running[j.jid]
        if interrupted:
            return
        lev = L.parse_job_id(j.jid)[0]
        failed_runs = sum(1 for r in runs if not r['interrupted'] and r['result'] == 'incomplete')
        if c['status'] == 'incomplete':
            if failed_runs < MAX_ATTEMPTS:
                log('RETRY %s (rc %d, %d/%d lines; attempt %d of %d failed)' % (j.jid, rc, c.get('lines', 0),
                                                                             len(L.expected_keys(j.jid)), failed_runs, MAX_ATTEMPTS))
                return
            c['status'] = 'error'
        cpu_u = sum(r['cpu_user'] for r in runs)
        cpu_s = sum(r['cpu_sys'] for r in runs)
        rec = dict(job=j.jid, level=lev, cell='%d:%d' % L.cell_of(lev, *L.parse_job_id(j.jid)[1:]), status=c['status'],
                   root_statuses=c['statuses'], nodes=c['nodes'], leaves=c['leaves'], tests=c['tests'], lps=c['lps'],
                   max_root_nodes=c['max_root_nodes'], max_depth=c['max_depth'], lines=c.get('lines', 0),
                   cpu_engine=round(c['cpu_engine'], 3), cpu_user=round(cpu_u, 3), cpu_sys=round(cpu_s, 3),
                   cpu_s=round(cpu_u + cpu_s, 3), wall_s=round(sum(r['wall'] for r in runs), 3), runs=len(runs), rc=rc,
                   cap={1: cfg['l1_cap'], 2: cfg['l2_cap'], 3: cfg['l3_cap']}[lev],
                   cert_sha256=L.sha256_file(pth['cert']) if os.path.exists(pth['cert']) else None,
                   cmd=' '.join(job_cmd(py, j.jid, pth['cert'], cfg)), finished=now(), host=socket.gethostname())
        wjson(pth['done'], rec)
        done[j.jid] = rec
        log('FINISH %s %s nodes %d (max/root %d) cpu %.1f s wall %.1f s' % (j.jid, c['status'], c['nodes'], c['max_root_nodes'],
                                                                          cpu_u + cpu_s, wall))

    def poll(j, block=False):
        try:
            return os.wait4(j.p.pid, 0 if block else os.WNOHANG)
        except ChildProcessError:          # cannot happen for our own children; treat as finished without rusage
            return j.p.pid, 0, _NoUsage()

    while True:
        for j in list(running.values()):          # reap finished jobs
            pid, status, ru = poll(j)
            if pid:
                reap(j, status, ru)
        if stop['sig'] is not None:
            log('signal %d: stopping %d running jobs (they restart at the next start)' % (stop['sig'], len(running)))
            for j in running.values():
                try:
                    os.killpg(j.p.pid, signal.SIGTERM)
                except OSError:
                    pass
            t_end = time.time() + 20
            while running and time.time() < t_end:
                for j in list(running.values()):
                    pid, status, ru = poll(j)
                    if pid:
                        reap(j, status, ru, interrupted=True)
                time.sleep(0.2)
            for j in list(running.values()):
                try:
                    os.killpg(j.p.pid, signal.SIGKILL)
                except OSError:
                    pass
                pid, status, ru = poll(j, block=True)
                reap(j, status, ru, interrupted=True)
            write_state('stopped')
            sys.exit(130)
        info, need = L.plan(cells, done, cfg['max_level'], cfg['start_level'])
        for c, i in info.items():
            if i['state'] != 'PENDING' and reported.get(c) != i['state']:
                reported[c] = i['state']
                log('CELL %d:%d %s%s' % (c[0], c[1], i['state'], (' at L%d' % i['level']) if i['state'] == 'CLOSED'
                                        else ' ' + ';'.join(i['reasons'])))
        queue = sorted((j for j in need if j not in running), key=prio)
        graceful = os.path.exists(stopfile)
        while queue and len(running) < workers and not graceful:
            launch(queue.pop(0))
        if not running:
            s = write_state('finished' if not queue else 'stopped (STOP file)')
            log('runner end: %d cells CLOSED (per level %s), %d OPEN, %d PENDING; wall %.1f h' % (
                s['states']['CLOSED'], s['closed_per_level'], s['states']['OPEN'], s['states']['PENDING'], (time.time() - started) / 3600))
            break
        if time.time() - last_state > 10:
            write_state('stopping (STOP file)' if graceful else 'running')
            last_state = time.time()
        time.sleep(0.5)


# ------------------------------------------------------------------------------------------------------------ status
def cmd_status(a):
    work = os.path.abspath(a.work)
    cfg = load_config(work)
    done = L.load_done(work)
    rj = os.path.join(work, 'runner.json')
    r = json.load(open(rj)) if os.path.exists(rj) else {}
    alive = False
    if r.get('pid') and r.get('state', '').startswith(('running', 'stopping')):
        try:
            os.kill(r['pid'], 0); alive = True
        except OSError:
            alive = False
    el = {x['job']: time.time() - x['started'] for x in r.get('running', [])} if alive else {}
    s = summarize(work, cfg, done, el)
    used = sum(x.get('cpu_s', 0.0) for x in done.values())
    run_cpu = sum(el.values())
    workers = r.get('workers', 1) if alive else max(1, (os.cpu_count() or 2) - 1)
    print('O1-l3-valley  work=%s  caps L1 %d / L2 %d / L3 %d per root, max level %d' % (work, cfg['l1_cap'], cfg['l2_cap'],
                                                                                        cfg['l3_cap'], cfg['max_level']))
    print('cells  : %d | CLOSED %d (L1 %d, L2 %d, L3 %d) | OPEN %d | pending %d' % (
        s['cells'], s['states']['CLOSED'], s['closed_per_level'][1], s['closed_per_level'][2], s['closed_per_level'][3],
        s['states']['OPEN'], s['states']['PENDING']))
    for lev in (1, 2, 3):
        j = s['jobs'][lev]
        print('jobs L%d: done %d %s | queued %d | nodes %d | CPU %.2f h' % (lev, j['done'], j['counts'], j['queued'] - sum(
            1 for x in el if L.parse_job_id(x)[0] == lev), j['nodes'], j['cpu_s'] / 3600))
    print('running: %d job(s) %s' % (len(el), ('(runner pid %d alive, %d workers, state %s, updated %s)' % (
        r['pid'], workers, r.get('state'), r.get('updated'))) if alive else '(no live runner)'))
    t0 = r.get('started')
    print('CPU    : %.2f CPU-h in finished jobs + ~%.2f CPU-h in running jobs' % (used / 3600, run_cpu / 3600))
    if s['states']['PENDING'] or el:
        print('ETA    : ~%.2f h wall (remaining ~%.1f CPU-h / %d workers; model: mean CPU/job L1 %.0f s, L2 %.0f s, L3 %.0f s; '
              'cap fraction L1 %.2f, L2 %.2f)' % (s['remaining_cpu_s'] / workers / 3600, s['remaining_cpu_s'] / 3600, workers,
                                                  s['avg'][1], s['avg'][2], s['avg'][3], s['frac'][1], s['frac'][2]))
    else:
        print('ETA    : nothing left to run%s' % ('' if not t0 else ' (runner started %s)' % t0))
    if s['open']:
        print('OPEN   : ' + ' | '.join(s['open']))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('start')
    p.add_argument('--work', default=os.path.join(ROOT, 'work'))
    p.add_argument('-j', '--jobs', type=int, default=None, help='parallel workers (default: cores - 1)')
    p.add_argument('--cells', default=None, help='cell list k:l (default cells/valley_203.txt)')
    p.add_argument('--l1-cap', dest='l1_cap', type=int, default=None)
    p.add_argument('--l2-cap', dest='l2_cap', type=int, default=None)
    p.add_argument('--l3-cap', dest='l3_cap', type=int, default=None)
    p.add_argument('--max-level', dest='max_level', type=int, choices=(1, 2, 3), default=None)
    p.add_argument('--start-level', dest='start_level', type=int, choices=(1, 2, 3), default=None, help='TEST ONLY')
    p.add_argument('--nice', type=int, default=0)
    p.add_argument('--quiet', action='store_true')
    p = sp.add_parser('status')
    p.add_argument('--work', default=os.path.join(ROOT, 'work'))
    a = ap.parse_args()
    if a.cmd == 'start':
        cmd_start(a)
    else:
        cmd_status(a)


if __name__ == '__main__':
    main()
