"""Parallel driver producing a replayable certificate that R_core (optionally R_core^0) has no data for missing row r.

Usage: /opt/homebrew/bin/python3 bb_run.py R {jb|nojb} OUTDIR [--budget N] [--procs P] [--rounds K]

Domain: Q1 with normal parameter t in [0,1] (all orientations mod 90 deg), centre x in [1/2, V/2] (WLOG by the
mirror x -> V - x, which preserves every atom of R_core and the missing row), y in [1/2, V - 1/2]; Q2 with t in
[0,1], centre in [1/2, V - 1/2]^2 (every square inside [0,V]^2 has its centre there).

Certificate = list of tasks (id, box1, box2, trace).  A trace is the DFS record of bb_pair.node_kill decisions with
the deterministic split rule of bb_pair: one character per node, '.' = split (children pushed in split order,
the child popped first is the LAST pushed), a letter = killed by that test, 'U' = deferred to a later task (listed
in the task's 'children' in DFS order).  Replay: bb_verify.py.  Results are checkpointed to OUTDIR/tasks_*.jsonl.
"""
import json
import os
import sys
import time
import zlib
import base64
from fractions import Fraction as Fr
from multiprocessing import Pool

import bb_pair
from bb_pair import node_kill, split, size, vol
from cpx_exact import V

CODES = {"1S1": "a", "1S2": "b", "1S3": "c", "1S4": "d", "1S5": "e",
         "2S1": "f", "2S2": "g", "2S3": "h", "2S4": "i", "2S5": "j",
         "P1": "k", "P2": "l", "P3": "m", "P3o": "n", "P4": "o"}
MIN_SIZE = Fr(1, 2 ** 16)


def enc_box(b):
    return [str(v) for v in b]


def dec_box(b):
    return tuple(Fr(v) for v in b)


def run_task(args):
    tid, b1, b2, r, jb, budget = args
    if len(bb_pair._single_cache) > 200000:
        bb_pair._single_cache.clear()
    stack = [(b1, b2)]
    trace = []
    children = []
    nodes = 0
    killed_vol = 0.0
    stats = {}
    t0 = time.time()
    while stack:
        n1, n2 = stack.pop()
        nodes += 1
        why = node_kill(n1, n2, r, jb)
        if why:
            trace.append(CODES[why])
            stats[why] = stats.get(why, 0) + 1
            killed_vol += vol(n1) * vol(n2)
            continue
        big1 = size(n1) >= size(n2)
        if nodes > budget or (big1 and size(n1) < MIN_SIZE) or (not big1 and size(n2) < MIN_SIZE):
            trace.append("U")
            children.append((enc_box(n1), enc_box(n2), bool(size(n1) < MIN_SIZE and size(n2) < MIN_SIZE)))
            continue
        trace.append(".")
        if big1:
            for c in split(n1):
                stack.append((c, n2))
        else:
            for c in split(n2):
                stack.append((n1, c))
    tr = base64.b64encode(zlib.compress("".join(trace).encode(), 9)).decode()
    return {"id": tid, "box1": enc_box(b1), "box2": enc_box(b2), "r": r, "jb": jb, "nodes": nodes,
            "trace_z": tr, "children": children, "stats": stats, "killed_vol": killed_vol, "time": time.time() - t0}


def main():
    r = int(sys.argv[1])
    jb = sys.argv[2] == "jb"
    outdir = sys.argv[3]
    arg = lambda k, dflt: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else dflt
    budget = int(arg("--budget", "20000"))
    procs = int(arg("--procs", "8"))
    rounds = int(arg("--rounds", "1000"))
    os.makedirs(outdir, exist_ok=True)
    root1 = (Fr(0), Fr(1), Fr(1, 2), V / 2, Fr(1, 2), V - Fr(1, 2))
    root2 = (Fr(0), Fr(1), Fr(1, 2), V - Fr(1, 2), Fr(1, 2), V - Fr(1, 2))
    tot = vol(root1) * vol(root2)
    # resume: read existing tasks, find pending children
    done = {}
    for fn in sorted(os.listdir(outdir)):
        if fn.startswith("tasks_") and fn.endswith(".jsonl"):
            for line in open(os.path.join(outdir, fn)):
                t = json.loads(line)
                done[t["id"]] = t
    pending = []
    if not done:
        pending = [(0, root1, root2)]
        next_id = 1
    else:
        next_id = max(max(t["child_ids"] + [t["id"]]) for t in done.values()) + 1
        pending = []
        for t in sorted(done.values(), key=lambda z: z["id"]):
            for cid, ch in zip(t["child_ids"], t["children"]):
                if cid not in done:
                    pending.append((cid, dec_box(ch[0]), dec_box(ch[1])))
    rnd = 0
    killed = sum(t["killed_vol"] for t in done.values())
    t_start = time.time()
    while pending and rnd < rounds:
        rnd += 1
        fn = os.path.join(outdir, "tasks_%04d.jsonl" % (len([f for f in os.listdir(outdir) if f.startswith("tasks_")])))
        new_pending = []
        with Pool(procs) as pool, open(fn, "w") as fh:
            args = [(tid, b1, b2, r, jb, budget) for tid, b1, b2 in pending]
            for res in pool.imap_unordered(run_task, args, chunksize=1):
                ids = []
                for ch in res["children"]:
                    ids.append(next_id)
                    new_pending.append((next_id, dec_box(ch[0]), dec_box(ch[1])))
                    next_id += 1
                res["child_ids"] = ids
                fh.write(json.dumps(res) + "\n")
                fh.flush()
                killed += res["killed_vol"]
        pending = new_pending
        print("round %d: tasks run %d, pending %d, killed volume fraction %.6f, elapsed %.0fs" % (
            rnd, len(args), len(pending), killed / tot, time.time() - t_start), flush=True)
    print("DONE" if not pending else "STOPPED with %d pending" % len(pending))


if __name__ == "__main__":
    main()
