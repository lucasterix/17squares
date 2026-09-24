"""c14x_cont.py (mov-d shard, run 20260923-04; NEW producer-side tool, disclosed).

Checkpointed continuation driver for moving-hole pair/triple jobs of c14x_run.py.
It uses the unchanged producer tiler (c14x_tile.tile with init_boxes) and the unchanged
job naming / F-domain of c14x_run.py.  It adds no evidence of its own: every certificate
it writes is checked by the (unchanged, byte-identical) c14x_verify.py, which re-derives
all rows, checks every Farkas leaf exactly and checks that the leaf boxes of a complete
job tile its F-domain initial boxes by repeated bisection (covers(); no depth bound is
used there).

Why it is sound as a producer step: a job that stopped at its time limit has its open
boxes tagged "T"; each such box is a node of the bisection tree of the job's initial
boxes that was not examined.  Tiling each T box further by bisection (tile(init_boxes=
T boxes)) and appending the new leaves to the old ones gives leaves that still form a
bisection refinement of the original initial boxes.  Boxes tagged "F" (LP-feasible
centre) or untagged (depth limit) are not continued: such a job stays incomplete.

Usage:
  c14x_cont.py run LEVEL SELFILE --procs P --slice SECS --depth D [--rounds R] [--symm]
     LEVEL is mtriples or mpairs.  For every (region multiset, sign) of SELFILE whose
     singles are all incomplete: a fresh job if absent from the summary, else a
     continuation slice if all its open boxes are "T".  Jobs are served in SELFILE order,
     cycling until complete or until R rounds.  The single writer of certs/<LEVEL>_summary.json
     while it runs (do not run c14x_run.py on the same LEVEL concurrently).
     --symm: of each orbit of sign tuples under the permutations of T squares in the same
     cell, only one canonical member is computed (the one with most progress); the others
     are derived from it by c14x_msymm.derive once it is complete (verifier re-checks them).
  c14x_cont.py work JSON   (internal: one slice of one job)
"""
import gzip
import itertools
import json
import os
import subprocess
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R          # noqa: E402
import c14x_tile as TT        # noqa: E402

CERT = os.path.join(HERE, "certs")


def cnt(t):
    if "f" in t or "e" in t:
        return 1
    if "z" in t:
        return cnt(t["lo"]) + cnt(t["hi"])
    return sum(cnt(c) for c in t["c"].values())


def work(spec):
    level, si, regions, signs, depth, secs, prev = spec
    regions = [tuple(r) for r in regions]
    st = TT.load_patterns()[si]
    TT.ABORT_FEASIBLE = len(regions) >= 2
    TT.COUPLED = ("cpairs" in level) or ("ctriples" in level)
    TT.DEADLINE = time.time() + secs
    name = R.job_name(level, si, regions, signs)
    path = os.path.join(CERT, name + ".jsonl.gz")
    if prev is None:
        fl = [R.fleaves("m", si, regions[q], signs[q]) for q in range(len(regions))]
        ib = [list(p) for p in itertools.product(*fl)]
        start = ib
        old = []
        base = {"job": name, "si": si, "regions": [list(r) for r in regions], "signs": list(signs),
                "init": {"mpairs": 4, "mtriples": 2}[level], "depth": depth, "boxes": 0, "farkas_leaves": 0,
                "open": [], "secs": 0.0, "init_boxes": ib}
    else:
        base = prev
        assert all(isinstance(o[-1], str) and o[-1] == "T" for o in prev["open"]), "non-T open boxes"
        start = [o[:-1] for o in prev["open"]]
        with gzip.open(path, "rt") as fh:
            old = [ln for ln in fh]
        assert len(old) == prev["boxes"], ("certificate file and summary disagree", len(old), prev["boxes"])
    t0 = time.time()
    certs, opens = TT.tile(st, regions, list(signs), depth=depth, max_nodes=20000, init_boxes=start)
    tmp = path + ".tmp"
    nleaf = 0
    with gzip.open(tmp, "wt") as fh:
        for ln in old:
            fh.write(ln)
        for box, tree in certs:
            nleaf += cnt(tree)
            fh.write(json.dumps({"box": box, "tree": tree}, separators=(",", ":")) + "\n")
    out = dict(base)
    out["boxes"] = base["boxes"] + len(certs)
    out["farkas_leaves"] = base["farkas_leaves"] + nleaf
    out["open"] = opens
    out["secs"] = round(base["secs"] + time.time() - t0, 1)
    out["cont_slices"] = base.get("cont_slices", []) + [{"start_boxes": len(start), "new_boxes": len(certs),
                                                          "depth": depth, "secs": round(time.time() - t0, 1)}]
    with open(os.path.join(CERT, name + ".cont.json"), "w") as fh:
        json.dump(out, fh)


