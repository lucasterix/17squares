"""sched.py -- shard mov-a scheduler (run 20260923-03). Derived from c14-shards/moving-2/sched.py
(run 20260923-01); changes: MINE list, optional --depth. The producer code is unchanged.

It builds exactly the job tuples that `c14x_run.py mpairs --fdomain` builds
(level, si, regions, signs, init=4, depth=12, max_nodes=20000, init_boxes = product
of the single F-domains) and runs them through the producer's own entry point
`c14x_run.py batch '[job]'`, which writes certs/<job>.jsonl.gz and a per-job summary.
The scheduler only changes the ORDER in which jobs run and SKIPS jobs whose pair is no
longer needed (every open triple containing it is already closed by another pair).
It merges per-job summaries into certs/<level>_summary.json in the driver's format.
Nothing here is evidence: the verifier `c14x_verify.py` recomputes everything.

Usage: python3 sched.py LEVEL SECONDS [--procs 2] [--only si,...] [--retry-timeouts]
       [--hours H]
LEVEL is mpairs (decoupled) or mcpairs (coupled). --retry-timeouts drops summary
entries that ended by the time limit ('T' leaves) so they are rerun with SECONDS.
"""
import itertools
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, "certs")
sys.path.insert(0, HERE)
import c14x_run as RUN                     # noqa: E402  (job_name, elabeled_regions)
import c14x_tile as TT                     # noqa: E402

MINE = [30, 138]
LOG = os.path.join(HERE, "sched.log")


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(LOG, "a") as fh:
        fh.write(s + "\n")


def load(path):
    if os.path.exists(path):
        with open(path) as fh:
            return {r["job"]: r for r in json.load(fh)}
    return {}


