"""q4repair run_extension_v1: ONE capped call of the admitted Q4 v2 solver.

Parent mode (default):
  * pins origin/main (full hash) and reads solver.py, rational_poly.py,
    README.md, MANIFEST.json, PROVENANCE.json with `git show` (read-only);
    solver.py / rational_poly.py must equal the MANIFEST sha256 values;
  * writes byte-identical copies to q4v2_pinned/ (import location only);
  * refuses to run if extension_call.json already exists (one call only);
  * launches ONE child `python -B run_extension_v1.py --child` with an
    external 60 s timeout (single-threaded CPU-bound child => CPU <= elapsed);
  * on timeout: kills the child, records INCOMPLETE and the frontier log.
Child mode: imports the pinned solver unchanged and wraps solver.make_rows
  only to append the sector (lo, hi) being entered to frontier.log (flush),
  then calls solver.solve(q4_input) and writes the result JSON.  The
  instrumentation returns make_rows' result unchanged; no solver logic is
  altered.  A sector entered and left without return has been exhausted by
  the solver's own loop; the solver's completeness claim is global and only
  holds on normal completion.
Never run with python -O.
"""
import hashlib, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
Q4DIR = 'research/master/free-square-q4-v2-20260924'
PIN = os.path.join(HERE, 'q4v2_pinned')
CAP_SECONDS = 60


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(*args):
    p = subprocess.run(['git', '-C', REPO] + list(args), capture_output=True)
    if p.returncode != 0:
        raise RuntimeError('git %r failed' % (args,))
    return p.stdout


def child():
    sys.path.insert(0, PIN)
    import solver  # the pinned, byte-identical admitted file
    log = open(os.path.join(HERE, 'frontier.log'), 'w', encoding='utf-8', newline='\n')
    orig = solver.make_rows
    state = {'n': 0}

    def logged_make_rows(obstacles, L, a, mid, centre_box):
        rows = orig(obstacles, L, a, mid, centre_box)
        state['n'] += 1
        log.write(json.dumps({'sector_entered': state['n'], 'mid': str(mid), 'rows': len(rows),
                              'cpu_s': round(time.process_time(), 3)}) + '\n')
        log.flush()
        return rows
    solver.make_rows = logged_make_rows
    data = json.load(open(os.path.join(HERE, 'q4_input.json'), encoding='utf-8'))
    t0 = time.process_time()
    result = solver.solve(data)
    cpu = time.process_time() - t0
    log.write(json.dumps({'finished': True, 'cpu_s_solve': round(cpu, 3)}) + '\n')
    log.close()
    with open(os.path.join(HERE, 'solver_output.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(result, indent=2) + '\n')
    with open(os.path.join(HERE, 'child_cpu.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps({'cpu_s_solve': cpu, 'cpu_s_process': time.process_time()}) + '\n')


def win_cpu(proc):
    try:
        import ctypes
        from ctypes import wintypes
        c, e, k, u = (wintypes.FILETIME() for _ in range(4))
        ok = ctypes.windll.kernel32.GetProcessTimes(int(proc._handle), ctypes.byref(c), ctypes.byref(e), ctypes.byref(k), ctypes.byref(u))
        if not ok:
            return None
        f = lambda t: ((t.dwHighDateTime << 32) + t.dwLowDateTime) / 1e7
        return f(k) + f(u)
    except Exception:
        return None


def parent():
    rec_path = os.path.join(HERE, 'extension_call.json')
    if os.path.exists(rec_path):
        raise RuntimeError('extension call already ran; never repeat it')
    main_hash = git('rev-parse', 'origin/main').decode().strip()
    manifest = json.loads(git('show', main_hash + ':' + Q4DIR + '/MANIFEST.json'))
    want = {os.path.basename(e['path']): e['sha256'] for e in manifest['files']}
    pins = {}
    os.makedirs(PIN, exist_ok=True)
    for name in ('solver.py', 'rational_poly.py', 'README.md', 'MANIFEST.json', 'PROVENANCE.json'):
        b = git('show', main_hash + ':' + Q4DIR + '/' + name)
        pins[name] = {'path': Q4DIR + '/' + name, 'sha256': sha(b)}
        if name in want and want[name] != sha(b):
            raise RuntimeError('MANIFEST mismatch for ' + name)
        if name in ('solver.py', 'rational_poly.py'):
            with open(os.path.join(PIN, name), 'wb') as f:
                f.write(b)
    for name in ('solver.py', 'rational_poly.py'):
        with open(os.path.join(PIN, name), 'rb') as f:
            if sha(f.read()) != want[name]:
                raise RuntimeError('pinned copy differs')
    with open(os.path.join(HERE, 'q4_input.json'), 'rb') as f:
        qin = f.read()
    inst = json.load(open(os.path.join(HERE, 'INSTANCE.json'), encoding='utf-8'))
    if json.loads(qin) != inst['q4_input']:
        raise RuntimeError('q4_input.json differs from INSTANCE.json')
    record = {'schema': 'q4repair_extension_call_v1', 'origin_main': main_hash, 'q4v2_files': pins,
              'q4_input_sha256': sha(qin), 'cap_elapsed_s': CAP_SECONDS,
              'started_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    # write the record first so that a crash can never lead to a second call
    with open(rec_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(record, indent=1) + '\n')
    w0 = time.monotonic()
    proc = subprocess.Popen([sys.executable, '-B', os.path.abspath(__file__), '--child'], cwd=HERE)
    try:
        rc = proc.wait(timeout=CAP_SECONDS)
        capped = False
    except subprocess.TimeoutExpired:
        capped = True
        rc = None
    cpu = win_cpu(proc)
    if capped:
        proc.kill()
        proc.wait()
    elapsed = time.monotonic() - w0
    frontier = []
    fl = os.path.join(HERE, 'frontier.log')
    if os.path.exists(fl):
        with open(fl, encoding='utf-8') as f:
            frontier = [json.loads(x) for x in f if x.strip()]
    record.update({'capped': capped, 'returncode': rc, 'elapsed_s': round(elapsed, 3),
                   'child_cpu_s_os': None if cpu is None else round(cpu, 3), 'frontier': frontier})
    out = os.path.join(HERE, 'solver_output.json')
    if not capped and rc == 0 and os.path.exists(out):
        with open(out, 'rb') as f:
            ob = f.read()
        res = json.loads(ob)
        record.update({'solver_output_sha256': sha(ob), 'solver_status': res['status'], 'solver_complete': res['complete'],
                       'witness': res['witness'], 'stats': res['stats']})
    else:
        record.update({'solver_status': 'INCOMPLETE', 'solver_complete': False})
    with open(rec_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(record, indent=1) + '\n')
    print(json.dumps({k: record[k] for k in ('capped', 'returncode', 'elapsed_s', 'child_cpu_s_os', 'solver_status', 'solver_complete')}))
    if 'witness' in record:
        print(json.dumps(record['witness']))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--child':
        child()
    else:
        parent()
