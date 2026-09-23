"""c14x_run.py -- driver: certified tilings of singles, pairs and (when needed)
triples of T squares for the 21 constant hole structures.

Usage:
  python3 c14x_run.py singles  [--procs P] [--depth D]
  python3 c14x_run.py pairs    [--procs P] [--depth D] [--only si,...]
  python3 c14x_run.py triples  --only si [--procs P] [--depth D]
Writes certs/<level>_<si>_<regions>_<signs>.jsonl.gz (one JSON record per leaf box:
{"box": [[m0,m1],...], "tree": ...}) and certs/<level>_summary.json.
A job is a (structure si, region tuple, sign tuple); its domain is
[MMIN, MMAX]^N in m = tan(t/2), split into an init^N grid and refined by
bisection of the widest side (ties: lowest index) down to depth D.
"""
import gzip
import itertools
import json
import os
import sys
import time

from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_tile as TT                      # noqa: E402
from c14x_geom import MMAX, MMIN            # noqa: E402

CERT = os.path.join(HERE, "certs")


def reg_code(r):
    if len(r) == 2 or (r[1] == "*" and r[3] == "*"):
        return f"{r[0]}{r[-2] if len(r) == 4 else r[1]}" if len(r) == 4 else f"{r[0]}{r[1]}"
    return f"{r[0]}{r[1]}{r[2]}{r[3]}"


def labels(comp):
    bands = comp[2]
    if len(bands) == 2:
        return [str(bands[0]), str(bands[1]), "B"]
    return ["*"]


def elabels(comp):
    bands = comp[2]
    out = [f"e{j}{j}" for j in bands]
    out += [f"e{j}{j + 1}" for j in bands if j + 1 in bands]
    return out


def elabeled_regions(st):
    return [(ix, lx, iy, ly) for ix, cxx in enumerate(st["cx"]) for lx in elabels(cxx)
            for iy, cyy in enumerate(st["cy"]) for ly in elabels(cyy)]


def labeled_regions(st):
    out = []
    for ix, cxx in enumerate(st["cx"]):
        for lx in labels(cxx):
            for iy, cyy in enumerate(st["cy"]):
                for ly in labels(cyy):
                    if lx == "*" and ly == "*":
                        out.append((ix, iy))
                    else:
                        out.append((ix, lx, iy, ly))
    return out


def job_name(level, si, regions, signs):
    r = "-".join(reg_code(x) for x in regions)
    s = "".join("p" if g > 0 else "m" for g in signs)
    return f"{level}_{si:02d}_{r}_{s}"


_SS = {}


def fleaves(level_prefix, si, reg, sg):
    """open (uncertified) leaves of the single job of (cell, sign): the F-domain."""
    if level_prefix not in _SS:
        sp = os.path.join(CERT, level_prefix + "singles_summary.json")
        with open(sp) as fh:
            _SS[level_prefix] = {r["job"]: r for r in json.load(fh)}
    ss = _SS[level_prefix]
    r = ss[job_name(level_prefix + "singles", si, (reg,), (sg,))]
    return [b[0] for b in r["open"]]