def main():
    if sys.argv[1] == "work":
        work(json.loads(sys.argv[2]))
        return
    level, self_ = sys.argv[2], sys.argv[3]
    a = sys.argv[4:]
    procs = int(a[a.index("--procs") + 1]) if "--procs" in a else 1
    secs = float(a[a.index("--slice") + 1]) if "--slice" in a else 1800.0
    depth = int(a[a.index("--depth") + 1]) if "--depth" in a else 12
    rounds = int(a[a.index("--rounds") + 1]) if "--rounds" in a else 99
    sel = json.load(open(os.path.join(HERE, self_)))
    N = {"mpairs": 2, "mtriples": 3}[level]
    summ_path = os.path.join(CERT, f"{level}_summary.json")
    done = {}
    if os.path.exists(summ_path):
        for r in json.load(open(summ_path)):
            done[r["job"]] = r
    symm = "--symm" in a
    todo = []
    derive_of = {}          # canonical job -> [(perm, image job tuple)]
    for si, rs in sel:
        rs = tuple(tuple(r) for r in rs)
        perms = [p for p in itertools.permutations(range(N)) if all(rs[p[i]] == rs[i] for i in range(N))]
        seen = set()
        for sg in itertools.product((1, -1), repeat=N):
            fl = [R.fleaves("m", si, rs[q], sg[q]) for q in range(N)]
            if any(not f for f in fl):
                continue
            if not symm:
                todo.append((si, rs, sg))
                continue
            if sg in seen:
                continue
            orbit = []
            for p in perms:
                img = [None] * N
                for i in range(N):
                    img[p[i]] = sg[i]
                img = tuple(img)
                if img not in [o for _, o in orbit]:
                    orbit.append((p, img))
            seen.update(o for _, o in orbit)

            def rank(o):
                r = done.get(R.job_name(level, si, rs, o))
                if r is None:
                    return (2, 0)
                return (0, 0) if not r["open"] else (1, len(r["open"]))
            canon = min((o for _, o in orbit), key=rank)
            todo.append((si, rs, canon))
            # perms from the canonical sign tuple to each other member
            lst = []
            for o in sorted(set(o for _, o in orbit) - {canon}):
                for p in perms:
                    img = [None] * N
                    for i in range(N):
                        img[p[i]] = canon[i]
                    if tuple(img) == o:
                        lst.append((list(p), (si, rs, o)))
                        break
            derive_of[(si, rs, canon)] = lst
    print("symmetry-derived members:", sum(len(v) for v in derive_of.values()), flush=True)

    def write_summary():
        with open(summ_path + ".tmp", "w") as fh:
            json.dump(sorted(done.values(), key=lambda x: x["job"]), fh, indent=0)
        os.replace(summ_path + ".tmp", summ_path)

    def derive_members(j):
        import c14x_msymm as MS
        src = done[R.job_name(level, *j)]
        for p, o in derive_of.get(j, []):
            nm = R.job_name(level, *o)
            if nm in done and not done[nm]["open"]:
                continue
            if nm in done:          # an old incomplete record of the member: superseded
                del done[nm]
                op = os.path.join(CERT, nm + ".jsonl.gz")
                if os.path.exists(op):
                    os.replace(op, os.path.join(HERE, "superseded", nm + ".jsonl.gz"))
            r = MS.derive(CERT, src, p)
            assert r["job"] == nm
            done[nm] = r
            write_summary()
            print("DERIVED", nm, "from", src["job"], "perm", p, "boxes", r["boxes"], flush=True)
    os.makedirs(os.path.join(HERE, "superseded"), exist_ok=True)
    for j in todo:
        r = done.get(R.job_name(level, *j))
        if r is not None and not r["open"]:
            derive_members(j)
    tries = {}
    queue = list(todo)
    running = []
    print(f"cont {level}: {len(todo)} jobs", flush=True)

    def status(j):
        nm = R.job_name(level, *j)
        r = done.get(nm)
        if r is None:
            return "fresh", None
        if not r["open"]:
            return "complete", r
        if all(isinstance(o[-1], str) and o[-1] == "T" for o in r["open"]):
            return "cont", r
        return "stuck", r
    while queue or running:
        while queue and len(running) < procs:
            j = queue.pop(0)
            s, r = status(j)
            if s in ("complete", "stuck"):
                if s == "stuck":
                    print("STUCK", R.job_name(level, *j), len(r["open"]), flush=True)
                continue
            nm = R.job_name(level, *j)
            tries[nm] = tries.get(nm, 0) + 1
            if tries[nm] > rounds:
                print("ROUNDS EXHAUSTED", nm, flush=True)
                continue
            spec = [level, j[0], [list(x) for x in j[1]], list(j[2]), depth, secs, r]
            p = subprocess.Popen([sys.executable, os.path.abspath(__file__), "work", json.dumps(spec)])
            running.append((p, j))
        time.sleep(1)
        still = []
        for p, j in running:
            if p.poll() is None:
                still.append((p, j))
                continue
            nm = R.job_name(level, *j)
            cp = os.path.join(CERT, nm + ".cont.json")
            if p.returncode != 0 or not os.path.exists(cp):
                print("SLICE FAILED", nm, p.returncode, flush=True)
                continue
            r = json.load(open(cp))
            os.replace(os.path.join(CERT, nm + ".jsonl.gz.tmp"), os.path.join(CERT, nm + ".jsonl.gz"))
            done[nm] = r
            write_summary()
            os.remove(cp)
            print(nm, "boxes", r["boxes"], "leaves", r["farkas_leaves"], "open", len(r["open"]),
                  r["secs"], "s", "slices", len(r.get("cont_slices", [])), flush=True)
            if not r["open"]:
                derive_members(j)
            if r["open"]:
                # re-queue behind the other jobs of the same multiset, before later multisets
                k = 0
                while k < len(queue) and queue[k][1] == j[1]:
                    k += 1
                queue.insert(k, j)
        running = still
    print("CONT DONE", flush=True)


if __name__ == "__main__":
    main()
