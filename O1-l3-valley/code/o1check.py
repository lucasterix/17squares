#!/usr/bin/env python3
"""O1 L3-valley CHECK: merge -> C++ checkers -> negative controls -> RESULT.json + results/ (called by check.sh).

1. merge   : one far-format certificate line per CLOSED cell (o1lib.compose_cell): results/certs/cells/cell_KK_LL.jsonl.gz
             (their concatenation in (k, l) order = the merged file, SHA-256 in RESULT.json).
2. checkers: (a) build/check_l3_bf_far --partial on every cell line (as g4b's far family: --partial on the hash-pinned
             file; the cell is proved iff its line verifies), in parallel;
             (b) the local checker check_l3_bf (compiled for the bounding box of the level-3 quarter cells) --partial on
             every raw level-3 job file (the same trees on the same boxes, checked in g4b's native local format);
             (c) if every cell is CLOSED: g4b's 4 697 far certificates (data/, SHA-256 pinned) + the 203 cell lines in
             FULL mode (no --partial): 'ALL VERIFIED' = L3 type excluded on all 4 900 cells of [10,80]^2 (window 0.1).
3. NCs     : code/nc_far2.py (g4b, tag l3bf) on a small subset of the cell lines; code/nc_bf.py (g4b) on one level-3
             quarter cell (32 roots) with the local checker compiled for exactly that quarter (full mode), if any.
usage: o1check.py [--work DIR] [--results DIR] [-j N] [--full auto|yes|no] [--nc-lines 4] [--no-local]
"""
import argparse, glob, gzip, hashlib, json, os, platform, re, shutil, socket, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import o1lib as L

G4B_FULL = os.path.join(ROOT, 'data', 'g4b_l3bf_far_family_ok.jsonl.gz')
G4B_FULL_SHA = '8b4d14dd3ec46d138a33588a28ebe3eb98a469de587147e79e8ec692b3b4193a'   # g4b cert/l3bf_far_family_ok.jsonl
NC6_LINE = os.path.join(ROOT, 'data', 'nc6_original_engine_line.jsonl')
LINE_RE = re.compile(r'nodes (\d+) leaves (\d+) node-certificates (\d+) failed (\d+) min margin over target (\S+);.*-> (.*)$')


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%S')


def sha(fn):
    return L.sha256_file(fn)


def run_pool(tasks, P, log):
    """tasks: list of (name, cmd, outfile). At most P processes; CPU of each via wait4. -> {name: dict(rc, cpu, wall, last)}"""
    res, queue, running = {}, list(tasks), {}
    while queue or running:
        while queue and len(running) < P:
            name, cmd, outf = queue.pop(0)
            fo = open(outf, 'w')
            p = subprocess.Popen(cmd, stdout=fo, stderr=subprocess.STDOUT)
            running[p.pid] = (name, p, fo, time.time(), outf)
        for pid in list(running):
            r, status, ru = os.wait4(pid, os.WNOHANG)
            if r:
                name, p, fo, t0, outf = running.pop(pid)
                p.returncode = os.waitstatus_to_exitcode(status)
                fo.close()
                txt = open(outf, errors='replace').read().strip().splitlines()
                res[name] = dict(rc=p.returncode, cpu=round(ru.ru_utime + ru.ru_stime, 3), wall=round(time.time() - t0, 3),
                                 last=txt[-1][:400] if txt else '', out=outf)
                if p.returncode != 0:
                    log('  %s: rc %d: %s' % (name, p.returncode, res[name]['last'][:200]))
        time.sleep(0.05)
    return res


def parse_line(text):
    m = LINE_RE.search(text or '')
    if not m:
        return None
    return dict(nodes=int(m.group(1)), leaves=int(m.group(2)), certs=int(m.group(3)), failed=int(m.group(4)),
                min_margin=float(m.group(5)), verdict=m.group(6).strip())


