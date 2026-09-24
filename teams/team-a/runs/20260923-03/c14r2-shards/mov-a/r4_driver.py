"""r4_driver.py -- [mov-a, run 20260923-04] NEW resumable scheduler (producer files unchanged).

Runs pair/triple jobs of structure 138 as checkpointed UNITS (r4_unit.py): a unit tiles a chunk of
a job's pending boxes with a deadline; its certified boxes are appended to the job's certificate
file certs/<job>.jsonl.gz (gzip members concatenated; format unchanged) and the job's record in
certs/<level>_summary.json is updated (open = pending leaves, flag 'T' = not yet examined).
A job is complete when no open leaf remains.  A leaf flagged 'F' (LP-feasible centre tilt) makes
the job incomplete for good (it is not resumed).  Only ORDER, CHUNKING and RESUMPTION differ from
c14x_run.py: the job tuples (level, si, regions, signs, init, depth, max_nodes, F-domain initial
boxes) are the ones c14x_run.py --fdomain builds.  Nothing here is evidence: c14x_verify.py
re-checks every certificate and the covering of the recorded init_boxes.

Usage: python3 r4_driver.py TARGETS.json [--procs 2] [--unit-secs 1800] [--hours 4.5] [--chunks 2]
TARGETS.json: list of [level, si, [region, ...]] (all sign combinations) or
              [level, si, [region, ...], [sign, ...]] (one sign combination), in priority order.
"""
import fcntl
import gzip
import itertools
import json
import math
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, "certs")
WORK = os.path.join(HERE, "r4work")
LOG = os.path.join(HERE, "logs", "r4_driver.log")
sys.path.insert(0, HERE)
import c14x_run as RUN                      # noqa: E402  (job_name, fleaves)

DEFAULTS = {"mcpairs": (4, 12), "mpairs": (4, 12), "mctriples": (2, 15), "mtriples": (2, 15)}


