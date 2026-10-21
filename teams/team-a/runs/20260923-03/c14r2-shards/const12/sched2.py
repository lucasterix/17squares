"""sched2.py (shard c14r2 const12, run 20260923-04, NEW; the producer code is unchanged).

A scheduler with two kinds of work items, at most P child processes, one writer (this parent)
for certs/<level>_summary.json:

  ["new",    level, si, regions, signs, depth]
      a fresh producer job, run through the producer entry point
      `python3 c14x_run.py batch [...]` exactly as shard_sched.py does (F-domain initial boxes =
      itertools.product of the verified single open leaves, init 4, max_nodes 20000).
  ["deepen", level, si, regions, signs, extra_depth]
      REFINE an existing incomplete job: its open boxes (depth-exhausted '-' or time-limited 'T';
      a job with an LP-feasible centre 'F' or an aborted 'A' box is refused) are tiled again by the
      producer's own c14x_tile.tile(), called with init_boxes = those open boxes (child:
      `python3 sched2.py child ...`, settings copied from c14x_run.run_job: ABORT_FEASIBLE for
      N >= 2, COUPLED for cpairs/ctriples, DEADLINE from C14X_JOB_SECONDS).  The parent then
      appends the new certified leaf records to certs/<job>.jsonl.gz (the old records are kept
      byte-identically; the record format is unchanged) and replaces the job's summary entry:
      open = the new open boxes, boxes/farkas_leaves/secs accumulated, depth = old + extra,
      init_boxes unchanged (the F-domain product, which the verifier recomputes).

Why the merged file is a valid certificate for the verifier (c14x_verify.covers): the old
certified leaves together with the old open boxes form a bisection tiling of every initial box;
the new run bisects each old open box further, so old leaves + new leaves + new open boxes again
form a bisection tiling (covers() only requires, recursively, a dimension in which every inner
leaf has at most half the width, and depth is not enforced).  If no box stays open, covers()
returns True; the verifier re-checks every Farkas tree exactly in any case.

Usage: python3 sched2.py ITEMS.json [--procs P]     (PROCS file and STOP file as in shard_sched)
       python3 sched2.py child ITEM_JSON            (internal)
"""
import gzip
import itertools
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R      # noqa: E402

CERT = os.path.join(HERE, "certs")
DEEP = os.path.join(HERE, "certs_deep")


def jname(it):
    return R.job_name(it[1], it[2], [tuple(r) for r in it[3]], it[4])


def child(it):
    import c14x_tile as TT
    from fractions import Fraction as F
    _, level, si, regs, sg, extra = it
    regs = [tuple(r) for r in regs]
    name = R.job_name(level, si, regs, sg)
    summ = {r["job"]: r for r in json.load(open(os.path.join(CERT, f"{level}_summary.json")))}
    r = summ[name]
    N = len(regs)
    flags = [b[-1] for b in r["open"] if isinstance(b[-1], str)]
    assert not any(f in ("F", "A") for f in flags), "job has an LP-feasible/aborted box: refuse"
    ob = [[list(x) for x in b[:N]] for b in r["open"]]
    st = TT.load_structures()[si]
    TT.ABORT_FEASIBLE = N >= 2
    TT.COUPLED = ("cpairs" in level) or ("ctriples" in level)
    TT.DEADLINE = time.time() + float(os.environ.get("C14X_JOB_SECONDS", "1200"))
    try:        # optional global wall-clock stop (epoch seconds) for a clean shutdown; discovery control only
        TT.DEADLINE = min(TT.DEADLINE, float(open(os.path.join(HERE, "DEADLINE_EPOCH")).read().strip()))
    except (OSError, ValueError):
        pass
    t0 = time.time()
    certs, opens = TT.tile(st, regs, list(sg), init=4, depth=extra, max_nodes=20000, init_boxes=ob)
    os.makedirs(DEEP, exist_ok=True)
    tag = f"{name}.d{int(time.time())}"
    nleaf = 0

    def cnt(t):
        if "f" in t or "e" in t:
            return 1
        if "z" in t:
            return cnt(t["lo"]) + cnt(t["hi"])
        return sum(cnt(c) for c in t["c"].values())
    with gzip.open(os.path.join(DEEP, tag + ".jsonl.gz"), "wt") as fh:
        for box, tree in certs:
            nleaf += cnt(tree)
            fh.write(json.dumps({"box": box, "tree": tree}, separators=(",", ":")) + "\n")
    res = {"job": name, "tag": tag, "boxes": len(certs), "farkas_leaves": nleaf, "open": opens,
           "old_open": len(ob), "extra": extra, "secs": round(time.time() - t0, 1)}
    with open(os.path.join(DEEP, name + ".result.json"), "w") as fh:
        json.dump(res, fh)


def load_summ(level):
    p = os.path.join(CERT, f"{level}_summary.json")
    return {r["job"]: r for r in json.load(open(p))} if os.path.exists(p) else {}


def save_summ(level, d):
    p = os.path.join(CERT, f"{level}_summary.json")
    with open(p + ".tmp", "w") as fh:
        json.dump(sorted(d.values(), key=lambda x: x["job"]), fh, indent=0)
    os.replace(p + ".tmp", p)


def flagstr(opens):
    fl = {}
    for b in opens:
        k = b[-1] if isinstance(b[-1], str) else "-"
        fl[k] = fl.get(k, 0) + 1
    return fl


