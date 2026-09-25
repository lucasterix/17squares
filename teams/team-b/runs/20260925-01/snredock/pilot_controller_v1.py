"""SN-REDOCK pilot controller, version pilot_controller_v1 (Python 3 standard library; Windows; never run with -O).

Executes ONLY the authorized pilot (Stage 0, smoke, final-limit freeze, Stage P) of B-20260923-004 rev 11 from the
hashed prereg.json.  Stage W does not exist in this controller.

Budget enforcement (aggregate, across subprocesses):
  * every task (engine start, admission, control script) runs inside a Windows Job Object (winjob_v1): CPU of the task
    AND all its descendants is read from the job accounting; the controller's own CPU (time.process_time) is added;
  * caps, checked every 0.1 s while a task runs and before each task starts: stage CPU (stage0 600 s, smoke 600 s,
    stageP 1800 s), total pilot CPU 3000 s, total pilot elapsed controller time 3600 s; cumulative across
    invocations (read back from the ledger); on a cap the job is terminated (all its processes), the running start is
    recorded as UNRUN_TERMINATED (neither success nor failure) and every later start is listed as UNRUN;
  * at most 3 live processes: the controller plus ActiveProcessLimit = 2 inside the job (serial scheduling; a task
    that tries to exceed it gets ERROR_NOT_ENOUGH_QUOTA); KILL_ON_JOB_CLOSE kills the tasks if the controller dies.
  * three cost measures are recorded separately: CPU (job + controller), summed per-start wall time (engine +
    admission task wall per start), elapsed controller time (monotonic clock of each invocation, summed).
Ledger: ledger/pilot_ledger.jsonl, append-only, one JSON object per line, each line fsync'd, hash-chained
  (prev_sha256 = sha256 of the previous line's bytes).  A torn final line after an abrupt kill is tolerated and
  recorded on the next append; every fsync'd line survives termination.  Heartbeats every 5 s carry the meter.
Retention (CONSTRUCTION_RULES_v2): every engine record (raw numeric original, 17 significant digits) is kept under
  stages/<stage>/records/ (written by the engine, never overwritten); apparent improvements (container side < U, or
  tight side < U for a zero-overlap state) are copied to FROZEN/, near-threshold cases (side in [U, U+1e-6] or any
  float residual in (-1e-9, 0)) to NEAR_U/, BEFORE any exact repair; the best candidate per stratum is tracked
  (ledger 'best_update', stages/<stage>/BEST_<arm>.json at stage end); failed and unrun starts keep their metadata
  (seed, seed source, caps, stop reason) in the ledger.
M4: every start_end event carries the float classification (k, short-neighbour edges, components) of the initial and
  the best state; admitted exact files carry the exact classification (sn_admit_v1).  Group labels are only the
  parametrization.
usage (from anywhere):
  python pilot_controller_v1.py pilot            Stage 0 -> (S1 gate) -> smoke -> freeze -> Stage P, one invocation
  python pilot_controller_v1.py stage0|smoke|freeze|stageP
  python pilot_controller_v1.py status [--ledger PATH]
  python pilot_controller_v1.py verify-ledger [--ledger PATH]
  python pilot_controller_v1.py run-test --plan PLAN.json --ledger PATH --outdir DIR [--inject-cap-seconds X]
      (Stage-0 controls only; refuses the real ledger; test plans run engine starts without admission)
"""
import argparse, datetime, hashlib, json, math, os, platform, subprocess, sys, time, uuid
sys.dont_write_bytecode = True  # keep pinned directories free of __pycache__
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sn_classify_v1 as C  # noqa: E402
import winjob_v1 as W  # noqa: E402

VERSION = 'pilot_controller_v1'
U_FLOAT = 4.67553009360455
CAPS = {'stage0': 600.0, 'smoke': 600.0, 'stageP': 1800.0}
TOTAL_CPU_CAP = 3000.0
ELAPSED_CAP = 3600.0
ACTIVE_LIMIT = 2
POLL = 0.1
HEARTBEAT = 5.0
LEDGER_REAL = os.path.join(HERE, 'ledger', 'pilot_ledger.jsonl')
PREREG = os.path.join(HERE, 'prereg.json')
PREREG_SHA_FILE = os.path.join(HERE, 'prereg.sha256')
FINAL_LIMITS = os.path.join(HERE, 'prereg_final_limits.json')
NODE = 'node'
TASK_ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    with open(p, 'rb') as f:
        return sha_bytes(f.read())


def rel(p):
    return os.path.relpath(os.path.abspath(p), HERE).replace(os.sep, '/')