def log(*a):
    s = time.strftime("%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(LOG, "a") as fh:
        fh.write(s + "\n")


def summ_path(level):
    return os.path.join(CERT, f"{level}_summary.json")


def read_summ(level):
    p = summ_path(level)
    if not os.path.exists(p):
        return {}
    with open(p) as fh:
        return {r["job"]: r for r in json.load(fh)}


def write_record(level, rec):
    p = summ_path(level)
    with open(p + ".lock", "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        d = read_summ(level)
        d[rec["job"]] = rec
        with open(p + ".tmp", "w") as fh:
            json.dump(sorted(d.values(), key=lambda r: r["job"]), fh, indent=0)
        os.replace(p + ".tmp", p)
        fcntl.flock(lk, fcntl.LOCK_UN)


def bkey(b):
    from fractions import Fraction as F
    return tuple((F(x[0]), F(x[1])) for x in b)


class Job:
    def __init__(self, level, si, regions, signs):
        self.level, self.si = level, si
        self.regions = [tuple(r) for r in regions]
        self.signs = tuple(signs)
        self.name = RUN.job_name(level, si, self.regions, self.signs)
        N = len(self.regions)
        rec = read_summ(level).get(self.name)
        self.blocked = None
        if rec is None:
            fl = [RUN.fleaves("m", si, self.regions[q], self.signs[q]) for q in range(N)]
            if any(not f for f in fl):
                self.skip = "single"               # excluded by a complete single; no job needed
                self.pending = []
                self.rec = None
                return
            ib = [list(p) for p in itertools.product(*fl)]
            init, depth = DEFAULTS[level]
            self.rec = {"job": self.name, "si": si, "regions": [list(r) for r in self.regions],
                        "signs": list(self.signs), "init": init, "depth": depth, "boxes": 0,
                        "farkas_leaves": 0, "open": [b + ["T"] for b in ib], "secs": 0.0,
                        "init_boxes": ib, "labels": True, "r4_units": 0}
            self.fresh = True
        else:
            self.rec = rec
            self.fresh = False
        self.skip = None
        flags = set(b[-1] for b in self.rec["open"] if isinstance(b[-1], str))
        if flags & {"F", "A"}:
            self.blocked = "LP-feasible centre (F) in an earlier run"
        self.pending = [b[:N] for b in self.rec["open"]]
        self.inflight = 0

    def done(self):
        return self.skip is not None or (not self.pending and self.inflight == 0 and not self.rec["open"])


def merge(job, unit_boxes, out):
    with open(out + ".done.json") as fh:
        res = json.load(fh)
    gz = os.path.join(CERT, job.name + ".jsonl.gz")
    newc = out + ".certs.jsonl.gz"
    with open(gz + ".tmp", "wb") as fo:
        if os.path.exists(gz):
            with open(gz, "rb") as fi:
                while True:
                    blk = fi.read(1 << 20)
                    if not blk:
                        break
                    fo.write(blk)
        with open(newc, "rb") as fi:
            fo.write(fi.read())
    os.replace(gz + ".tmp", gz)
    rec = job.rec
    ub = set(bkey(b) for b in unit_boxes)
    N = len(job.regions)
    rec["open"] = [o for o in rec["open"] if bkey(o[:N]) not in ub] + res["open"]
    rec["boxes"] += res["ncerts"]
    rec["farkas_leaves"] += res["nleaf"]
    rec["secs"] = round(rec["secs"] + res["secs"], 1)
    rec["r4_units"] = rec.get("r4_units", 0) + 1
    write_record(job.level, rec)
    flags = set(b[-1] for b in res["open"] if isinstance(b[-1], str))
    return res, flags


def main():
    argv = sys.argv[2:]
    opt = lambda k, d: type(d)(argv[argv.index(k) + 1]) if k in argv else d
    procs, usecs, hours, chunks = opt("--procs", 2), opt("--unit-secs", 1800.0), opt("--hours", 4.5), opt("--chunks", 2)
    stop_at = time.time() + hours * 3600
    os.makedirs(WORK, exist_ok=True)
    jobs = []
    for t in json.load(open(sys.argv[1])):
        level, si, ms = t[0], t[1], t[2]
        sgs = [tuple(t[3])] if len(t) > 3 else list(itertools.product((1, -1), repeat=len(ms)))
        for sg in sgs:
            j = Job(level, si, ms, sg)
            j.ms = tuple(tuple(r) for r in ms)
            jobs.append(j)
    log("start", len(jobs), "jobs; procs", procs, "unit secs", usecs, "hours", hours)
    bad_ms = set()
    for j in jobs:
        if j.blocked:
            bad_ms.add((j.si, j.ms))
            log("blocked", j.name, j.blocked)
    running = []
    uid = [0]

    def next_unit():
        for j in jobs:
            if j.skip or j.blocked or (j.si, j.ms) in bad_ms or not j.pending:
                continue
            n = len(j.pending)
            size = max(1, math.ceil(n / chunks)) if j.inflight == 0 else n
            chunk, j.pending = j.pending[:size], j.pending[size:]
            return j, chunk
        return None
    while True:
        while len(running) < procs and time.time() < stop_at:
            nu = next_unit()
            if nu is None:
                break
            j, chunk = nu
            uid[0] += 1
            out = os.path.join(WORK, f"u{int(time.time())}_{uid[0]}")
            secs = min(usecs, max(60.0, stop_at - time.time()))
            spec = {"level": j.level, "si": j.si, "regions": [list(r) for r in j.regions], "signs": list(j.signs),
                    "init": j.rec["init"], "depth": j.rec["depth"], "max_nodes": 20000, "secs": secs,
                    "boxes": chunk, "out": out}
            with open(out + ".spec.json", "w") as fh:
                json.dump(spec, fh)
            lf = open(out + ".log", "w")
            p = subprocess.Popen([sys.executable, os.path.join(HERE, "r4_unit.py"), out + ".spec.json"],
                                 stdout=lf, stderr=subprocess.STDOUT)
            j.inflight += 1
            running.append((p, j, chunk, out, time.time()))
            log("launch", j.name, "boxes", len(chunk), "secs", int(secs), "pending", len(j.pending))
        if not running:
            break
        time.sleep(2)
        still = []
        for p, j, chunk, out, t0 in running:
            if p.poll() is None:
                still.append((p, j, chunk, out, t0))
                continue
            j.inflight -= 1
            if p.returncode != 0 or not os.path.exists(out + ".done.json"):
                log("UNIT FAILED", j.name, "rc", p.returncode, "log", out + ".log")
                j.pending = chunk + j.pending          # retry later (whole chunk)
                j.fails = getattr(j, "fails", 0) + 1
                if j.fails >= 3:
                    j.blocked = "unit failed 3 times"
                    bad_ms.add((j.si, j.ms))
                continue
            res, flags = merge(j, chunk, out)
            N = len(j.regions)
            tb = [b[:N] for b in res["open"] if b[-1] == "T"]
            nonT = [b for b in res["open"] if b[-1] != "T"]
            log("unit", j.name, "certs", res["ncerts"], "leaves", res["nleaf"], "open", len(res["open"]),
                "flags", "".join(sorted(flags)) or "-", res["secs"], "s; job open now", len(j.rec["open"]))
            if flags & {"F", "A"}:
                j.blocked = "LP-feasible centre"
                bad_ms.add((j.si, j.ms))
                log("BLOCKED", j.name, "F leaf", [b for b in res["open"] if b[-1] == "F"][:1])
            elif nonT:
                j.blocked = "open leaf at depth limit"
                bad_ms.add((j.si, j.ms))
                log("BLOCKED", j.name, "depth-limit leaf", nonT[:1])
            else:
                j.pending = j.pending + tb
            for ext in (".spec.json", ".done.json", ".certs.jsonl.gz"):
                if os.path.exists(out + ext):
                    os.remove(out + ext)
            if j.done():
                log("JOB COMPLETE", j.name, "boxes", j.rec["boxes"], "leaves", j.rec["farkas_leaves"], j.rec["secs"], "s")
        running = still
    # final status
    for j in jobs:
        if j.skip:
            continue
        st = "complete" if not j.rec["open"] else ("blocked: " + j.blocked if j.blocked else f"open {len(j.rec['open'])}")
        log("status", j.name, st)
    log("driver stop")


if __name__ == "__main__":
    main()