def main():
    level = sys.argv[1]
    secs = sys.argv[2]
    argv = sys.argv[3:]
    procs = int(argv[argv.index("--procs") + 1]) if "--procs" in argv else 2
    only = [int(x) for x in argv[argv.index("--only") + 1].split(",")] if "--only" in argv else MINE
    hours = float(argv[argv.index("--hours") + 1]) if "--hours" in argv else 99.0
    depth = int(argv[argv.index("--depth") + 1]) if "--depth" in argv else 12
    # [mov-a] --skip-disc FILE[,FILE]: skip (si, pair, signs) whose float discovery (disc_pairs.py)
    # found an LP-feasible centre tilt -- such a job would abort as incomplete. Order/skip only.
    skipd = set()
    if "--skip-disc" in argv:
        for fn in argv[argv.index("--skip-disc") + 1].split(","):
            for l in open(os.path.join(HERE, fn)):
                d = json.loads(l)
                if d["feasible"] > 0:
                    skipd.add((d["si"], tuple(tuple(c) for c in d["pair"]), tuple(d["signs"])))
    stop_at = time.time() + hours * 3600
    assert set(only) <= set(MINE)
    pats = TT.load_patterns()
    singles = load(os.path.join(CERT, "msingles_summary.json"))
    summ_path = os.path.join(CERT, f"{level}_summary.json")
    done = load(summ_path)
    other = load(os.path.join(CERT, ("mcpairs" if level == "mpairs" else "mpairs") + "_summary.json"))
    if "--retry-timeouts" in argv:
        drop = [k for k, r in done.items() if any(len(b) > 2 and b[-1] == "T" for b in r["open"])]
        for k in drop:
            del done[k]
        log("retry: dropped", len(drop), "timed-out entries")

    def sclosed(si, r, g):
        nm = RUN.job_name("msingles", si, (r,), (g,))
        return not singles[nm]["open"]

    def jcomplete(si, rs, sg):
        for d in (done, other):
            for lv in ("mpairs", "mcpairs"):
                r = d.get(RUN.job_name(lv, si, rs, sg))
                if r is not None and not r["open"]:
                    return True
        return False

    def jtried(si, rs, sg):
        return RUN.job_name(level, si, rs, sg) in done

    def pair_state(si, rs):
        """'closed', 'failed' (some needed job ran and is incomplete), or 'todo'."""
        st = "closed"
        for sg in itertools.product((1, -1), repeat=2):
            if sclosed(si, rs[0], sg[0]) or sclosed(si, rs[1], sg[1]) or jcomplete(si, rs, sg):
                continue
            if jtried(si, rs, sg):
                return "failed"
            st = "todo"
        return st

    # structures: cells in the verifier/driver order, open triples (singles only; pairs recomputed)
    S = {}
    for si in only:
        cells = RUN.elabeled_regions(pats[si])
        idx = {c: k for k, c in enumerate(cells)}
        trip = []
        for ms in itertools.combinations_with_replacement(cells, 3):
            if any(sclosed(si, r, 1) and sclosed(si, r, -1) for r in ms):
                continue
            trip.append(ms)
        S[si] = (cells, idx, trip)

    def open_triples(si):
        cells, idx, trip = S[si]
        out = []
        for ms in trip:
            if any(pair_state(si, (ms[a], ms[b])) == "closed" for a, b in ((0, 1), (0, 2), (1, 2))):
                continue
            out.append(ms)
        return out

    def want_ok(si, rs, sg):
        # [mov-a] --want-disc FILE: run only (si, pair, signs) that a float discovery file lists with
        # no LP-feasible centre (re-read on every call, the file may still be growing). Order/skip only.
        if "--want-disc" not in argv:
            return True
        ok = set()
        for l in open(os.path.join(HERE, argv[argv.index("--want-disc") + 1])):
            d = json.loads(l)
            if d["feasible"] == 0:
                ok.add((d["si"], tuple(tuple(c) for c in d["pair"]), tuple(d["signs"])))
        return (si, tuple(tuple(c) for c in rs), tuple(sg)) in ok

    def next_jobs():
        """ordered list of runnable jobs: small structures first; within a structure the
        pairs that sit in the most open triples (same-cell pairs first on ties)."""
        order = []
        for si in only:
            ot = open_triples(si)
            if not ot:
                continue
            cnt = {}
            for ms in ot:
                for a, b in ((0, 1), (0, 2), (1, 2)):
                    rs = (ms[a], ms[b])
                    cnt[rs] = cnt.get(rs, 0) + 1
            jobs = []
            for rs, c in cnt.items():
                if pair_state(si, rs) != "todo":
                    continue
                for sg in itertools.product((1, -1), repeat=2):
                    if sclosed(si, rs[0], sg[0]) or sclosed(si, rs[1], sg[1]):
                        continue
                    if jcomplete(si, rs, sg) or jtried(si, rs, sg):
                        continue
                    if (si, tuple(tuple(c) for c in rs), tuple(sg)) in skipd:
                        continue
                    if not want_ok(si, rs, sg):
                        continue
                    jobs.append((-c, rs[0] != rs[1], rs, sg))
            jobs.sort(key=lambda t: (t[0], t[1], t[2], t[3]))
            order.append((len(ot), si, jobs))
        order.sort(key=lambda t: (t[0], t[1]))
        out = []
        for _, si, jobs in order:
            for (_, _, rs, sg) in jobs:
                out.append((si, rs, sg))
        return out

    def job_tuple(si, rs, sg):
        fl = [[b[0] for b in singles[RUN.job_name("msingles", si, (rs[q],), (sg[q],))]["open"]] for q in range(2)]
        ib = [list(p) for p in itertools.product(*fl)]
        return (level, si, rs, sg, 4, depth, 20000, ib)

    env = dict(os.environ)
    env["C14X_JOB_SECONDS"] = secs
    running = {}
    mine_new = {}
    log("start", level, "secs", secs, "procs", procs, "structures", len(only))
    while True:
        # collect finished
        changed = False
        for nm in list(running):
            p, t0 = running[nm]
            if p.poll() is None:
                continue
            del running[nm]
            sp = os.path.join(CERT, nm + ".summary.json")
            if os.path.exists(sp):
                with open(sp) as fh:
                    r = json.load(fh)
                os.remove(sp)
                done[r["job"]] = r
                mine_new[r["job"]] = r
                changed = True
                tag = "".join(sorted(set(b[-1] for b in r["open"] if len(b) > 2)))
                log(r["job"], "leaves", r["farkas_leaves"], "open", len(r["open"]), tag, r["secs"], "s")
            else:
                log("JOB FAILED", nm, p.returncode)
        if changed:
            # merge-write under a lock: several schedulers (disjoint structures) share the file
            import fcntl
            with open(summ_path + ".lock", "a") as lk:
                fcntl.flock(lk, fcntl.LOCK_EX)
                cur = load(summ_path)
                cur.update(mine_new)
                tmp = summ_path + f".tmp{os.getpid()}"
                with open(tmp, "w") as fh:
                    json.dump(sorted(cur.values(), key=lambda r: r["job"]), fh, indent=0)
                os.replace(tmp, summ_path)
                fcntl.flock(lk, fcntl.LOCK_UN)
        if time.time() > stop_at and not running:
            log("time budget reached")
            break
        if len(running) < procs and time.time() < stop_at:
            cand = [j for j in next_jobs() if RUN.job_name(level, j[0], j[1], j[2]) not in running]
            if not cand and not running:
                if "--wait-more" in argv and time.time() < stop_at:
                    time.sleep(30)
                    continue
                log("no more jobs")
                break
            for si, rs, sg in cand[:procs - len(running)]:
                jt = job_tuple(si, rs, sg)
                nm = RUN.job_name(level, si, rs, sg)
                gz = os.path.join(CERT, nm + ".jsonl.gz")
                if os.path.exists(gz):
                    assert os.stat(gz).st_nlink == 1, ("refusing to overwrite a hard-linked file", gz)
                arg = "[" + RUN.job_args_str(jt) + "]"
                p = subprocess.Popen([sys.executable, os.path.join(HERE, "c14x_run.py"), "batch", arg], env=env)
                running[nm] = (p, time.time())
        time.sleep(0.3)
    tot = 0
    for si in only:
        n = len(open_triples(si))
        tot += n
        log("structure", si, "open triples (producer-side view)", n)
    log("total open triples (producer-side view)", tot)


if __name__ == "__main__":
    main()
