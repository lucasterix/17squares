"""EXACT verifier for bb2_search.py certificates (fractions.Fraction only; never run with python -O).

Usage: /opt/homebrew/bin/python3 bb2_verify.py CERTDIR [--procs P] [--out OUT.json] [--sample K] [--alarm SEC]
(full runs checkpoint to CERTDIR/verify_progress.jsonl, or CERTDIR/<--ckpt NAME>, and resume; re-run until the
final summary is printed; use a new --ckpt name for a fresh independent replay)

Replays every task's trace from its integer boxes with bb2.split / bb2.size (the same deterministic rule):
'.' = split (children pushed in order; the second is popped first), 'U' = must equal the next listed child task,
'K' = a leaf whose infeasibility is re-proved here by bb2.node_kill in EXACT mode.  If the exact test does not
kill a leaf that the float search killed, the verifier itself splits that leaf (same rule) and requires every
descendant, down to 14 further levels, to be killed exactly (an exact sub-tiling; counted as 'repairs').
Completeness: task 0 is (ROOT1, ROOT2) of the stored domain; every task except 0 is the child of exactly one
'U'; every 'U' has its task.  --sample K verifies only every K-th task (a partial check, reported as such).
"""
import base64
import json
import os
import sys
import time
import zlib
from multiprocessing import Pool

import bb2

EX = bb2.EX


def exact_subtile(n1, n2, r, jb, depth):
    if bb2.node_kill(n1, n2, r, jb, EX):
        return True, 1
    if depth <= 0:
        return False, 0
    tot = 0
    if bb2.size(n1) >= bb2.size(n2):
        kids = [(c, n2) for c in bb2.split(n1)]
    else:
        kids = [(n1, c) for c in bb2.split(n2)]
    for a, b in kids:
        ok, k = exact_subtile(a, b, r, jb, depth - 1)
        tot += k
        if not ok:
            return False, tot
    return True, tot


def verify_task(arg):
    t, dom = arg
    if getattr(bb2, "_DOM", None) != dom:
        bb2.set_roots(dom)
        bb2._DOM = dom
    r, jb = t["r"], t["jb"]
    trace = zlib.decompress(base64.b64decode(t["trace_z"])).decode()
    stack = [(tuple(t["box1"]), tuple(t["box2"]))]
    pos = ch = kills = repairs = 0
    fails = []
    t0 = time.time()
    while stack:
        n1, n2 = stack.pop()
        if pos >= len(trace):
            fails.append(("trace too short", n1, n2))
            break
        c = trace[pos]
        pos += 1
        if c == ".":
            if bb2.size(n1) >= bb2.size(n2):
                for cc in bb2.split(n1):
                    stack.append((cc, n2))
            else:
                for cc in bb2.split(n2):
                    stack.append((n1, cc))
        elif c == "U":
            want = t["children"][ch] if ch < len(t["children"]) else None
            if want is None or (tuple(want[0]), tuple(want[1])) != (n1, n2):
                fails.append(("U mismatch", n1, n2))
            ch += 1
        elif c == "K":
            kills += 1
            if not bb2.node_kill(n1, n2, r, jb, EX):
                ok, k = exact_subtile(n1, n2, r, jb, 14)
                if ok:
                    repairs += 1
                else:
                    fails.append(("kill not reproduced", n1, n2))
        else:
            fails.append(("bad symbol", c))
    complete = (pos == len(trace)) and (ch == len(t["children"])) and not stack
    return {"id": t["id"], "kills": kills, "repairs": repairs, "fails": [str(f)[:300] for f in fails[:3]],
            "nfails": len(fails), "complete_trace": complete, "children": t["child_ids"], "time": time.time() - t0}


def main():
    cdir = sys.argv[1]
    arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    procs = int(arg("--procs", "8"))
    sample = int(arg("--sample", "1"))
    dom = json.load(open(os.path.join(cdir, "domain.json")))
    bb2.set_roots(dom)
    bb2._DOM = dom
    tasks = {}
    for fn in sorted(os.listdir(cdir)):
        if fn.startswith("tasks_"):
            for line in open(os.path.join(cdir, fn)):
                try:
                    t = json.loads(line)
                except ValueError:
                    continue
                tasks[t["id"]] = t
    assert 0 in tasks and tuple(tasks[0]["box1"]) == bb2.ROOT1 and tuple(tasks[0]["box2"]) == bb2.ROOT2
    r, jb = dom["r"], dom["jb"]
    assert all(t["r"] == r and t["jb"] == jb for t in tasks.values())
    todo = [(t, dom) for i, t in sorted(tasks.items()) if i % sample == 0]
    res = {}
    t0 = time.time()
    # checkpoint (full runs only): per-task results keyed by id and a hash of the task record
    import hashlib
    ck = os.path.join(cdir, arg("--ckpt", "verify_progress.jsonl")) if sample == 1 else None
    hsh = lambda t: hashlib.sha256(json.dumps(t, sort_keys=True).encode()).hexdigest()
    if ck and os.path.exists(ck):
        for line in open(ck):
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if o["id"] in tasks and o.get("hash") == hsh(tasks[o["id"]]):
                res[o["id"]] = o
    todo = [(t, dom) for t, dom in todo if t["id"] not in res]
    stop_at = time.time() + float(arg("--alarm", "1e9"))
    fh = open(ck, "a") if ck else None
    with Pool(procs) as pool:
        for k, out in enumerate(pool.imap_unordered(verify_task, todo, chunksize=1)):
            out["hash"] = hsh(tasks[out["id"]])
            res[out["id"]] = out
            if fh:
                fh.write(json.dumps(out) + "\n")
                fh.flush()
            if (k + 1) % 200 == 0:
                print("  verified %d/%d tasks, %.0fs" % (k + 1, len(todo), time.time() - t0), flush=True)
            if time.time() > stop_at:
                pool.terminate()
                break
    if fh:
        fh.close()
    if len(res) < len([1 for i in tasks if i % sample == 0]):
        print("PAUSED: %d of %d tasks verified; re-run to continue" % (len(res), len(tasks)))
        return
    child_ids = [c for t in tasks.values() for c in t["child_ids"]]
    missing = [c for c in child_ids if c not in tasks]
    tree_ok = sorted(child_ids) == sorted(i for i in tasks if i != 0) and len(set(child_ids)) == len(child_ids)
    nfails = sum(o["nfails"] for o in res.values())
    bad = [o["id"] for o in res.values() if not o["complete_trace"]]
    summary = {"domain": dom, "tasks": len(tasks), "tasks_verified": len(res), "sample_step": sample,
               "exact_kills": sum(o["kills"] for o in res.values()),
               "repairs": sum(o["repairs"] for o in res.values()), "failures": nfails,
               "failure_examples": [f for o in res.values() for f in o["fails"]][:5],
               "incomplete_traces": bad[:10], "missing_children": len(missing), "tree_ok": tree_ok,
               "seconds": round(time.time() - t0)}
    full = sample == 1
    summary["CERTIFIED"] = bool(full and nfails == 0 and not bad and not missing and tree_ok)
    print(json.dumps(summary))
    if "--out" in sys.argv:
        json.dump(summary, open(arg("--out", ""), "w"), indent=1)
    if summary["CERTIFIED"]:
        print("CERTIFICATE VALID: no R_core data (engine bb2 relaxation, see CORE_PLUS.md) for missing row %d%s on "
              "the stored domain" % (r, "" if jb else " without JB"))
    else:
        print("NOT (YET) A CERTIFICATE: %s" % ("partial sample" if not full else "incomplete or failing"))


if __name__ == "__main__":
    main()
