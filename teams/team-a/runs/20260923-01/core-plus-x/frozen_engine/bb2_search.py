"""Float-steered DFS over pair boxes with engine bb2 (discovery; certificate = exact replay by bb2_verify.py).
Usage: /opt/homebrew/bin/python3 bb2_search.py R {jb|nojb} OUTDIR [--t1 lo,hi] [--t2 lo,hi] [--budget N]
       [--procs P] [--alarm SEC]
Trace alphabet: '.' split (split box1 if size1 >= size2 else box2; children pushed in bb2.split order, the second
child is popped first), 'K' killed (the exact verifier re-proves the kill), 'U' deferred to a child task."""
import base64, json, os, sys, time, zlib
from multiprocessing import Pool
import bb2

MAXK = 44


def run_task(args):
    tid, b1, b2, r, jb, budget, dom = args
    if not bb2.ROOTS or dom != getattr(bb2, "_DOM", None):
        bb2.set_roots(dom)
        bb2._DOM = dom
    stack = [(b1, b2)]
    trace, children, stats = [], [], {}
    nodes, kv = 0, 0.0
    t0 = time.time()
    while stack:
        n1, n2 = stack.pop()
        nodes += 1
        why = bb2.node_kill(n1, n2, r, jb, bb2.FL)
        if why:
            trace.append("K")
            stats[why] = stats.get(why, 0) + 1
            kv += bb2.vol(n1) * bb2.vol(n2)
            continue
        big1 = bb2.size(n1) >= bb2.size(n2)
        deep = max(n1[1], n1[3], n1[5], n2[1], n2[3], n2[5]) >= MAXK
        if nodes > budget or deep:
            trace.append("U")
            children.append((n1, n2, deep))
            continue
        trace.append(".")
        if big1:
            for c in bb2.split(n1):
                stack.append((c, n2))
        else:
            for c in bb2.split(n2):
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
    dom = {}
    if "--t1" in sys.argv:
        dom["t1"] = arg("--t1", "").split(",")
    if "--t2" in sys.argv:
        dom["t2"] = arg("--t2", "").split(",")
    dom["r"], dom["jb"] = r, jb
    if os.path.exists(dpath):
        assert json.load(open(dpath)) == dom, "domain differs from the stored one"
    json.dump(dom, open(dpath, "w"))
    bb2.set_roots(dom)
    tot = bb2.vol(bb2.ROOT1) * bb2.vol(bb2.ROOT2)
    done = {}
    for fn in sorted(os.listdir(outdir)):
        if fn.startswith("tasks_"):
            for line in open(os.path.join(outdir, fn)):
                try:
                    t = json.loads(line)
                except ValueError:
                    continue
                done[t["id"]] = t
    if not done:
        pending, next_id = [(0, bb2.ROOT1, bb2.ROOT2)], 1
    else:
        next_id = max(max(t["child_ids"] + [t["id"]]) for t in done.values()) + 1
        pending = [(cid, tuple(ch[0]), tuple(ch[1])) for t in done.values()
                   for cid, ch in zip(t["child_ids"], t["children"]) if cid not in done]
    killed = sum(t["killed_vol"] for t in done.values())
    nodes = sum(t["nodes"] for t in done.values())
    t_start = time.time()
    rnd = 0
    while pending and time.time() < stop_at:
        rnd += 1
        nfile = len([f for f in os.listdir(outdir) if f.startswith("tasks_")])
        fn = os.path.join(outdir, "tasks_%04d.jsonl" % nfile)
        new_pending = []
        pending.sort(key=lambda z: z[0])
        with Pool(procs) as pool, open(fn, "w") as fh:
            args = [(tid, b1, b2, r, jb, budget, dom) for tid, b1, b2 in pending]
            done_ids = set()
            for res in pool.imap_unordered(run_task, args, chunksize=1):
                ids = []
                for ch in res["children"]:
                    ids.append(next_id)
                    new_pending.append((next_id, tuple(ch[0]), tuple(ch[1])))
                    next_id += 1
                res["child_ids"] = ids
                fh.write(json.dumps(res) + "\n"); fh.flush()
                done_ids.add(res["id"])
                killed += res["killed_vol"]; nodes += res["nodes"]
                if time.time() > stop_at:
                    pool.terminate()
                    break
        pending = new_pending + [(tid, b1, b2) for tid, b1, b2 in pending if tid not in done_ids]
        print("round %d: pending %d, killed vol frac %.6f, nodes %d, elapsed %.0fs" % (
            rnd, len(pending), killed / tot, nodes, time.time() - t_start), flush=True)
    print("DONE" if not pending else "PAUSED with %d pending (resume by re-running)" % len(pending))


if __name__ == "__main__":
    main()