def versions(py):
    code = ('import json,sys,platform\nout={"python":sys.version.split()[0]}\n'
            'for m in ("numpy","highspy","flint","mpmath"):\n'
            '    try:\n        mod=__import__(m); out[m]=getattr(mod,"__version__",None)\n'
            '    except Exception as e: out[m]="MISSING: %s"%e\n'
            'try:\n    import importlib.metadata as md; out["python-flint"]=md.version("python-flint"); out["highspy"]=md.version("highspy")\n'
            'except Exception: pass\nprint(json.dumps(out))')
    try:
        return json.loads(subprocess.run([py, '-c', code], capture_output=True, text=True).stdout)
    except Exception as e:
        return {'error': str(e)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', default=os.path.join(ROOT, 'work'))
    ap.add_argument('--results', default=None, help='default: <work>/results')
    ap.add_argument('-j', '--jobs', type=int, default=None)
    ap.add_argument('--full', choices=('auto', 'yes', 'no'), default='auto')
    ap.add_argument('--nc-lines', type=int, default=4)
    ap.add_argument('--no-local', action='store_true')
    a = ap.parse_args()
    work = os.path.abspath(a.work)
    res_dir = os.path.abspath(a.results or os.path.join(work, 'results'))
    P = a.jobs or max(1, (os.cpu_count() or 2) - 1)
    t_start = time.time()
    chk = os.path.join(work, 'check')
    if os.path.isdir(chk):
        shutil.rmtree(chk)
    for d in (chk, res_dir):
        os.makedirs(d, exist_ok=True)
    for sub in ('certs', 'logs'):
        if os.path.isdir(os.path.join(res_dir, sub)):
            shutil.rmtree(os.path.join(res_dir, sub))
    logf = open(os.path.join(chk, 'check.log'), 'w')

    def log(msg):
        s = '%s %s' % (now(), msg)
        print(s, flush=True); logf.write(s + '\n'); logf.flush()

    cfg = json.load(open(os.path.join(work, 'config.json')))
    cells = L.read_cells(os.path.join(work, 'cells.txt'))
    done = L.load_done(work)
    info, need = L.plan(cells, done, cfg['max_level'], cfg['start_level'])
    closed = sorted(c for c in cells if info[c]['state'] == 'CLOSED')
    opened = sorted(c for c in cells if info[c]['state'] == 'OPEN')
    pending = sorted(c for c in cells if info[c]['state'] == 'PENDING')
    log('cells %d: CLOSED %d, OPEN %d, PENDING %d (work %s)' % (len(cells), len(closed), len(opened), len(pending), work))
    if pending:
        log('WARNING: %d cells are still PENDING (run not finished?) -- they are reported as pending, not checked' % len(pending))

    # ---------------------------------------------------------------- 1. merge
    cdir = os.path.join(chk, 'cells')
    os.makedirs(cdir, exist_ok=True)
    cell_files, cell_meta = {}, {}
    merged = os.path.join(chk, 'valley_merged.jsonl')
    with open(merged, 'w') as fm:
        for (k, l) in closed:
            d = L.compose_cell(work, k, l, info[(k, l)])
            s = json.dumps(d) + '\n'
            fn = os.path.join(cdir, 'cell_%02d_%02d.jsonl' % (k, l))
            open(fn, 'w').write(s)
            fm.write(s)
            cell_files[(k, l)] = fn
            cell_meta[(k, l)] = dict(level=d['level'], nodes=d['stats']['nodes'], leaves=d['stats']['leaves'],
                                     parts=[c['job'] for c in d['composed_from']], sha256=sha(fn))
    log('merged %d cell certificates -> %s (sha256 %s)' % (len(closed), merged, sha(merged)))

    # ---------------------------------------------------------------- 2. build + checkers
    build = os.path.join(ROOT, 'build')
    far = os.path.join(build, 'check_l3_bf_far')
    if os.path.exists(os.path.join(build, 'BUILD_INFO.txt')):
        os.remove(os.path.join(build, 'BUILD_INFO.txt'))      # fresh record of the binaries built for this check
    subprocess.run(['bash', os.path.join(ROOT, 'build.sh'), 'far'], check=True, stdout=logf, stderr=subprocess.STDOUT)
    l3jobs = sorted(j for j, r in done.items() if r['level'] == 3 and r['status'] == 'ok')
    local_bin = None
    if l3jobs and not a.no_local:
        kq = [L.parse_job_id(j)[1] for j in l3jobs]; lq = [L.parse_job_id(j)[2] for j in l3jobs]
        T, G = 4 * L.T_LO + min(kq), 4 * L.G_LO + min(lq)
        NT, NG = max(kq) - min(kq) + 1, max(lq) - min(lq) + 1
        subprocess.run(['bash', os.path.join(ROOT, 'build.sh'), 'local', 'l3box', str(T), str(G), str(NT), str(NG)],
                       check=True, stdout=logf, stderr=subprocess.STDOUT)
        local_bin = os.path.join(build, 'check_l3_bf_l3box')
    odir = os.path.join(chk, 'out')
    os.makedirs(odir, exist_ok=True)
    tasks = [('far:%d:%d' % c, [far, '--partial', cell_files[c]], os.path.join(odir, 'far_cell_%02d_%02d.out' % c)) for c in closed]
    if local_bin:
        tasks += [('local:%s' % j, [local_bin, '--partial', L.job_paths(work, j)['cert']], os.path.join(odir, 'local_%s.out' % j))
                  for j in l3jobs]
    full_info = dict(ran=False)
    want_full = a.full == 'yes' or (a.full == 'auto' and not opened and not pending and len(cells) > 0)
    if want_full:
        if not os.path.exists(G4B_FULL):
            full_info['why_not'] = 'data file missing'
        else:
            raw = gzip.decompress(open(G4B_FULL, 'rb').read())
            if hashlib.sha256(raw).hexdigest() != G4B_FULL_SHA:
                full_info['why_not'] = 'g4b data file SHA-256 mismatch'
            else:
                g4b_cells = set()
                for ln in raw.decode().splitlines():
                    if ln.strip():
                        d = json.loads(ln); g4b_cells.add((d['k'], d['l']))
                ours = set(closed)
                if g4b_cells & ours or len(g4b_cells | ours) != L.NCELL * L.NCELL:
                    full_info['why_not'] = 'union is not the 70x70 grid (g4b %d, ours %d, overlap %d)' % (
                        len(g4b_cells), len(ours), len(g4b_cells & ours))
                else:
                    ufn = os.path.join(chk, 'l3bf_far_4900.jsonl')
                    with open(ufn, 'wb') as fu:
                        fu.write(raw if raw.endswith(b'\n') else raw + b'\n')
                        fu.write(open(merged, 'rb').read())
                    full_info.update(ran=True, file=ufn, sha256=sha(ufn), g4b_sha256=G4B_FULL_SHA, merged_sha256=sha(merged))
                    tasks.insert(0, ('full4900', [far, ufn], os.path.join(odir, 'full_4900.out')))
    log('checker tasks: %d far-partial, %d local-partial, full-mode %s; %d parallel' % (
        len(closed), len(l3jobs) if local_bin else 0, full_info['ran'], P))
    cres = run_pool(tasks, P, log)
    far_rc = {('%d:%d' % c): cres['far:%d:%d' % c]['rc'] for c in closed}
    far_stats = [parse_line(cres['far:%d:%d' % c]['last']) for c in closed]
    agg = dict(nodes=0, leaves=0, certs=0, failed=0, min_margin=None)
    for c, s in zip(closed, far_stats):
        if s:
            for f in ('nodes', 'leaves', 'certs', 'failed'):
                agg[f] += s[f]
            agg['min_margin'] = s['min_margin'] if agg['min_margin'] is None else min(agg['min_margin'], s['min_margin'])
            cell_meta[c]['checker'] = s
        cell_meta[c]['checker_rc'] = cres['far:%d:%d' % c]['rc']
    far_ok = sorted(c for c in closed if cres['far:%d:%d' % c]['rc'] == 0 and far_stats[closed.index(c)] and
                    far_stats[closed.index(c)]['failed'] == 0)
    local_rc = {j: cres['local:%s' % j]['rc'] for j in l3jobs} if local_bin else {}
    local_agg = dict(nodes=0, certs=0, failed=0)
    for j in (l3jobs if local_bin else []):
        s = parse_line(cres['local:%s' % j]['last'])
        if s:
            for f in ('nodes', 'certs', 'failed'):
                local_agg[f] += s[f]
    if full_info['ran']:
        full_info.update(rc=cres['full4900']['rc'], line=cres['full4900']['last'], stats=parse_line(cres['full4900']['last']),
                         cpu_s=cres['full4900']['cpu'])
        log('FULL MODE (g4b 4697 + %d): rc %d: %s' % (len(closed), full_info['rc'], full_info['line'][-160:]))
    check_cpu = sum(v['cpu'] for v in cres.values())
    log('far --partial: %d/%d cells verified (rc 0, failed 0); nodes %d, node certificates %d, min margin %s; checker CPU %.0f s'
        % (len(far_ok), len(closed), agg['nodes'], agg['certs'], agg['min_margin'], check_cpu))
    if local_bin:
        log('local --partial on %d level-3 job files: rc max %d; certs %d failed %d' % (
            len(l3jobs), max(local_rc.values()) if local_rc else 0, local_agg['certs'], local_agg['failed']))

    # ---------------------------------------------------------------- 3. negative controls
    ncroot = os.path.join(chk, 'ncroot')
    os.makedirs(os.path.join(ncroot, 'runs'), exist_ok=True)
    os.symlink(HERE, os.path.join(ncroot, 'code'))
    env = dict(os.environ, G4B_DIR=ncroot, PYTHONDONTWRITEBYTECODE='1')
    ncres = {}
    if far_ok:
        # small subset: smallest line of every level present, then the smallest remaining lines
        # (a composite of up to 150k tree entries costs <= ~150 CPU-s per control; nc_bf covers level 3 in native format)
        by_size = sorted(far_ok, key=lambda c: (cell_meta[c]['nodes'], c))
        pick = []
        for lev in (3, 2, 1):
            cand = [c for c in by_size if cell_meta[c]['level'] == lev and cell_meta[c]['nodes'] <= 150000]
            if cand:
                pick.append(cand[0])
        for c in by_size:
            if len(pick) >= a.nc_lines:
                break
            if c not in pick:
                pick.append(c)
        pick = sorted(pick)
        sub = os.path.join(chk, 'nc_far2_input.jsonl')
        with open(sub, 'w') as f:
            for c in pick:
                f.write(open(cell_files[c]).read())
        # NC3m target cell ('hard pair', g4b: an uncertified valley cell): an OPEN cell if any, else the valley cell of
        # smallest FLOAT margin that is not in the NC input (a foreign tree must fail there)
        opens = sorted((c for c in opened if c not in pick), key=lambda c: L.cell_margin(*c))
        valley = L.read_cells(os.path.join(ROOT, 'cells', 'valley_203.txt'))
        hi, hj = opens[0] if opens else min((c for c in valley if c not in pick), key=lambda c: L.cell_margin(*c))
        cmd = [sys.executable, os.path.join(HERE, 'nc_far2.py'), far, sub, 'l3bf', str(hi), str(hj)]
        p = subprocess.run(cmd, capture_output=True, text=True, env=env)
        open(os.path.join(chk, 'nc_far2.log'), 'w').write(p.stdout + p.stderr)
        j = os.path.join(ncroot, 'runs', 'nc_far2_l3bf.json')
        ncres['nc_far2'] = dict(rc=p.returncode, input_cells=['%d:%d' % c for c in pick], input_sha256=sha(sub),
                                hard_pair='%d:%d' % (hi, hj), result=json.load(open(j)) if os.path.exists(j) else None)
        log('nc_far2.py (input %s, hard pair %d:%d): exit %d' % (ncres['nc_far2']['input_cells'], hi, hj, p.returncode))
    else:
        ncres['nc_far2'] = dict(skipped='no verified cell line')
    okq = [j for j in l3jobs if str(L.box(3, *L.parse_job_id(j)[1:])[0]) != '51']   # nc_bf's NC8 moves a root to t0 = 51
    if okq:
        # nc_bf's NC1 uses the fixed target 4.6790 (g4b: false near the L3 basin). It is a valid control only on a quarter
        # whose FLOAT min of H_L3 is below 4.6790 (the LP bound is <= H_L3 at zero deviations): prefer such a quarter.
        def qmin(j):
            from closed import H_L3
            t0, g0, _ = L.box(3, *L.parse_job_id(j)[1:])
            return min(H_L3(float(t0) + x / 32, float(g0) + y / 32) for x in range(9) for y in range(9))
        qm = {j: qmin(j) for j in okq}
        valid = [j for j in okq if qm[j] < 4.6789]
        qj = min(valid or okq, key=lambda j: (done[j]['nodes'], j))
        _, kq, lq = L.parse_job_id(qj)
        subprocess.run(['bash', os.path.join(ROOT, 'build.sh'), 'local', 'ncq', str(4 * L.T_LO + kq), str(4 * L.G_LO + lq), '1', '1'],
                       check=True, stdout=logf, stderr=subprocess.STDOUT)
        qbin = os.path.join(build, 'check_l3_bf_ncq')
        qfile = os.path.join(chk, 'nc_bf_input_%s.jsonl' % qj)
        lines = L.read_job_lines(qj, L.job_paths(work, qj)['cert'])
        t0, g0, _ = L.box(3, kq, lq)
        with open(qfile, 'w') as f:
            f.write(''.join(lines[('loc', str(t0), str(g0), o)][0] for o in range(32)))
        cmd = [sys.executable, os.path.join(HERE, 'nc_bf.py'), qbin, qfile, NC6_LINE]
        p = subprocess.run(cmd, capture_output=True, text=True, env=env)
        open(os.path.join(chk, 'nc_bf.log'), 'w').write(p.stdout + p.stderr)
        j = os.path.join(ncroot, 'runs', 'nc_bf.json')
        r = json.load(open(j)) if os.path.exists(j) else None
        nc1_valid = qm[qj] < 4.6789
        judged = None
        if r is not None:
            judged = all(v.get('ok') for k_, v in r.items() if nc1_valid or not k_.startswith('NC1'))
        # NC1q (domain-adapted NC1, same rule as nc_far2's NC1): target = FLOAT min of H_L3 on the quarter + 5e-4
        tq = qm[qj] + 5e-4
        pq = subprocess.run([qbin, '--fail-fast', '--target', '%.9f' % tq, qfile], capture_output=True, text=True)
        outq = (pq.stdout + pq.stderr).strip().splitlines()
        ncres['nc_bf'] = dict(rc=p.returncode, quarter_job=qj, input_sha256=sha(qfile), checker_domain='quarter %s' % qj,
                              float_min_H_on_quarter=qm[qj], nc1_fixed_target_valid=nc1_valid,
                              ok=bool(judged) and pq.returncode != 0, result=r,
                              NC1q=dict(target=round(tq, 9), rc=pq.returncode, ok=pq.returncode != 0, msg=outq[-1][:200] if outq else ''))
        if not nc1_valid:
            ncres['nc_bf']['note'] = ('NC1 (fixed target 4.6790) is not a false statement on this quarter (FLOAT min H_L3 = %.6f '
                                      '>= 4.6789): its outcome is informational; NC1q replaces it' % qm[qj])
        log('nc_bf.py (quarter %s, 32 roots, full mode): exit %d; NC1 valid here: %s; NC1q target %.6f rc %d -> %s' % (
            qj, p.returncode, nc1_valid, tq, pq.returncode, 'all behave' if ncres['nc_bf']['ok'] else 'MISBEHAVES'))
    else:
        ncres['nc_bf'] = dict(skipped='no level-3 quarter cell certified (nothing in the local format to control)')

    # ---------------------------------------------------------------- 4. results folder + RESULT.json
    rc_dir = os.path.join(res_dir, 'certs')
    for sub_ in ('cells', 'raw/L1', 'raw/L2', 'raw/L3'):
        os.makedirs(os.path.join(rc_dir, sub_), exist_ok=True)

    def gz(src, dst):
        with open(src, 'rb') as fi:
            data = fi.read()
        with open(dst, 'wb') as fo:
            fo.write(gzip.compress(data, compresslevel=9, mtime=0))

    cert_list = []
    for c in closed:
        dst = os.path.join(rc_dir, 'cells', os.path.basename(cell_files[c]) + '.gz')
        gz(cell_files[c], dst)
        cert_list.append(dict(kind='cell', cell='%d:%d' % c, file=os.path.relpath(dst, res_dir), sha256=cell_meta[c]['sha256'],
                              bytes=os.path.getsize(cell_files[c])))
    for jid, r in sorted(done.items()):
        src = L.job_paths(work, jid)['cert']
        if os.path.exists(src):
            dst = os.path.join(rc_dir, 'raw', 'L%d' % r['level'], jid + '.jsonl.gz')
            gz(src, dst)
            cert_list.append(dict(kind='raw', job=jid, status=r['status'], file=os.path.relpath(dst, res_dir), sha256=sha(src),
                                  bytes=os.path.getsize(src)))
    ldir = os.path.join(res_dir, 'logs')
    os.makedirs(os.path.join(ldir, 'check'), exist_ok=True)
    for fn in ('runner.log', 'runner.json', 'config.json', 'cells.txt'):
        if os.path.exists(os.path.join(work, fn)):
            shutil.copy2(os.path.join(work, fn), os.path.join(ldir, fn))
    for lev in ('L1', 'L2', 'L3'):
        src = os.path.join(work, 'jobs', lev)
        if os.path.isdir(src):
            dst = os.path.join(ldir, 'jobs', lev)
            os.makedirs(dst, exist_ok=True)
            for fn in os.listdir(src):
                if fn.endswith(('.log', '.done.json', '.runs')):
                    shutil.copy2(os.path.join(src, fn), os.path.join(dst, fn))
    for fn in glob.glob(os.path.join(odir, '*.out')) + [os.path.join(chk, x) for x in ('nc_far2.log', 'nc_bf.log')]:
        if os.path.exists(fn):
            shutil.copy2(fn, os.path.join(ldir, 'check', os.path.basename(fn)))
    for fn in glob.glob(os.path.join(ncroot, 'runs', '*.json')):
        shutil.copy2(fn, os.path.join(ldir, 'check', os.path.basename(fn)))
    if os.path.exists(os.path.join(build, 'BUILD_INFO.txt')):
        shutil.copy2(os.path.join(build, 'BUILD_INFO.txt'), os.path.join(ldir, 'check', 'BUILD_INFO.txt'))

    lev_stats = {}
    for lev in (1, 2, 3):
        rs = [r for r in done.values() if r['level'] == lev]
        cnt = {}
        for r in rs:
            cnt[r['status']] = cnt.get(r['status'], 0) + 1
        lev_stats['L%d' % lev] = dict(jobs=len(rs), status_counts=cnt, nodes=sum(r['nodes'] for r in rs),
                                      max_root_nodes=max([r['max_root_nodes'] for r in rs] or [0]),
                                      cpu_s=round(sum(r['cpu_s'] for r in rs), 1), cap_per_root=cfg['l%d_cap' % lev])
    run_json = json.load(open(os.path.join(work, 'runner.json'))) if os.path.exists(os.path.join(work, 'runner.json')) else {}
    try:
        cxx = open(os.path.join(build, 'BUILD_INFO.txt')).read().strip().splitlines()
    except Exception:
        cxx = []
    nc_ok = all((v.get('ok') if 'ok' in v else v.get('rc') == 0) for v in ncres.values() if 'skipped' not in v)
    local_ok = (not local_rc) or max(local_rc.values()) == 0
    all_far = len(far_ok) == len(closed)
    full_bad = full_info['ran'] and full_info.get('rc') != 0
    verdict = ('ALL %d CELLS CLOSED AND VERIFIED' % len(cells)) + (
        ' (FULL MODE over 4900 cells: exit 0)' if full_info['ran'] and not full_bad else '') if (
        len(far_ok) == len(cells) and local_ok and nc_ok and not full_bad) else (
        '%d of %d cells verified; OPEN %d; PENDING %d; checker failures %d; NC ok %s%s' % (
            len(far_ok), len(cells), len(opened), len(pending), len(closed) - len(far_ok), nc_ok,
            '; FULL MODE REJECTED (rc %s)' % full_info.get('rc') if full_bad else ''))
    out = dict(
        task='O1-l3-valley', verdict=verdict, created=now(),
        package=dict(manifest_sha256=sha(os.path.join(ROOT, 'MANIFEST.sha256')) if os.path.exists(os.path.join(ROOT, 'MANIFEST.sha256')) else None,
                     cells_file_sha256=cfg['cells_sha256']),
        host=dict(hostname=socket.gethostname(), platform=platform.platform(), machine=platform.machine(),
                  cpu_count=os.cpu_count(), versions=versions(sys.executable), compiler=cxx),
        config={k: cfg[k] for k in ('l1_cap', 'l2_cap', 'l3_cap', 'max_level', 'start_level', 'n_cells', 'window', 'target')},
        cells=dict(total=len(cells), closed=len(closed), closed_per_level={str(v): sum(1 for c in closed if info[c]['level'] == v) for v in (1, 2, 3)},
                   verified_by_checker=len(far_ok),
                   open=[dict(cell='%d:%d' % c, reasons=info[c]['reasons'], margin=round(L.cell_margin(*c), 7)) for c in opened],
                   pending=['%d:%d' % c for c in pending],
                   per_cell={'%d:%d' % c: dict(level=cell_meta[c]['level'], nodes=cell_meta[c]['nodes'], parts=cell_meta[c]['parts'],
                                               checker_rc=cell_meta[c].get('checker_rc'),
                                               min_margin=(cell_meta[c].get('checker') or {}).get('min_margin'),
                                               float_margin=round(L.cell_margin(*c), 7)) for c in closed}),
        jobs=lev_stats,
        nodes=dict(total_primary=sum(r['nodes'] for r in done.values()), merged_tree_entries=agg['nodes'],
                   per_level={k: v['nodes'] for k, v in lev_stats.items()}),
        cpu=dict(primary_cpu_h=round(sum(r['cpu_s'] for r in done.values()) / 3600, 3),
                 per_level_cpu_h={k: round(v['cpu_s'] / 3600, 3) for k, v in lev_stats.items()},
                 runner=dict(started=run_json.get('started'), updated=run_json.get('updated'), workers=run_json.get('workers'),
                             state=run_json.get('state')),
                 check_cpu_s=round(check_cpu, 1), check_wall_s=round(time.time() - t_start, 1)),
        checker=dict(flags='-std=c++17 -O2 -ffp-contract=off', far_binary_sha256=sha(far),
                     far_partial=dict(exit_codes=far_rc, all_zero=all(v == 0 for v in far_rc.values()), **agg),
                     local_partial=dict(binary_sha256=sha(local_bin) if local_bin else None, exit_codes=local_rc,
                                        all_zero=local_ok, **local_agg),
                     full_4900=full_info),
        negative_controls=ncres,
        certificates=dict(merged=dict(sha256=sha(merged), lines=len(closed), bytes=os.path.getsize(merged),
                                      note='concatenation of the cell lines in (k,l) order = zcat certs/cells/*.gz'),
                          files=cert_list))
    json.dump(out, open(os.path.join(res_dir, 'RESULT.json'), 'w'), indent=1)
    sums = []
    for dp, dn, fns in os.walk(res_dir):
        for fn in sorted(fns):
            p = os.path.join(dp, fn)
            if os.path.relpath(p, res_dir) != 'SHA256SUMS':
                sums.append('%s  %s\n' % (sha(p), os.path.relpath(p, res_dir)))
    open(os.path.join(res_dir, 'SHA256SUMS'), 'w').write(''.join(sorted(sums, key=lambda s: s[66:])))
    log('VERDICT: %s' % verdict)
    log('RESULT.json + SHA256SUMS in %s' % res_dir)
    # exit 0: every CLOSED cell verified, local checks and negative controls behave (OPEN/PENDING cells are reported,
    # not an error of the check); exit 1: a checker rejection or a misbehaving negative control
    ok = len(far_ok) == len(closed) and local_ok and nc_ok and (not full_info['ran'] or full_info.get('rc') == 0)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
