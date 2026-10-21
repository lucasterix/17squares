"""shard_sched.py (shard const-1, NEW scheduler; the producer code is unchanged).
Runs exact producer jobs through the producer's own entry point
    python3 c14x_run.py batch '[[level, si, regions, signs, init, depth, max_nodes, init_boxes]]'
with precise per-sign job lists (the producer's main loop can only select by regions), and
merges each job's certs/<job>.summary.json into certs/<level>_summary.json exactly as
c14x_run.main.collect does.  Initial boxes are the F-domain products computed exactly as in
c14x_run.main (--fdomain): itertools.product of the open leaves of the single jobs, in the
single summary's order.  The verifier recomputes and checks these boxes.

Usage: python3 shard_sched.py JOBS.json [--procs P] [--retry]
JOBS.json: [[level, si, [region,...], [sign,...], depth], ...]   (init 4, max_nodes 20000)
Per-job time limit: env C14X_JOB_SECONDS (read by c14x_run.run_job).
"""
import itertools
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R      # noqa: E402  (job_name only)

CERT = os.path.join(HERE, "certs")


def main():
    jobs_in = json.load(open(sys.argv[1]))
    argv = sys.argv[2:]
    procs = int(argv[argv.index("--procs") + 1]) if "--procs" in argv else 2
    retry = "--retry" in argv
    ss = {r["job"]: r for r in json.load(open(os.path.join(CERT, "singles_summary.json")))}
    summ = {}
    done = {}
    todo = []

    def prepare(jobs_in, front=False):
      new = []
      for level, si, regs, sg, depth in jobs_in:
        regs = [tuple(r) for r in regs]
        N = len(regs)
        name = R.job_name(level, si, regs, sg)
        if level not in done:
            p = os.path.join(CERT, f"{level}_summary.json")
            done[level] = {r["job"]: r for r in json.load(open(p))} if os.path.exists(p) else {}
        if name in done[level]:
            if not ((retry or front) and done[level][name]["open"]):
                continue
        fl = [[b[0] for b in ss[R.job_name("singles", si, (regs[q],), (sg[q],))]["open"]] for q in range(N)]
        if any(not f for f in fl):
            print("SKIP (single complete)", name, flush=True)
            continue
        ib = [list(p) for p in itertools.product(*fl)]
        path = os.path.join(CERT, name + ".jsonl.gz")
        if os.path.exists(path) and os.stat(path).st_nlink > 1:
            print("REFUSE (hard-linked producer file)", name, flush=True)
            continue
        new.append((level, si, [list(r) for r in regs], list(sg), 4, depth, 20000, ib))
      if front:
          todo[0:0] = new
      else:
          todo.extend(new)
      print(f"{len(new)} jobs added, {len(todo)} queued", flush=True)
    prepare(jobs_in)
    running = []
    fails = {}

    def collect(j):
        name = R.job_name(j[0], j[1], [tuple(r) for r in j[2]], j[3])
        sp = os.path.join(CERT, name + ".summary.json")
        if not os.path.exists(sp):
            return False
        with open(sp) as fh:
            r = json.load(fh)
        os.remove(sp)
        done[j[0]][r["job"]] = r
        with open(os.path.join(CERT, f"{j[0]}_summary.json"), "w") as fh:
            json.dump(sorted(done[j[0]].values(), key=lambda x: x["job"]), fh, indent=0)
        flags = {}
        for b in r["open"]:
            k = b[-1] if isinstance(b[-1], str) else "-"
            flags[k] = flags.get(k, 0) + 1
        print(r["job"], "boxes", r["boxes"], "leaves", r["farkas_leaves"], "open", len(r["open"]), flags,
              r["secs"], "s", time.strftime("%H:%M:%S"), flush=True)
        return True
    while todo or running:
        try:
            procs = int(open(os.path.join(HERE, "PROCS")).read().strip())   # adjustable while running
        except (OSError, ValueError):
            pass
        qa = os.path.join(HERE, "QUEUE_ADD.json")               # jobs appended while running (front of queue)
        if os.path.exists(qa):
            try:
                extra = json.load(open(qa))
                os.rename(qa, qa + f".taken.{int(time.time())}")
                prepare(extra, front=True)
            except (OSError, ValueError) as e:
                print("QUEUE_ADD unreadable", e, flush=True)
        if os.path.exists(os.path.join(HERE, "STOP")) and not running:
            print("STOP file: exiting with", len(todo), "queued", flush=True)
            break
        if os.path.exists(os.path.join(HERE, "STOP")):
            todo_hold, todo = todo, []
        else:
            todo_hold = None
        while todo and len(running) < procs:
            j = todo.pop(0)
            jn = R.job_name(j[0], j[1], [tuple(r) for r in j[2]], j[3])
            if jn in done.get(j[0], {}) and not done[j[0]][jn]["open"]:
                continue                      # already complete (duplicate queue entry)
            if any(R.job_name(k[0], k[1], [tuple(r) for r in k[2]], k[3]) == jn for _, k in running):
                continue                      # already running
            p = subprocess.Popen([sys.executable, os.path.join(HERE, "c14x_run.py"), "batch", json.dumps([j])])
            running.append((p, j))
        time.sleep(1.0)
        still = []
        for p, j in running:
            if p.poll() is None:
                still.append((p, j))
                continue
            if not collect(j):
                name = R.job_name(j[0], j[1], [tuple(r) for r in j[2]], j[3])
                fails[name] = fails.get(name, 0) + 1
                print("JOB FAILED", name, p.returncode, "attempt", fails[name], flush=True)
                if fails[name] < 3:
                    todo.append(j)
        running = still
        if todo_hold is not None:
            todo = todo_hold
    print("SCHED DONE", flush=True)


if __name__ == "__main__":
    main()
