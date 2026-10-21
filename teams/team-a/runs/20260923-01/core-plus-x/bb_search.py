"""Float-steered DFS search producing a replayable trace (discovery; the certificate is bb_verify.py's exact replay).

Usage: /opt/homebrew/bin/python3 bb_search.py R {jb|nojb} OUTDIR [--budget N] [--procs P] [--alarm SEC]
Tasks: (id, box1, box2) with integer boxes (bb_boxes.py).  Trace alphabet: '.' split (children pushed in split
order; the second child is popped first), kill letters (see CODES), 'U' deferred to a child task.
Pair-node split rule: split box1 if size(box1) >= size(box2) else box2 (exact sizes from bb_boxes).
Checkpoints: OUTDIR/tasks_NNNN.jsonl; resumable.
"""
import base64, json, os, signal, sys, time, zlib
from multiprocessing import Pool
import bb_fast
import bb_boxes
from bb_boxes import fl, split, size, vol, ROOT1, ROOT2

CODES = {"1S1": "a", "1S2": "b", "1S3": "c", "1S4": "d", "1S5": "e",
         "2S1": "f", "2S2": "g", "2S3": "h", "2S4": "i", "2S5": "j",
         "P1": "k", "P2": "l", "P3": "m", "P3o": "n", "P4": "o"}
MAXK = 40


def fl_cached(box, cache={}):
    v = cache.get(box)
    if v is None:
        if len(cache) > 400000:
            cache.clear()
        v = fl(box)
        cache[box] = v
    return v


def run_task(args):
    tid, b1, b2, r, jb, budget, dom = args
    bb_boxes.set_domain(dom)
    stack = [(b1, b2)]
    trace = []
    children = []
    nodes = 0
    kv = 0.0
    stats = {}
    t0 = time.time()
    while stack:
        n1, n2 = stack.pop()
        nodes += 1
        why = bb_fast.node_kill(fl_cached(n1), fl_cached(n2), r, jb)
        if why:
            trace.append(CODES[why])
            stats[why] = stats.get(why, 0) + 1
            kv += vol(n1) * vol(n2)
            continue
        s1, s2 = size(n1), size(n2)
        big1 = s1 >= s2
        deep = max(n1[1], n1[3], n1[5], n2[1], n2[3], n2[5]) >= MAXK
        if nodes > budget or deep:
            trace.append("U")
            children.append((n1, n2, deep))
            continue
        trace.append(".")
        if big1:
            for c in split(n1):
                stack.append((c, n2))
        else:
            for c in split(n2):
                stack.append((n1, c))
    tr = base64.b64encode(zlib.compress("".join(trace).encode(), 9)).decode()
    return {"id": tid, "box1": b1, "box2": b2, "r": r, "jb": jb, "nodes": nodes, "trace_z": tr,
            "children": children, "stats": stats, "killed_vol": kv, "time": time.time() - t0}


def main():
    r = int(sys.argv[1]); jb = sys.argv[2] == "jb"; outdir = sys.argv[3]
    arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    budget = int(arg("--budget", "50000")); procs = int(arg("--procs", "8"))
    stop_at = time.time() + float(arg("--alarm", "1100"))
    os.makedirs(outdir, exist_ok=True)
    dpath = os.path.join(outdir, "domain.json")
    if "--t1" in sys.argv or "--t2" in sys.argv:
        dom = {}
        if "--t1" in sys.argv:
            dom["t1"] = arg("--t1", "").split(",")
        if "--t2" in sys.argv:
            dom["t2"] = arg("--t2", "").split(",")
        if os.path.exists(dpath):
            assert json.load(open(dpath)) == dom, "domain differs from the stored one"
        json.dump(dom, open(dpath, "w"))
    dom = json.load(open(dpath)) if os.path.exists(dpath) else {}
    bb_boxes.set_domain(dom)
    tot = vol(ROOT1) * vol(ROOT2)
    done = {}
    for fn in sorted(os.listdir(outdir)):
        if fn.startswith("tasks_"):
            for line in open(os.path.join(outdir, fn)):
                t = json.loads(line)
                done[t["id"]] = t
    if not done:
        pending = [(0, ROOT1, ROOT2)]
        next_id = 1
    else:
        next_id = max(max(t["child_ids"] + [t["id"]]) for t in done.values()) + 1
        pending = [(cid, tuple(ch[0]), tuple(ch[1])) for t in done.values()
                   for cid, ch in zip(t["child_ids"], t["children"]) if cid not in done]
    killed = sum(t["killed_vol"] for t in done.values())
    deep_total = sum(1 for t in done.values() for ch in t["children"] if ch[2])
    t_start = time.time()
    rnd = 0
    while pending and time.time() < stop_at:
        rnd += 1
        nfile = len([f for f in os.listdir(outdir) if f.startswith("tasks_")])
        fn = os.path.join(outdir, "tasks_%04d.jsonl" % nfile)
        new_pending = []
        with Pool(procs) as pool, open(fn, "w") as fh:
            args = [(tid, b1, b2, r, jb, budget, dom) for tid, b1, b2 in pending]
            it = pool.imap_unordered(run_task, args, chunksize=1)
            for res in it:
                ids = []
                for ch in res["children"]:
                    ids.append(next_id)
                    if ch[2]:
                        deep_total += 1
                    new_pending.append((next_id, tuple(ch[0]), tuple(ch[1])))
                    next_id += 1
                res["child_ids"] = ids
                fh.write(json.dumps(res) + "\n"); fh.flush()
                killed += res["killed_vol"]
                if time.time() > stop_at:
                    pool.terminate()
                    break
        pending = new_pending
        print("round %d: tasks %d, pending %d, killed vol frac %.6f, deep leaves %d, elapsed %.0fs" % (
            rnd, len(args), len(pending), killed / tot, deep_total, time.time() - t_start), flush=True)
    print("DONE" if not pending else "PAUSED with %d pending (resume by re-running)" % len(pending))


if __name__ == "__main__":
    main()
