"""Task 3: replay the PRODUCER's own scripts in a temporary copy (not in its directory) and compare
the JSON they write with the committed JSON (git HEAD bytes; LF).  The producer's certify_m5/m6/
refined write with Python's default text mode (CRLF on Windows), so both the raw comparison and
the comparison after CRLF->LF normalisation are reported.
Usage: python adv_replay.py REPLAY_DIR NPROC DEADLINE_MIN [JOBSET]
  JOBSET 'small' (default: the representative subset), 'dense2m12' (certify_dense2.py F1 12 k 28,
  k = 0..27, a chunk is only STARTED while elapsed < DEADLINE_MIN), or 'all' (both).
Writes replay_<JOBSET>.json (one record per job: command, exit code, wall seconds, stdout tail,
json file, identical_raw, identical_after_crlf_normalisation).
"""
import sys, json, time, subprocess
from pathlib import Path
from multiprocessing import Pool

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
PROD_REL = 'teams/team-b/runs/20260922-01/m5-flow/'


def committed(name):
    r = subprocess.run(['git', 'show', 'HEAD:' + PROD_REL + name], cwd=REPO, capture_output=True)
    return r.stdout if r.returncode == 0 else None


def run(job):
    rd, args, out_json, t_start, deadline = job
    if deadline is not None and time.time() - t_start > deadline * 60:
        return {'cmd': ' '.join(args), 'skipped': 'deadline'}
    t0 = time.time()
    p = subprocess.run(['python', '-B'] + args, cwd=rd, capture_output=True, text=True)
    wall = time.time() - t0
    rec = {'cmd': 'python ' + ' '.join(args), 'exit': p.returncode, 'wall_secs': round(wall),
           'stdout_tail': p.stdout.strip().splitlines()[-2:] if p.stdout.strip() else [],
           'stderr_tail': p.stderr.strip().splitlines()[-3:] if p.stderr.strip() else [],
           'started_after_min': round((t0 - t_start) / 60, 1)}
    if out_json:
        new = (Path(rd) / out_json).read_bytes() if (Path(rd) / out_json).exists() else None
        old = committed(out_json)
        rec['json'] = out_json
        rec['identical_raw'] = new is not None and new == old
        rec['identical_after_crlf_normalisation'] = (new is not None and old is not None and
                                                     new.replace(b'\r\n', b'\n') == old.replace(b'\r\n', b'\n'))
        rec['raw_has_crlf'] = new is not None and b'\r\n' in new
    return rec


def small_jobs():
    return [
        (['certify_m5.py'], 'certificate_m5.json'),
        (['certify_m6.py', 'F1'], 'certificate_m6_F1.json'),
        (['certify_m6.py', 'F13'], 'certificate_m6_F13.json'),
        (['certify_refined.py', 'F1', '7', '8', '12'], 'refined_F1_m7_c8of12.json'),
        (['certify_shave.py', 'F1', '7'], 'shave_F1_m7.json'),
        (['certify_shave.py', 'F13', '8'], 'shave_F13_m8.json'),
        (['certify_shave.py', 'F1', '8', '1', '3'], 'shave_F1_m8_c1of3.json'),
        (['certify_shave.py', 'F7', '9', '0', '2'], 'shave_F7_m9_c0of2.json'),
        (['certify_dense.py', 'F1', '10', '3', '6'], 'dense_F1_m10_c3of6.json'),
        (['certify_dense2.py', 'F1', '11', '5', '12'], 'dense2_F1_m11_c5of12.json'),
        (['check_obstruction_m10.py'], None),
        (['test_lb_soundness.py'], None),
        (['test_dense_soundness.py'], None),
    ]


if __name__ == '__main__':
    rd, nproc, deadline = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    jobset = sys.argv[4] if len(sys.argv) > 4 else 'small'
    t_start = time.time()
    jobs = []
    if jobset in ('dense2m12', 'all'):
        jobs += [(rd, ['certify_dense2.py', 'F1', '12', str(k), '28'], 'dense2_F1_m12_c%dof28.json' % k, t_start, deadline)
                 for k in range(28)]
    if jobset in ('small', 'all'):
        jobs += [(rd, a, o, t_start, None) for a, o in small_jobs()]
    with Pool(nproc) as pool:
        recs = []
        for rec in pool.imap(run, jobs):
            recs.append(rec)
            print(json.dumps(rec), flush=True)
            (HERE / ('replay_%s.json' % jobset)).write_text(json.dumps(recs, indent=1) + '\n', encoding='utf-8', newline='\n')
    print('REPLAY DONE: %d jobs, total wall %.1f min' % (len(recs), (time.time() - t_start) / 60))
