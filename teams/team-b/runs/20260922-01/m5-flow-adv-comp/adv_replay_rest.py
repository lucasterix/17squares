"""Task 3 (completion): replay the producer's scripts for EVERY certificate JSON not covered by
replay_small.json / replay_dense2m12.json (92 files), in a FRESH temporary directory that holds
only the producer's .py files taken from the audited commit (git show COMMIT:path), so a script
that fails to write cannot leave a stale committed JSON behind.  Each written JSON is compared
with the committed bytes at COMMIT (raw, and after CRLF->LF normalisation).
Usage: python adv_replay_rest.py WORK_DIR NPROC DEADLINE_MIN
  (a job is only STARTED while elapsed < DEADLINE_MIN; skipped jobs are recorded as such)
Writes replay_rest.json (LF).
"""
import sys, json, time, shutil, subprocess
from pathlib import Path
from multiprocessing import Pool

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
PROD_REL = 'teams/team-b/runs/20260922-01/m5-flow/'
COMMIT = 'cca7218'
PYFILES = ['certify_m5.py', 'certify_m6.py', 'certify_refined.py', 'certify_shave.py', 'certify_dense.py',
           'certify_dense2.py', 'check_obstruction_m10.py', 'test_lb_soundness.py', 'test_dense_soundness.py']
ROWS = ['F%d' % i for i in range(1, 14)]


def git_bytes(name):
    r = subprocess.run(['git', 'show', COMMIT + ':' + PROD_REL + name], cwd=REPO, capture_output=True)
    return r.stdout if r.returncode == 0 else None


def jobs_rest():
    J = []   # (est_secs, args, out_json)
    est6 = {'F2': 930, 'F3': 530, 'F4': 415, 'F5': 120, 'F6': 300, 'F7': 300, 'F8': 260, 'F9': 235,
            'F10': 190, 'F11': 190, 'F12': 190}
    for r, e in est6.items():
        J.append((e, ['certify_m6.py', r], 'certificate_m6_%s.json' % r))
    for k in range(12):
        if k != 8:
            J.append((25, ['certify_refined.py', 'F1', '7', str(k), '12'], 'refined_F1_m7_c%dof12.json' % k))
    for r in ROWS[1:]:
        J.append((10, ['certify_shave.py', r, '7'], 'shave_%s_m7.json' % r))
    for r in ROWS[1:12]:
        J.append((30, ['certify_shave.py', r, '8'], 'shave_%s_m8.json' % r))
    for k in (0, 2):
        J.append((15, ['certify_shave.py', 'F1', '8', str(k), '3'], 'shave_F1_m8_c%dof3.json' % k))
    for r in ROWS[1:]:
        for k in (0, 1):
            if not (r == 'F7' and k == 0):
                J.append((260 if r != 'F13' else 150, ['certify_shave.py', r, '9', str(k), '2'], 'shave_%s_m9_c%dof2.json' % (r, k)))
    for k in range(6):
        J.append((120, ['certify_shave.py', 'F1', '9', str(k), '6'], 'shave_F1_m9_c%dof6.json' % k))
    for k in range(6):
        if k != 3:
            J.append((435, ['certify_dense.py', 'F1', '10', str(k), '6'], 'dense_F1_m10_c%dof6.json' % k))
    for k in range(12):
        if k != 5:
            J.append((600, ['certify_dense2.py', 'F1', '11', str(k), '12'], 'dense2_F1_m11_c%dof12.json' % k))
    J.sort(key=lambda t: -t[0])          # longest first
    return J


def run(job):
    rd, args, out_json, t_start, deadline = job
    if time.time() - t_start > deadline * 60:
        return {'cmd': 'python ' + ' '.join(args), 'json': out_json, 'skipped': 'deadline'}
    t0 = time.time()
    p = subprocess.run(['python', '-B'] + args, cwd=rd, capture_output=True, text=True)
    wall = time.time() - t0
    new = (Path(rd) / out_json).read_bytes() if (Path(rd) / out_json).exists() else None
    old = git_bytes(out_json)
    return {'cmd': 'python ' + ' '.join(args), 'exit': p.returncode, 'wall_secs': round(wall),
            'stdout_tail': p.stdout.strip().splitlines()[-1:] if p.stdout.strip() else [],
            'stderr_tail': p.stderr.strip().splitlines()[-3:] if p.stderr.strip() else [],
            'started_after_min': round((t0 - t_start) / 60, 1), 'json': out_json,
            'committed_found': old is not None,
            'identical_raw': new is not None and new == old,
            'identical_after_crlf_normalisation': (new is not None and old is not None and
                                                   new.replace(b'\r\n', b'\n') == old.replace(b'\r\n', b'\n')),
            'raw_has_crlf': new is not None and b'\r\n' in new}


if __name__ == '__main__':
    work, nproc, deadline = Path(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    for f in PYFILES:
        b = git_bytes(f)
        assert b is not None, f
        (work / f).write_bytes(b)
    t_start = time.time()
    J = jobs_rest()
    assert len(J) == 92, len(J)
    jobs = [(str(work), a, o, t_start, deadline) for _, a, o in J]
    recs = []
    with Pool(nproc) as pool:
        for rec in pool.imap_unordered(run, jobs):
            recs.append(rec)
            print(json.dumps(rec), flush=True)
            with open(HERE / 'replay_rest.json', 'w', encoding='utf-8', newline='\n') as fh:
                json.dump(sorted(recs, key=lambda r: r['json']), fh, indent=1)
                fh.write('\n')
    done = [r for r in recs if 'skipped' not in r]
    good = [r for r in done if r['exit'] == 0 and r['identical_after_crlf_normalisation']]
    print('REPLAY REST DONE: %d jobs, %d run, %d exit 0 and identical (after CRLF normalisation), %d raw-identical, '
          '%d skipped (deadline); total wall %.1f min'
          % (len(recs), len(done), len(good), sum(1 for r in done if r['identical_raw']),
             len(recs) - len(done), (time.time() - t_start) / 60))