def run_job(args):
    level, si, regions, signs, init, depth, max_nodes = args[:7]
    init_boxes = args[7] if len(args) > 7 else None
    sts = TT.load_patterns() if level.startswith("m") else TT.load_structures()
    st = sts[si]
    TT.ABORT_FEASIBLE = len(regions) >= 2        # an LP-feasible centre makes a pair/triple job incomplete
    TT.COUPLED = ("cpairs" in level) or ("ctriples" in level)   # shared core-centre variables
    TT.DEADLINE = time.time() + float(os.environ.get("C14X_JOB_SECONDS", "1200"))   # per-job time limit
    # const-2 shard change: optional depth of spatial (z) case splits per tilt box; default = producer's 1
    TT.ZDEPTH = int(os.environ.get("C14X_ZDEPTH", str(TT.ZDEPTH)))
    t0 = time.time()
    certs, opens = TT.tile(st, [tuple(r) for r in regions], list(signs), init=init, depth=depth,
                           max_nodes=max_nodes, init_boxes=init_boxes)
    name = job_name(level, si, regions, signs)
    path = os.path.join(CERT, name + ".jsonl.gz")
    nleaf = 0

    def cnt(t):
        if "f" in t or "e" in t:
            return 1
        if "z" in t:
            return cnt(t["lo"]) + cnt(t["hi"])
        return sum(cnt(c) for c in t["c"].values())
    with gzip.open(path, "wt") as fh:
        for box, tree in certs:
            nleaf += cnt(tree)
            fh.write(json.dumps({"box": box, "tree": tree}, separators=(",", ":")) + "\n")
    out = {"job": name, "si": si, "regions": [list(r) for r in regions], "signs": list(signs),
           "init": init, "depth": depth, "boxes": len(certs), "farkas_leaves": nleaf,
           "open": opens, "secs": round(time.time() - t0, 1)}
    if init_boxes is not None:
        out["init_boxes"] = init_boxes
    return out


def job_args_str(j):
    level, si, regions, signs, init, depth, max_nodes = j[:7]
    extra = [j[7]] if len(j) > 7 else []
    return json.dumps([level, si, [list(r) for r in regions], list(signs), init, depth, max_nodes] + extra)