def absp(r):
    return os.path.join(HERE, *r.split('/'))


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def write_json_new(path, obj):
    """Create a new file; never overwrite (retention and freezing are write-once)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=1)
        f.write('\n')
    return sha_file(path)


# ------------------------------------------------------------------ ledger ----
def read_ledger(path):
    """Returns (events, problems, prev_sha, torn_tail).  Verifies seq and the hash chain of complete lines."""
    events, problems, prev, torn = [], [], 'genesis', None
    if not os.path.exists(path):
        return events, problems, prev, torn
    data = open(path, 'rb').read()
    lines = data.split(b'\n')
    tail = lines[-1]
    body = lines[:-1]
    pending_fragment = None
    for ln in body:
        try:
            ev = json.loads(ln.decode('utf-8'))
        except Exception:
            pending_fragment = sha_bytes(ln)
            continue
        if pending_fragment is not None:
            if ev.get('event') != 'torn_tail_recorded' or ev.get('fragment_sha256') != pending_fragment:
                problems.append(f'unrecorded torn line before seq {ev.get("seq")}')
            pending_fragment = None
        if ev.get('prev_sha256') != prev:
            problems.append(f'hash chain broken at seq {ev.get("seq")}')
        if ev.get('seq') != len(events):
            problems.append(f'seq gap at {ev.get("seq")} (expected {len(events)})')
        prev = sha_bytes(ln + b'\n')
        events.append(ev)
    if pending_fragment is not None:
        problems.append('torn line not followed by torn_tail_recorded')
    if tail:
        # a final line without its newline: a complete, chain-valid event is kept (only the newline is missing);
        # anything else is a torn fragment that the next writer records
        try:
            ev = json.loads(tail.decode('utf-8'))
            ok = ev.get('prev_sha256') == prev and ev.get('seq') == len(events)
        except Exception:
            ok = False
        if ok:
            events.append(ev)
            prev = sha_bytes(tail + b'\n')
            torn = ('complete_without_newline', tail)
        else:
            torn = ('fragment', tail)
    return events, problems, prev, torn


class Ledger:
    def __init__(self, path):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.events, self.problems, self.prev, torn = read_ledger(path)
        if self.problems:
            raise RuntimeError('ledger integrity problems: ' + '; '.join(self.problems))
        self.f = open(path, 'ab')
        if torn:
            self.f.write(b'\n')
            self.f.flush()
            os.fsync(self.f.fileno())
            if torn[0] == 'fragment':
                self.append({'event': 'torn_tail_recorded', 'fragment_sha256': sha_bytes(torn[1]), 'fragment_len': len(torn[1])})

    def append(self, ev):
        ev = dict(ev)
        ev['seq'] = len(self.events)
        ev['t_utc'] = now()
        ev['prev_sha256'] = self.prev
        line = (json.dumps(ev, sort_keys=True, separators=(',', ':')) + '\n').encode('utf-8')
        self.f.write(line)
        self.f.flush()
        os.fsync(self.f.fileno())
        self.prev = sha_bytes(line)
        self.events.append(ev)
        return ev


# ------------------------------------------------------------ accounting ----
class Meter:
    def __init__(self):
        self.jobs = []
        self.cpu0 = 0.0          # the controller's whole process CPU (imports included) is counted
        self.w0 = time.monotonic()

    def new_job(self, backstop=None):
        j = W.Job(active_limit=ACTIVE_LIMIT, user_time_backstop_s=backstop)
        self.jobs.append(j)
        return j

    def controller_cpu(self):
        return time.process_time() - self.cpu0

    def cpu(self):
        return sum(j.cpu_seconds() for j in self.jobs) + self.controller_cpu()

    def elapsed(self):
        return time.monotonic() - self.w0


class Budget:
    def __init__(self, name, cap, base, fn):
        self.name, self.cap, self.base, self.fn = name, float(cap), float(base), fn
        self.start = fn()

    def used(self):
        return self.base + self.fn() - self.start

    def exceeded(self):
        return self.used() >= self.cap


def cumulative(events):
    """Per-invocation last meter -> cumulative CPU per stage, total CPU and elapsed (real pilot ledger)."""
    last = {}
    for ev in events:
        m = ev.get('meter')
        if m and ev.get('invocation'):
            last[ev['invocation']] = m
    stage = {}
    total_cpu = 0.0
    elapsed = 0.0
    for m in last.values():
        total_cpu += m['invocation_cpu']
        elapsed += m['invocation_elapsed']
        for s, v in m.get('stage_cpu', {}).items():
            stage[s] = stage.get(s, 0.0) + v
    return {'stage_cpu': stage, 'total_cpu': total_cpu, 'elapsed': elapsed}


class Ctx:
    def __init__(self, ledger, test=False):
        self.ledger = ledger
        self.meter = Meter()
        self.inv = uuid.uuid4().hex
        self.test = test
        self.stage_cpu = {}          # stage -> cpu used in this invocation
        self.stage_base = {}         # stage -> meter cpu at stage start in this invocation
        self.current_stage = None
        self.last_hb = 0.0

    def meter_snapshot(self):
        sc = dict(self.stage_cpu)
        if self.current_stage is not None:
            sc[self.current_stage] = sc.get(self.current_stage, 0.0) + self.meter.cpu() - self.stage_base[self.current_stage]
        return {'invocation_cpu': self.meter.cpu(), 'invocation_elapsed': self.meter.elapsed(),
                'controller_cpu': self.meter.controller_cpu(), 'stage_cpu': sc}

    def log(self, ev):
        ev = dict(ev)
        ev['invocation'] = self.inv
        ev['meter'] = self.meter_snapshot()
        return self.ledger.append(ev)

    def heartbeat(self, budgets):
        t = time.monotonic()
        if t - self.last_hb >= HEARTBEAT:
            self.last_hb = t
            self.log({'event': 'heartbeat', 'budgets': {b.name: [b.used(), b.cap] for b in budgets}})

    def begin_stage(self, s):
        self.current_stage = s
        self.stage_base[s] = self.meter.cpu()

    def end_stage(self):
        s = self.current_stage
        self.stage_cpu[s] = self.stage_cpu.get(s, 0.0) + self.meter.cpu() - self.stage_base[s]
        self.current_stage = None


def run_task(ctx, job, task_id, args, budgets, logdir, kill_after=None):
    os.makedirs(logdir, exist_ok=True)
    out_p = os.path.join(logdir, f'{task_id}.stdout.txt')
    err_p = os.path.join(logdir, f'{task_id}.stderr.txt')
    cpu0 = job.cpu_seconds()
    w0 = time.monotonic()
    for b in budgets:
        if b.exceeded():
            return {'status': 'not_started_cap', 'cap': b.name}
    try:
        with open(out_p, 'wb') as fo, open(err_p, 'wb') as fe:
            p = job.spawn(args, cwd=HERE, stdout=fo, stderr=fe, env=TASK_ENV)
    except OSError as e:
        res = {'status': 'spawn_failed', 'error': str(e), 'exit': None, 'cpu_s': 0.0, 'wall_s': time.monotonic() - w0}
        ctx.log(dict({'event': 'task_end', 'task': task_id}, **res))
        return res
    ctx.log({'event': 'task_begin', 'task': task_id, 'pid': p.pid, 'args': [a if not os.path.isabs(a) else rel(a) for a in args]})
    status, cap = 'exited', None
    while p.poll() is None:
        time.sleep(POLL)
        hit = [b for b in budgets if b.exceeded()]
        if hit:
            job.terminate()
            p.wait()
            status, cap = 'terminated_cap', hit[0].name
            break
        if kill_after is not None and time.monotonic() - w0 >= kill_after:
            p.kill()          # abrupt TerminateProcess of the task's main process only (termination test)
            p.wait()
            status = 'killed_by_design'
            break
        ctx.heartbeat(budgets)
    t_wait = time.monotonic()
    while job.accounting()['active_processes'] > 0 and time.monotonic() - t_wait < 10:
        time.sleep(POLL)
    lingering = job.accounting()['active_processes']
    if lingering:
        job.terminate()
    res = {'status': status, 'cap': cap, 'exit': p.returncode, 'pid': p.pid, 'cpu_s': job.cpu_seconds() - cpu0,
           'wall_s': time.monotonic() - w0, 'lingering_killed': lingering, 'stdout': rel(out_p), 'stderr': rel(err_p)}
    hit = [b.name for b in budgets if b.exceeded()]
    if status == 'exited' and hit:
        res['cap_after_exit'] = hit
    ctx.log(dict({'event': 'task_end', 'task': task_id}, **res))
    return res


# --------------------------------------------------------------- prereg ----
def load_prereg():
    raw = open(PREREG, 'rb').read()
    h = sha_bytes(raw)
    want = open(PREREG_SHA_FILE, encoding='utf-8').read().split()[0]
    if h != want:
        raise RuntimeError(f'prereg.json sha256 {h} != prereg.sha256 {want}')
    pr = json.loads(raw)
    bad = []
    for pin in pr['pins']:
        got = sha_file(absp(pin['path']))
        if got != pin['sha256']:
            bad.append(f"{pin['path']}: {got} != {pin['sha256']}")
    if bad:
        raise RuntimeError('pinned files changed: ' + '; '.join(bad))
    me = [p for p in pr['pins'] if p['path'] == 'pilot_controller_v1.py']
    if not me or me[0]['sha256'] != sha_file(os.path.abspath(__file__)):
        raise RuntimeError('this controller is not the pinned one')
    caps = pr['budgets']
    if (caps['stage0_cpu_s'], caps['smoke_cpu_s'], caps['stageP_cpu_s'], caps['total_cpu_s'], caps['elapsed_s'], caps['max_processes']) != \
            (CAPS['stage0'], CAPS['smoke'], CAPS['stageP'], TOTAL_CPU_CAP, ELAPSED_CAP, ACTIVE_LIMIT + 1):
        raise RuntimeError('prereg budgets differ from the controller constants')
    if pr.get('stage_W_authorized') is not False:
        raise RuntimeError('prereg must state stage_W_authorized = false')
    return pr, h


def aux_run(meter, args):
    """Read-only helper subprocess (git rev-parse/status, node --version) inside a metered job, so its CPU counts."""
    j = meter.new_job()
    try:
        p = j.spawn(args, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=TASK_ENV)
        out, _ = p.communicate(timeout=60)
        return out.decode('utf-8', 'replace').strip()
    except Exception as e:
        return 'ERROR ' + str(e)
    finally:
        j.close()


def git_head(meter):
    head = aux_run(meter, ['git', '-C', HERE, 'rev-parse', 'HEAD'])
    st = aux_run(meter, ['git', '-C', HERE, 'status', '--porcelain', '--', '.'])
    return {'head': head, 'dirty_entries_in_worker_dir': len([x for x in st.splitlines() if x.strip()]),
            'note': 'read-only git; the source commit of the pinned code is the first commit containing these bytes'}


# --------------------------------------------------------------- starts ----
def completed_ids(events, stage):
    done = {}
    for ev in events:
        if ev.get('stage') == stage and ev.get('event') in ('start_end',):
            done[ev['id']] = ev['outcome']
        if ev.get('stage') == stage and ev.get('event') == 'start_begin':
            done.setdefault(ev['id'], 'INTERRUPTED')
    return done


def poses_of(expanded):
    return [(float(x), float(y), float(t)) for x, y, t in expanded]


def retention(rec, Lc):
    reasons_frozen, reasons_near = [], []
    zero = rec['rigid_zero_overlap']
    tight = float(rec['best']['tight_side'])
    if Lc < U_FLOAT:
        reasons_frozen.append('container side < U')
    if zero and tight < U_FLOAT:
        reasons_frozen.append('zero-overlap state with tight side < U')
    if U_FLOAT <= Lc <= U_FLOAT + 1e-6:
        reasons_near.append('container side in [U, U+1e-6]')
    if zero and U_FLOAT <= tight <= U_FLOAT + 1e-6:
        reasons_near.append('zero-overlap tight side in [U, U+1e-6]')
    for key in ('residual_wall', 'residual_pair'):
        v = float(rec['best'][key])
        if -1e-9 < v < 0:
            reasons_near.append(f'{key} in (-1e-9, 0)')
    return reasons_frozen, reasons_near


def retain(stage_dir, rid, rec_path, reasons, klass, meta):
    d = os.path.join(stage_dir, klass)
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, f'{rid}.json')
    raw = open(rec_path, 'rb').read()
    with open(dst, 'xb') as f:
        f.write(raw)
    side = write_json_new(os.path.join(d, f'{rid}.retention.json'), dict(meta, retention_class=klass, reasons=reasons,
                                                                        record_copy=rel(dst), record_sha256=sha_bytes(raw)))
    return {'class': klass, 'copy': rel(dst), 'sha256': sha_bytes(raw), 'meta_sha256': side}


def run_starts(ctx, stage, starts, budgets, stage_dir, admission, pins_meta, max_starts=None):
    events = ctx.ledger.events
    done = completed_ids(events, stage)
    successes = [(ev['id'], poses_of(ev['best_expanded']), float(ev['L'])) for ev in events
                 if ev.get('stage') == stage and ev.get('event') == 'start_end' and ev.get('outcome') == 'SUCCESS']
    initials = [(ev['id'], poses_of(ev['initial_expanded'])) for ev in events
                if ev.get('stage') == stage and ev.get('event') == 'start_end' and ev.get('initial_expanded')]
    best = {}
    for ev in events:
        if ev.get('stage') == stage and ev.get('event') == 'best_update':
            best[ev['arm']] = ev
    job = ctx.meter.new_job(backstop=min(b.cap - b.used() for b in budgets if b.name.endswith('cpu')) + 5.0)
    unrun, stop, n_run = [], None, 0
    for st in starts:
        sid = st['id']
        if sid in done:
            continue
        if stop is None:
            hit = [b.name for b in budgets if b.exceeded()]
            if hit:
                stop = {'reason': 'cap', 'cap': hit[0]}
                ctx.log({'event': 'cap_reached', 'stage': stage, 'cap': hit[0], 'budgets': {b.name: [b.used(), b.cap] for b in budgets}})
            elif max_starts is not None and n_run >= max_starts:
                stop = {'reason': 'max_starts'}
        if stop is not None:
            unrun.append({'id': sid, 'arm': st['arm'], 'index': st['index'], 'seedA': st['seedA'], 'seedB': st['seedB'],
                          'seed_source': st['seed_source']})
            continue
        n_run += 1
        r = run_one_start(ctx, job, stage, st, budgets, stage_dir, admission, pins_meta, successes, initials, best)
        if r['outcome'] == 'UNRUN_TERMINATED':
            stop = {'reason': 'cap', 'cap': r.get('cap')}
            ctx.log({'event': 'cap_reached', 'stage': stage, 'cap': r.get('cap'), 'during': sid,
                     'budgets': {b.name: [b.used(), b.cap] for b in budgets}})
        elif r.get('S3'):
            stop = {'reason': 'S3'}
            ctx.log({'event': 'STOP_S3', 'stage': stage, 'id': sid, 'note': 'exact L < U confirmed by every checker: stop all CPU, preserve bytes, deliver admission evidence'})
        elif r.get('S4'):
            stop = {'reason': 'S4'}
            ctx.log({'event': 'STOP_S4', 'stage': stage, 'id': sid, 'reasons': r.get('S4_reasons')})
    for arm, ev in best.items():
        p = os.path.join(stage_dir, f'BEST_{arm}.json')
        if not os.path.exists(p):
            write_json_new(p, {'arm': arm, 'best': ev})
    job.close()
    return {'unrun': unrun, 'stop': stop, 'n_run_this_invocation': n_run}


def run_one_start(ctx, job, stage, st, budgets, stage_dir, admission, pins_meta, successes, initials, best):
    sid = st['id']
    jdir, rdir, adir, ldir = (os.path.join(stage_dir, x) for x in ('jobs', 'records', 'admission', 'logs'))
    for d in (jdir, rdir, adir, ldir):
        os.makedirs(d, exist_ok=True)
    jobfile = os.path.join(jdir, f'{sid}.json')
    recfile = os.path.join(rdir, f'{sid}.json')
    if os.path.exists(recfile):
        raise RuntimeError(f'record {recfile} exists; a start is never rerun')
    jspec = {'id': sid, 'stage': stage, 'arm': st['arm'], 'index': st['index'], 'seedA': st['seedA'], 'seedB': st['seedB'],
             'seed_source': st['seed_source'], 'pieces': st['pieces'], 'pieces_sha256': st['pieces_sha256'], 'L': st['L'],
             'caps': st['caps']}
    if 'init' in st:
        jspec['init'] = st['init']
    jsha = write_json_new(jobfile, jspec)
    meta = {'id': sid, 'stage': stage, 'arm': st['arm'], 'index': st['index'], 'seedA': st['seedA'], 'seedB': st['seedB'],
            'seed_source': st['seed_source'], 'caps': st['caps'], 'L': st['L']}
    ctx.log(dict({'event': 'start_begin', 'job': rel(jobfile), 'job_sha256': jsha}, **meta))
    t = run_task(ctx, job, f'{sid}.engine', [NODE, absp('sn_redock_v1.js'), 'start', jobfile, recfile], budgets, ldir)
    cost = {'engine_cpu_s': t.get('cpu_s'), 'engine_wall_s': t.get('wall_s'), 'admission_cpu_s': 0.0, 'admission_wall_s': 0.0}
    if t['status'] in ('terminated_cap', 'not_started_cap'):
        ev = ctx.log(dict({'event': 'start_end', 'outcome': 'UNRUN_TERMINATED', 'cap': t.get('cap'), 'cost': cost}, **meta))
        return {'outcome': 'UNRUN_TERMINATED', 'cap': t.get('cap')}
    if t['exit'] != 0 or not os.path.exists(recfile):
        ctx.log(dict({'event': 'start_end', 'outcome': 'FAILURE', 'reason': 'engine_error', 'exit': t['exit'], 'cost': cost}, **meta))
        return {'outcome': 'FAILURE'}
    raw = open(recfile, 'rb').read()
    rec = json.loads(raw)
    if rec['engine_sha256'] != pins_meta['engine'] or rec['core_sha256_at_load'] != pins_meta['core'] or rec['core_sha256_at_end'] != pins_meta['core']:
        raise RuntimeError('engine or core hash in the record differs from the pin')
    Lc = float(rec['job']['L'])
    ini = poses_of(rec['initial']['expanded'])
    bst = poses_of(rec['best']['expanded'])
    cls_ini = C.classify_float(ini)
    cls_best = C.classify_float(bst)
    dup_start = None
    for oid, op in initials:
        if C.same_start(ini, op):
            dup_start = oid
            break
    initials.append((sid, ini))
    fr, nr = retention(rec, Lc)
    ret = []
    rmeta = dict(meta, runner={'engine_sha256': rec['engine_sha256'], 'core_sha256': rec['core_sha256_at_load']},
                 algorithm=rec['version'], source_commit=pins_meta.get('git'), E=rec['best']['E'],
                 residual_wall=rec['best']['residual_wall'], residual_pair=rec['best']['residual_pair'],
                 tight_side=rec['best']['tight_side'], note='raw numeric original; never overwritten; exact decision is a separate file')
    if fr:
        ret.append(retain(stage_dir, sid, recfile, fr, 'FROZEN', rmeta))
    if nr:
        ret.append(retain(stage_dir, sid, recfile, nr, 'NEAR_U', rmeta))
    decision, dsha, S3, S4, S4r, cls_exact, Lx = None, None, False, False, None, None, None
    if admission and rec['rigid_zero_overlap']:
        ta = run_task(ctx, job, f'{sid}.admit', [sys.executable, absp('sn_admit_v1.py'), recfile, adir], budgets, ldir)
        cost['admission_cpu_s'] = ta.get('cpu_s')
        cost['admission_wall_s'] = ta.get('wall_s')
        if ta['status'] in ('terminated_cap', 'not_started_cap'):
            ctx.log(dict({'event': 'start_end', 'outcome': 'UNRUN_TERMINATED', 'cap': ta.get('cap'), 'stage_reached': 'admission',
                          'record': rel(recfile), 'record_sha256': sha_bytes(raw), 'cost': cost}, **meta))
            return {'outcome': 'UNRUN_TERMINATED', 'cap': ta.get('cap')}
        dpath = os.path.join(adir, f'{sid}_sn_decision.json')
        if ta['exit'] == 0 and os.path.exists(dpath):
            d = json.load(open(dpath))
            decision, dsha = d['decision'], sha_file(dpath)
            S3, S4, S4r = d['S3'], d['S4'], d['S4_reasons']
            cls_exact = d.get('classification_exact')
            Lx = d.get('L_exact')
        else:
            decision = 'FAILURE_ADMISSION_PROCESS'
    if not admission:
        outcome, reason = 'FAILURE', 'test plan without admission (never success)'
    elif not rec['rigid_zero_overlap']:
        outcome, reason = 'FAILURE', 'no rigid zero overlap within caps (' + rec['stop_reason'] + ')'
    elif decision == 'SUCCESS':
        outcome, reason = 'SUCCESS', 'rigid zero overlap and exact admission at side <= V'
    else:
        outcome, reason = 'FAILURE', 'rigid zero overlap but not admitted: ' + str(decision)
    dup = None
    if outcome == 'SUCCESS':
        for oid, op, oL in successes:
            v, sg = C.same_packing(bst, Lc, op, oL)
            if v in ('same', 'ambiguous'):
                dup = {'of': oid, 'verdict': v, 'container_symmetry': sg}
                break
        successes.append((sid, bst, Lc))
    arm = st['arm']
    # best candidate: a success beats every failure; successes by smaller exact side, then smaller tight side;
    # failures by smaller final energy, then smaller container side
    if outcome == 'SUCCESS':
        key = (0, float(Fraction(Lx)), float(rec['best']['tight_side']))
    else:
        key = (1, float(rec['best']['E']), Lc)
    prev = best.get(arm)
    if prev is None or key < tuple(prev['key']):
        ev_b = ctx.log({'event': 'best_update', 'stage': stage, 'arm': arm, 'id': sid, 'key': list(key), 'record': rel(recfile),
                        'record_sha256': sha_bytes(raw), 'outcome': outcome})
        best[arm] = ev_b
    ev = dict({'event': 'start_end', 'outcome': outcome, 'reason': reason, 'record': rel(recfile), 'record_sha256': sha_bytes(raw),
               'E': rec['best']['E'], 'E_hex': rec['best']['E_hex'], 'rigid_zero_overlap': rec['rigid_zero_overlap'],
               'evals': rec['evals'], 'steps': rec['steps'], 'stop_reason': rec['stop_reason'], 'engine_self_cpu_us': rec['cpu_us'],
               'residual_wall': rec['best']['residual_wall'], 'residual_pair': rec['best']['residual_pair'],
               'tight_side': rec['best']['tight_side'], 'decision': decision, 'decision_sha256': dsha, 'L_exact': Lx,
               'classification_float_initial': {k: cls_ini[k] for k in ('k', 'k_decided', 'n_edges', 'components')},
               'classification_float_best': cls_best, 'classification_exact': cls_exact,
               'retention': ret, 'duplicate_of': dup, 'duplicate_start_of': dup_start, 'S3': S3, 'S4': S4, 'S4_reasons': S4r,
               'initial_expanded': rec['initial']['expanded'], 'best_expanded': rec['best']['expanded'], 'cost': cost}, **meta)
    ctx.log(ev)
    return {'outcome': outcome, 'S3': S3, 'S4': S4, 'S4_reasons': S4r}


# ---------------------------------------------------------------- stages ----
def stage_budgets(ctx, stage, cum):
    return [Budget(f'{stage}_cpu', CAPS[stage], cum['stage_cpu'].get(stage, 0.0), ctx.meter.cpu),
            Budget('total_cpu', TOTAL_CPU_CAP, cum['total_cpu'], ctx.meter.cpu),
            Budget('elapsed', ELAPSED_CAP, cum['elapsed'], ctx.meter.elapsed)]


def stage_status(events):
    st = {}
    for ev in events:
        if ev.get('event') == 'stage_end':
            st[ev['stage']] = ev
        if ev.get('event') == 'final_limits_frozen':
            st['freeze'] = ev
    return st


def do_stage0(ctx, pr, cum):
    stage = 'stage0'
    ctx.begin_stage(stage)
    budgets = stage_budgets(ctx, stage, cum)
    ctx.log({'event': 'stage_begin', 'stage': stage, 'budgets': {b.name: [b.used(), b.cap] for b in budgets}})
    job = ctx.meter.new_job(backstop=CAPS[stage] - cum['stage_cpu'].get(stage, 0.0) + 5.0)
    results, ok, stop = [], True, None
    for t in pr['stage0']['tasks']:
        args = [sys.executable if a == '{python}' else (NODE if a == '{node}' else (absp(a) if a.endswith(('.py', '.js')) else a))
                for a in t['args']]
        r = run_task(ctx, job, t['id'], args, budgets, os.path.join(HERE, 'stage0', 'logs'), kill_after=t.get('kill_after_seconds'))
        if r['status'] == 'terminated_cap' or r['status'] == 'not_started_cap':
            ok, stop = False, 'cap'
            results.append({'id': t['id'], 'PASS': False, 'status': r['status']})
            break
        expect_exit = t.get('expect_exit', 0)
        passed = (r['status'] == t.get('expect_status', 'exited')) and (expect_exit is None or r['exit'] == expect_exit)
        if t.get('result') and passed:
            try:
                res = json.load(open(absp(t['result'])))
                passed = res.get('PASS') is True
            except Exception:
                passed = False
        results.append({'id': t['id'], 'PASS': passed, 'status': r['status'], 'exit': r['exit'], 'cpu_s': r['cpu_s']})
        ctx.log({'event': 'control_result', 'stage': stage, 'task': t['id'], 'PASS': passed,
                 'result_file': t.get('result'), 'result_sha256': sha_file(absp(t['result'])) if t.get('result') and os.path.exists(absp(t['result'])) else None})
        if not passed and not t.get('continue_on_fail', False):
            ok, stop = False, 'S1'
            break
    job.close()
    outcome = 'PASS' if ok else 'FAIL'
    ctx.end_stage()
    ctx.log({'event': 'stage_end', 'stage': stage, 'outcome': outcome, 'stop': stop, 'results': results,
             'note': 'S1: any Stage-0 failure stops the pilot; repair only as a versioned file' if not ok else ''})
    return outcome


def plan_starts(pr, section, limits=None):
    s = pr[section]
    out = []
    for st in s['starts']:
        d = dict(st)
        d['pieces'] = pr['pieces']['path']
        d['pieces_sha256'] = pr['pieces']['sha256']
        d['L'] = pr['target']['search_L']
        if limits is not None and st.get('caps') == 'FINAL':
            d['caps'] = {'max_evals': limits['max_evals'], 'max_steps': limits['max_steps'], 'max_local_iter': limits['max_local_iter']}
        out.append(d)
    return out


def do_starts_stage(ctx, pr, cum, stage, starts, admission, pins_meta, extra_after=None):
    ctx.begin_stage(stage)
    budgets = stage_budgets(ctx, stage, cum)
    ctx.log({'event': 'stage_begin', 'stage': stage, 'budgets': {b.name: [b.used(), b.cap] for b in budgets}, 'n_starts': len(starts)})
    sdir = os.path.join(HERE, 'stages', stage)
    r = run_starts(ctx, stage, starts, budgets, sdir, admission, pins_meta)
    if extra_after and r['stop'] is None:
        extra_after(ctx, budgets, sdir, pins_meta)
    ctx.end_stage()
    counts = stratum_counts(ctx.ledger.events, stage, starts, r['unrun'])
    ctx.log({'event': 'stage_end', 'stage': stage, 'outcome': 'COMPLETE' if r['stop'] is None else 'STOPPED', 'stop': r['stop'],
             'unrun': r['unrun'], 'counts': counts, 'budgets': {b.name: [b.used(), b.cap] for b in budgets}})
    return r, counts


def smoke_admission_cost(ctx, budgets, sdir, pins_meta):
    """Fixed, outcome-independent admission-cost measurement: the identity-arm record admitted 3 times."""
    rec = os.path.join(sdir, 'records', 'SMOKE-ID-000.json')
    job = ctx.meter.new_job()
    for k in range(3):
        outd = os.path.join(sdir, 'admission_cost', f'rep{k}')
        t = run_task(ctx, job, f'SMOKE-ADMCOST-{k}', [sys.executable, absp('sn_admit_v1.py'), rec, outd], budgets,
                     os.path.join(sdir, 'logs'))
        ctx.log({'event': 'admission_cost_sample', 'stage': 'smoke', 'rep': k, 'cpu_s': t.get('cpu_s'), 'wall_s': t.get('wall_s'),
                 'status': t['status'], 'exit': t.get('exit')})
    job.close()


def stratum_counts(events, stage, starts, unrun):
    ends = {}
    for ev in events:
        if ev.get('stage') == stage and ev.get('event') == 'start_end':
            ends[ev['id']] = ev
    begun = {ev['id'] for ev in events if ev.get('stage') == stage and ev.get('event') == 'start_begin'}
    out = {}
    for st in starts:
        sid = st['id']
        arm = st.get('stratum', st['arm'])
        c = out.setdefault(arm, {'preregistered': 0, 'success': 0, 'success_packing_duplicate': 0, 'success_distinct': 0,
                                 'duplicate_start': 0, 'failure': 0, 'unrun': 0, 'unrun_terminated': 0, 'interrupted': 0})
        c['preregistered'] += 1
        ev = ends.get(sid)
        if ev is None:
            if sid in begun:
                c['interrupted'] += 1
            c['unrun'] += 1
            continue
        if ev['outcome'] == 'UNRUN_TERMINATED':
            c['unrun'] += 1
            c['unrun_terminated'] += 1
        elif ev['outcome'] == 'SUCCESS':
            if ev.get('duplicate_start_of'):
                c['duplicate_start'] += 1
                continue
            c['success'] += 1
            if ev.get('duplicate_of'):
                c['success_packing_duplicate'] += 1
            else:
                c['success_distinct'] += 1
        else:
            c['failure'] += 1
    return out


def gate(counts, thresholds):
    out = {}
    for arm, thr in thresholds.items():
        c = counts.get(arm)
        if c is None:
            out[arm] = 'NOT_RUN'
            continue
        if c['success'] >= thr:
            out[arm] = 'PASS'
        elif c['success'] + c['unrun'] < thr:
            out[arm] = 'FAIL'
        else:
            out[arm] = 'INCOMPLETE'
    return out


def compute_final_limits(rule, c_eval, c_start, c_adm, cum_total_cpu, cum_elapsed):
    """The preregistered final-limit formula (pure function of COST numbers; see prereg.json final_limits_rule)."""
    n = rule['n_starts']
    B_P = min(CAPS['stageP'], TOTAL_CPU_CAP - cum_total_cpu, rule['elapsed_fraction'] * (ELAPSED_CAP - cum_elapsed))
    b = (rule['use_fraction'] * B_P - n * (c_start + c_adm)) / n
    max_evals = min(rule['max_evals_ceiling'], int(math.floor(b / c_eval))) if b > 0 else 0
    run_P = max_evals >= rule['min_evals_to_run']
    if max_evals == rule['max_evals_ceiling']:
        max_steps = rule['max_steps_ceiling']
    else:
        max_steps = max(1, int(math.floor(rule['max_steps_ceiling'] * max_evals / rule['max_evals_ceiling'])))
    return {'B_P_s': B_P, 'per_start_budget_s': b, 'max_evals': max_evals, 'max_steps': max_steps,
            'max_local_iter': rule['max_local_iter'], 'stageP_run': run_P}


def do_freeze(ctx, pr, cum):
    """Final per-start limits from smoke COST only (formula preregistered in prereg.json['final_limits_rule'])."""
    if os.path.exists(FINAL_LIMITS):
        raise RuntimeError('prereg_final_limits.json exists; it is never rewritten')
    ev = ctx.ledger.events
    eng = [e for e in ev if e.get('stage') == 'smoke' and e.get('event') == 'start_end' and e.get('cost')]
    ceil_ids = set(pr['smoke']['ceiling_ids'])
    min_ids = set(pr['smoke']['minimal_ids'])
    tot_cpu = sum(e['cost']['engine_cpu_s'] for e in eng if e['id'] in ceil_ids and e['cost']['engine_cpu_s'] is not None)
    tot_ev = sum(e['evals'] for e in eng if e['id'] in ceil_ids and e.get('evals'))
    c_start_s = [e['cost']['engine_cpu_s'] for e in eng if e['id'] in min_ids]
    adm = [e['cpu_s'] for e in ev if e.get('event') == 'admission_cost_sample' and e.get('status') == 'exited' and e.get('exit') == 0]
    rule = pr['final_limits_rule']
    if tot_ev <= 0 or len(c_start_s) != len(min_ids) or len(adm) != 3:
        raise RuntimeError('smoke cost measurements incomplete; Stage P is not run')
    c_eval = tot_cpu / tot_ev
    c_start = max(c_start_s)
    c_adm = rule['admission_factor'] * max(adm)
    lim = compute_final_limits(rule, c_eval, c_start, c_adm, cum['total_cpu'], cum['elapsed'])
    max_evals, max_steps, run_P = lim['max_evals'], lim['max_steps'], lim['stageP_run']
    out = dict({'tool': VERSION, 'written_utc': now(), 'prereg_sha256': sha_file(PREREG), 'rule': rule,
                'inputs_cost_only': {'c_eval_s_per_eval': c_eval, 'smoke_ceiling_engine_cpu_s': tot_cpu, 'smoke_ceiling_evals': tot_ev,
                                     'c_start_s': c_start, 'c_start_samples': c_start_s, 'c_adm_s': c_adm, 'admission_samples_s': adm,
                                     'cum_total_cpu_before_s': cum['total_cpu'], 'cum_elapsed_before_s': cum['elapsed']},
                'statement': 'Derived by the preregistered formula from smoke COST measurements only; no smoke outcome enters.'}, **lim)
    h = write_json_new(FINAL_LIMITS, out)
    with open(FINAL_LIMITS + '.sha256', 'x', encoding='utf-8', newline='\n') as f:
        f.write(h + '  prereg_final_limits.json\n')
    ctx.log({'event': 'final_limits_frozen', 'file': rel(FINAL_LIMITS), 'sha256': h, 'max_evals': max_evals, 'max_steps': max_steps,
             'max_local_iter': rule['max_local_iter'], 'stageP_run': run_P})
    return out, h


def load_final_limits(events):
    fz = [e for e in events if e.get('event') == 'final_limits_frozen']
    if not fz:
        raise RuntimeError('final limits not frozen')
    h = sha_file(FINAL_LIMITS)
    if h != fz[-1]['sha256']:
        raise RuntimeError('prereg_final_limits.json changed after freezing')
    return json.load(open(FINAL_LIMITS)), h


# ------------------------------------------------------------------ main ----
def real_run(which):
    pr, prh = load_prereg()
    ledger = Ledger(LEDGER_REAL)
    ctx = Ctx(ledger)
    cum = cumulative(ledger.events)
    pins_meta = {'engine': next(p['sha256'] for p in pr['pins'] if p['path'] == 'sn_redock_v1.js'),
                 'core': next(p['sha256'] for p in pr['pins'] if p['path'] == 'inputs/core_v1.js'), 'git': git_head(ctx.meter)}
    ctx.log({'event': 'invocation_start', 'command': which, 'argv': sys.argv, 'pid': os.getpid(), 'python': sys.version,
             'platform': platform.platform(), 'node': aux_run(ctx.meter, [NODE, '--version']),
             'prereg_sha256': prh, 'pins_verified': len(pr['pins']), 'git': pins_meta['git'], 'cumulative_before': cum,
             'controller_sha256': sha_file(os.path.abspath(__file__))})
    st = stage_status(ledger.events)
    seq = ['stage0', 'smoke', 'freeze', 'stageP'] if which == 'pilot' else [which]
    result = {}
    for s in seq:
        st = stage_status(ledger.events)
        cum = cumulative([e for e in ledger.events if e.get('invocation') != ctx.inv])
        cum_now = {'stage_cpu': dict(cum['stage_cpu']), 'total_cpu': cum['total_cpu'] + ctx.meter.cpu(),
                   'elapsed': cum['elapsed'] + ctx.meter.elapsed()}
        for k2, v2 in ctx.stage_cpu.items():
            cum_now['stage_cpu'][k2] = cum_now['stage_cpu'].get(k2, 0.0) + v2
        if s == 'stage0':
            if 'stage0' in st:
                raise RuntimeError('Stage 0 already ran; controls are not repeated in the same ledger')
            result['stage0'] = do_stage0(ctx, pr, cum_now)
            if result['stage0'] != 'PASS':
                ctx.log({'event': 'STOP_S1', 'note': 'Stage-0 control failed: no smoke, no Stage P'})
                break
        elif s == 'smoke':
            if st.get('stage0', {}).get('outcome') != 'PASS':
                raise RuntimeError('smoke requires a passed Stage 0 in the ledger')
            if 'smoke' in st:
                raise RuntimeError('smoke already ran')
            starts = plan_starts(pr, 'smoke')
            r, counts = do_starts_stage(ctx, pr, cum_now, 'smoke', starts, True, pins_meta, extra_after=smoke_admission_cost)
            result['smoke'] = {'stop': r['stop'], 'counts': counts}
            if r['stop'] is not None:
                break
        elif s == 'freeze':
            if st.get('smoke', {}).get('outcome') != 'COMPLETE':
                raise RuntimeError('freeze requires a complete smoke')
            ctx.begin_stage('freeze')
            out, h = do_freeze(ctx, pr, cum_now)
            ctx.end_stage()
            result['freeze'] = {'sha256': h, 'max_evals': out['max_evals'], 'max_steps': out['max_steps'], 'stageP_run': out['stageP_run']}
            if not out['stageP_run']:
                ctx.log({'event': 'STOP_BUDGET', 'note': 'formula gives too few evaluations; Stage P not run'})
                break
        elif s == 'stageP':
            if 'freeze' not in st:
                raise RuntimeError('Stage P requires frozen final limits')
            limits, lh = load_final_limits(ledger.events)
            if not limits['stageP_run']:
                raise RuntimeError('final limits say Stage P is not run')
            starts = plan_starts(pr, 'stageP', limits)
            r, counts = do_starts_stage(ctx, pr, cum_now, 'stageP', starts, True, pins_meta)
            g = gate(counts, pr['stageP']['thresholds'])
            ctx.log({'event': 'functionality_gate', 'stage': 'stageP', 'counts': counts, 'gate': g, 'thresholds': pr['stageP']['thresholds'],
                     'S2': any(v == 'FAIL' for v in g.values()),
                     'note': 'functionality criteria only (P1, P2 as preregistered); not a power, superiority or packing statement; '
                             'S2: a FAIL means no demonstrated re-docking functionality; Stage W is not authorized in any case'})
            result['stageP'] = {'stop': r['stop'], 'counts': counts, 'gate': g, 'final_limits_sha256': lh}
    ctx.log({'event': 'invocation_end', 'result': result})
    print(json.dumps(result, indent=1))
    return 0


def test_run(plan_path, ledger_path, outdir, inject_cap):
    if os.path.abspath(ledger_path) == os.path.abspath(LEDGER_REAL):
        raise RuntimeError('test runs never use the real pilot ledger')
    plan = json.load(open(plan_path))
    ledger = Ledger(ledger_path)
    ctx = Ctx(ledger, test=True)
    cap = inject_cap if inject_cap is not None else plan['cpu_cap_s']
    stage = plan['stage']
    ctx.begin_stage(stage)
    budgets = [Budget('test_cpu', cap, 0.0, ctx.meter.cpu), Budget('test_elapsed', plan.get('elapsed_cap_s', 120), 0.0, ctx.meter.elapsed)]
    ctx.log({'event': 'invocation_start', 'command': 'run-test', 'plan': rel(plan_path), 'plan_sha256': sha_file(plan_path),
             'injected_cap_s': inject_cap, 'pid': os.getpid(), 'controller_sha256': sha_file(os.path.abspath(__file__))})
    ctx.log({'event': 'stage_begin', 'stage': stage, 'budgets': {b.name: [b.used(), b.cap] for b in budgets}})
    starts = []
    for st in plan['starts']:
        d = dict(st)
        d.setdefault('pieces', plan['pieces'])
        d.setdefault('pieces_sha256', plan['pieces_sha256'])
        d.setdefault('L', plan['L'])
        starts.append(d)
    eng = sha_file(absp('sn_redock_v1.js'))
    core = sha_file(absp('inputs/core_v1.js'))
    r = run_starts(ctx, stage, starts, budgets, os.path.abspath(outdir), plan.get('admission', False),
                   {'engine': eng, 'core': core, 'git': None}, max_starts=plan.get('max_starts'))
    ctx.end_stage()
    counts = stratum_counts(ledger.events, stage, starts, r['unrun'])
    ctx.log({'event': 'stage_end', 'stage': stage, 'outcome': 'COMPLETE' if r['stop'] is None else 'STOPPED', 'stop': r['stop'],
             'unrun': r['unrun'], 'counts': counts, 'budgets': {b.name: [b.used(), b.cap] for b in budgets}})
    ctx.log({'event': 'invocation_end'})
    print(json.dumps({'stop': r['stop'], 'unrun': len(r['unrun']), 'counts': counts}))
    return 0


def status(ledger_path):
    events, problems, _, torn = read_ledger(ledger_path)
    cum = cumulative(events)
    out = {'ledger': rel(ledger_path), 'n_events': len(events), 'integrity_problems': problems, 'torn_tail': bool(torn),
           'cumulative': cum, 'stages': {}}
    for ev in events:
        if ev.get('event') == 'stage_end':
            out['stages'][ev['stage']] = {'outcome': ev['outcome'], 'stop': ev.get('stop'), 'counts': ev.get('counts'), 'n_unrun': len(ev.get('unrun', []))}
        if ev.get('event') == 'functionality_gate':
            out['gate'] = ev['gate']
    # summed per-start wall time, separately from CPU and elapsed
    wall = {}
    for ev in events:
        if ev.get('event') == 'start_end' and ev.get('cost'):
            c = ev['cost']
            wall[ev['stage']] = wall.get(ev['stage'], 0.0) + (c.get('engine_wall_s') or 0.0) + (c.get('admission_wall_s') or 0.0)
    out['summed_per_start_wall_s'] = wall
    begun = {(e['stage'], e['id']) for e in events if e.get('event') == 'start_begin'}
    ended = {(e['stage'], e['id']) for e in events if e.get('event') == 'start_end'}
    out['interrupted_starts'] = sorted([f'{s}:{i}' for s, i in begun - ended])
    print(json.dumps(out, indent=1))
    return 0 if not problems else 1


def main():
    if not __debug__:
        raise SystemExit('never run with -O')
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=['pilot', 'stage0', 'smoke', 'freeze', 'stageP', 'status', 'verify-ledger', 'run-test'])
    ap.add_argument('--ledger', default=LEDGER_REAL)
    ap.add_argument('--plan')
    ap.add_argument('--outdir')
    ap.add_argument('--inject-cap-seconds', type=float, default=None)
    a = ap.parse_args()
    if a.command in ('status', 'verify-ledger'):
        return status(a.ledger)
    if a.command == 'run-test':
        return test_run(a.plan, a.ledger, a.outdir, a.inject_cap_seconds)
    if a.ledger != LEDGER_REAL:
        raise SystemExit('real stages always use ledger/pilot_ledger.jsonl')
    return real_run(a.command)


if __name__ == '__main__':
    sys.exit(main())
