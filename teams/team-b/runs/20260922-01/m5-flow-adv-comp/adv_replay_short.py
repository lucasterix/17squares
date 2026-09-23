"""Companion of adv_replay_rest.py: runs only its SHORT jobs (estimated <= 30 s: certify_refined
F1 7 chunks, certify_shave m = 7 and m = 8) in a separate fresh directory, so that they are
replayed even if adv_replay_rest.py reaches its start deadline before them (it runs the longest
jobs first).  Same comparison (git show cca7218 bytes).
Usage: python adv_replay_short.py WORK_DIR NPROC     -> replay_short.json (LF)
"""
import sys, json, time, shutil
from pathlib import Path
from multiprocessing import Pool
import adv_replay_rest as RR

HERE = Path(__file__).resolve().parent

if __name__ == '__main__':
    work, nproc = Path(sys.argv[1]), int(sys.argv[2])
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    for f in RR.PYFILES:
        (work / f).write_bytes(RR.git_bytes(f))
    t_start = time.time()
    J = [(a, o) for est, a, o in RR.jobs_rest() if est <= 30]
    jobs = [(str(work), a, o, t_start, 10 ** 6) for a, o in J]
    recs = []
    with Pool(nproc) as pool:
        for rec in pool.imap_unordered(RR.run, jobs):
            recs.append(rec)
            print(json.dumps(rec), flush=True)
    with open(HERE / 'replay_short.json', 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(sorted(recs, key=lambda r: r['json']), fh, indent=1)
        fh.write('\n')
    good = [r for r in recs if r['exit'] == 0 and r['identical_after_crlf_normalisation']]
    print('REPLAY SHORT DONE: %d jobs, %d exit 0 and identical (after CRLF normalisation), %d raw-identical; wall %.1f min'
          % (len(recs), len(good), sum(1 for r in recs if r['identical_raw']), (time.time() - t_start) / 60))