def main():
    if sys.argv[1] in ("job", "batch"):
        jl = json.loads(sys.argv[2])
        if sys.argv[1] == "job":
            jl = [jl]
        for j in jl:
            r = run_job((j[0], j[1], [tuple(x) for x in j[2]], tuple(j[3]), j[4], j[5], j[6]) + tuple(j[7:]))
            r["labels"] = True
            with open(os.path.join(CERT, r["job"] + ".summary.json"), "w") as fh:
                json.dump(r, fh)
        return
    import subprocess
    level = sys.argv[1]
    procs = 3
    base = level[1:] if level.startswith("m") else level
    depth = {"singles": 9, "pairs": 8, "triples": 7, "cpairs": 8, "ctriples": 7}[base]
    init = {"singles": 8, "pairs": 4, "triples": 2, "cpairs": 4, "ctriples": 2}[base]
    only = None
    max_nodes = 20000
    argv = sys.argv[2:]
    for k, a in enumerate(argv):
        if a == "--procs":
            procs = int(argv[k + 1])
        if a == "--depth":
            depth = int(argv[k + 1])
        if a == "--init":
            init = int(argv[k + 1])
        if a == "--maxnodes":
            max_nodes = int(argv[k + 1])
        if a == "--only":
            only = [int(x) for x in argv[k + 1].split(",")]
    os.makedirs(CERT, exist_ok=True)
    moving = level.startswith("m")
    sts = TT.load_patterns() if moving else TT.load_structures()
    jobs = []
    for si, st in enumerate(sts):
        if only is not None and si not in only:
            continue
        if moving:
            regs = elabeled_regions(st)
        else:
            regs = labeled_regions(st) if "--labels" in argv else [(i, j) for i in range(len(st["cx"])) for j in range(len(st["cy"]))]
        N = {"singles": 1, "pairs": 2, "triples": 3, "cpairs": 2, "ctriples": 3}[base]
        if "--todo" in argv:
            # work list: the open multisets of the verifier's closure (information only)
            with open(argv[argv.index("--todo") + 1]) as fh:
                vj = json.load(fh)
            combos = []
            for c in vj["closure"]:
                if c["si"] != si:
                    continue
                for ms in c["open_multisets"]:
                    rs = tuple((r[0], r[2]) if (r[1] == "*" and r[3] == "*") else tuple(r) for r in ms)
                    combos.append(rs)
        else:
            combos = list(itertools.combinations_with_replacement(regs, N))
            if N >= 2 and "--skip-closed-singles" in argv:
                # a cell whose single job is complete for both signs is excluded by itself;
                # multisets containing it need no pair/triple job (information from the
                # producer summary; the verifier recomputes the closure from certificates)
                sp = os.path.join(CERT, ("m" if moving else "") + "singles_summary.json")
                closed = set()
                if os.path.exists(sp):
                    with open(sp) as fh:
                        ss = {r["job"]: r for r in json.load(fh)}
                    for r in regs:
                        ok = True
                        for g in (1, -1):
                            nm = job_name(("m" if moving else "") + "singles", si, (r,), (g,))
                            if nm not in ss or ss[nm]["open"]:
                                ok = False
                        if ok:
                            closed.add(r)
                combos = [rs for rs in combos if not any(r in closed for r in rs)]
        if "--select" in argv:
            with open(argv[argv.index("--select") + 1]) as fh:
                selj = json.load(fh)
            want = set((x[0], tuple(tuple(r) for r in x[1])) for x in selj)
            combos = [rs for rs in combos if (si, tuple(tuple(r) for r in rs)) in want]
        for rs in combos:
            for sg in itertools.product((1, -1), repeat=N):
                if "--fdomain" in argv and N >= 2:
                    pref = "m" if moving else ""
                    fl = [fleaves(pref, si, rs[q], sg[q]) for q in range(N)]
                    if any(not f for f in fl):
                        continue            # some single is fully certified: no job needed
                    ib = [list(p) for p in itertools.product(*fl)]
                    jobs.append((level, si, rs, sg, init, depth, max_nodes, ib))
                else:
                    jobs.append((level, si, rs, sg, init, depth, max_nodes))
    summ_path = os.path.join(CERT, f"{level}_summary.json")
    done = {}
    if os.path.exists(summ_path):
        with open(summ_path) as fh:
            for r in json.load(fh):
                done[r["job"]] = r
    todo = [j for j in jobs if job_name(j[0], j[1], j[2], j[3]) not in done]
    if "--same-first" in argv:
        # same-cell multisets first (two T squares in one cell are the decisive pairs)
        todo.sort(key=lambda j: (len(set(map(tuple, j[2]))) > 1, j[1]))
    print(f"{level}: {len(jobs)} jobs, {len(todo)} to do", flush=True)
    batch = 1
    for k, a in enumerate(argv):
        if a == "--batch":
            batch = int(argv[k + 1])
    running = []
    fails = {}

    def collect(j):
        name = job_name(j[0], j[1], j[2], j[3])
        sp = os.path.join(CERT, name + ".summary.json")
        if not os.path.exists(sp):
            return False
        with open(sp) as fh:
            r = json.load(fh)
        os.remove(sp)
        done[r["job"]] = r
        print(r["job"], "boxes", r["boxes"], "leaves", r["farkas_leaves"], "open", len(r["open"]), r["secs"], "s", flush=True)
        return True
    while todo or running:
        while todo and len(running) < procs:
            grp = [todo.pop(0)]
            while todo and len(grp) < batch and todo[0][1] == grp[0][1]:
                grp.append(todo.pop(0))
            arg = "[" + ",".join(job_args_str(j) for j in grp) + "]"
            p = subprocess.Popen([sys.executable, os.path.abspath(__file__), "batch", arg])
            running.append((p, grp))
        time.sleep(0.5)
        still = []
        changed = False
        for p, grp in running:
            if p.poll() is None:
                still.append((p, grp))
                continue
            for j in grp:
                if collect(j):
                    changed = True
                    continue
                name = job_name(j[0], j[1], j[2], j[3])
                fails[name] = fails.get(name, 0) + 1
                print("JOB FAILED", name, p.returncode, "attempt", fails[name], flush=True)
                if fails[name] < 3:
                    todo.append(j)
        if changed:
            with open(summ_path, "w") as fh:
                json.dump(sorted(done.values(), key=lambda r: r["job"]), fh, indent=0)
        running = still


if __name__ == "__main__":
    main()