def merge_deepen(it, log):
    level = it[1]
    name = jname(it)
    rp = os.path.join(DEEP, name + ".result.json")
    if not os.path.exists(rp):
        return False
    res = json.load(open(rp))
    os.remove(rp)
    cp = os.path.join(CERT, name + ".jsonl.gz")
    assert os.stat(cp).st_nlink == 1, "refuse to rewrite a hard-linked file"
    with gzip.open(cp, "rt") as fh:
        old = fh.read()
    with gzip.open(os.path.join(DEEP, res["tag"] + ".jsonl.gz"), "rt") as fh:
        new = fh.read()
    if old and not old.endswith("\n"):
        old += "\n"
    with gzip.open(cp + ".tmp", "wt") as fh:
        fh.write(old + new)
    os.replace(cp + ".tmp", cp)
    d = load_summ(level)
    r = d[name]
    r["boxes"] += res["boxes"]
    r["farkas_leaves"] += res["farkas_leaves"]
    r["open"] = res["open"]
    r["depth"] = r["depth"] + res["extra"]
    r["secs"] = round(r["secs"] + res["secs"], 1)
    d[name] = r
    save_summ(level, d)
    with open(os.path.join(HERE, "logs", "deepen_history.jsonl"), "a") as fh:
        fh.write(json.dumps({k: res[k] for k in ("job", "tag", "boxes", "farkas_leaves", "old_open", "extra", "secs")}
                            | {"new_open": len(res["open"]), "flags": flagstr(res["open"])}) + "\n")
    print("DEEPEN", name, "old_open", res["old_open"], "+boxes", res["boxes"], "open", len(res["open"]),
          flagstr(res["open"]), res["secs"], "s", time.strftime("%H:%M:%S"), flush=True)
    return True


def collect_new(it):
    level = it[1]
    name = jname(it)
    sp = os.path.join(CERT, name + ".summary.json")
    if not os.path.exists(sp):
        return False
    r = json.load(open(sp))
    os.remove(sp)
    d = load_summ(level)
    d[name] = r
    save_summ(level, d)
    print(name, "boxes", r["boxes"], "leaves", r["farkas_leaves"], "open", len(r["open"]), flagstr(r["open"]),
          r["secs"], "s", time.strftime("%H:%M:%S"), flush=True)
    return True


def launch(it, ss):
    if it[0] == "deepen":
        return subprocess.Popen([sys.executable, os.path.abspath(__file__), "child", json.dumps(it)])
    _, level, si, regs, sg, depth = it
    regs = [tuple(r) for r in regs]
    fl = [[b[0] for b in ss[R.job_name("singles", si, (regs[q],), (sg[q],))]["open"]] for q in range(len(regs))]
    if any(not f for f in fl):
        print("SKIP (single complete)", jname(it), flush=True)
        return None
    ib = [list(p) for p in itertools.product(*fl)]
    path = os.path.join(CERT, jname(it) + ".jsonl.gz")
    if os.path.exists(path) and os.stat(path).st_nlink > 1:
        print("REFUSE (hard-linked producer file)", jname(it), flush=True)
        return None
    j = (level, si, [list(r) for r in regs], list(sg), 4, depth, 20000, ib)
    return subprocess.Popen([sys.executable, os.path.join(HERE, "c14x_run.py"), "batch", json.dumps([j])])


def main():
    if sys.argv[1] == "child":
        child(json.loads(sys.argv[2]))
        return
    if sys.argv[1] == "merge":
        # merge the finished result of an orphaned deepen child (its scheduler was stopped): ITEM_JSON
        print("merged" if merge_deepen(json.loads(sys.argv[2]), None) else "no result file", flush=True)
        return
    items = json.load(open(sys.argv[1]))
    argv = sys.argv[2:]
    procs = int(argv[argv.index("--procs") + 1]) if "--procs" in argv else 2
    ss = {r["job"]: r for r in json.load(open(os.path.join(CERT, "singles_summary.json")))}
    todo = []
    for it in items:
        d = load_summ(it[1])
        n = jname(it)
        if it[0] == "new" and n in d:
            print("SKIP (already run)", n, flush=True)
            continue
        if it[0] == "deepen" and (n not in d or not d[n]["open"]):
            print("SKIP (not run or complete)", n, flush=True)
            continue
        todo.append(it)
    print(len(todo), "items queued", flush=True)
    running = []
    fails = {}
    while todo or running:
        try:
            procs = int(open(os.path.join(HERE, "PROCS")).read().strip())
        except (OSError, ValueError):
            pass
        stop = os.path.exists(os.path.join(HERE, "STOP"))
        if stop and not running:
            print("STOP file: exiting with", len(todo), "queued", flush=True)
            break
        while todo and not stop and len(running) < min(procs, 2):
            it = todo.pop(0)
            if any(jname(k) == jname(it) for _, k in running):
                todo.append(it)
                break
            p = launch(it, ss)
            if p is not None:
                running.append((p, it))
        time.sleep(1.0)
        still = []
        for p, it in running:
            if p.poll() is None:
                still.append((p, it))
                continue
            ok = merge_deepen(it, None) if it[0] == "deepen" else collect_new(it)
            if not ok:
                n = jname(it)
                fails[n] = fails.get(n, 0) + 1
                print("JOB FAILED", it[0], n, p.returncode, "attempt", fails[n], flush=True)
                if fails[n] < 2:
                    todo.append(it)
        running = still
    print("SCHED2 DONE", flush=True)


if __name__ == "__main__":
    main()
