"""Independent exact replay of the core-plus-x box certificates with the auditor's own kernel xk.py.

Usage (from this directory):
  /opt/homebrew/bin/python3 xverify.py CERTDIR CKPT.jsonl [--procs P] [--alarm SEC] [--out SUMMARY.json]
CERTDIR is read only (the producer's directory); the checkpoint and summary are written where given (this directory).
Re-run until it prints the final summary (it resumes from CKPT).

Checks, all exact (fractions.Fraction):
  * domain.json is exactly {"r": r, "jb": true} (full orientation/position domain);
  * task 0 starts at the two root boxes;
  * every trace is replayed with the auditor's own split rule (bsplit/bsize in xk.py): '.' split (children pushed in
    order, second popped first), 'U' deferred: the pair must equal the parent's listed child AND the child task's own
    (box1, box2) (the producer's verifier did not check the latter link), 'K' leaf: re-proved by xk.kill;
    a leaf not killed by xk is sub-tiled exactly by xk (depth <= 16) and counted as 'repairs';
  * the trace is consumed exactly, the stack ends empty, every listed child is used;
  * globally: child ids are unique, and {child ids} = {task ids} minus {0}.
"""
import base64
import json
import os
import sys
import time
import zlib
from multiprocessing import Pool

import xk


def subtile(n1, n2, r, jb, depth):
    if xk.kill(n1, n2, r, jb):
        return True, 1
    if depth <= 0:
        return False, 0
    tot = 0
    if xk.bsize(n1) >= xk.bsize(n2):
        kids = [(c, n2) for c in xk.bsplit(n1)]
    else:
        kids = [(n1, c) for c in xk.bsplit(n2)]
    for a, b in kids:
        ok, k = subtile(a, b, r, jb, depth - 1)
        tot += k
        if not ok:
            return False, tot
    return True, tot


def replay(arg):
    t, links = arg
    r, jb = t["r"], t["jb"]
    trace = zlib.decompress(base64.b64decode(t["trace_z"])).decode()
    st = [(tuple(t["box1"]), tuple(t["box2"]))]
    pos = ch = kills = repairs = 0
    reasons = {}
    fails = []
    t0 = time.time()
    while st:
        n1, n2 = st.pop()
        if pos >= len(trace):
            fails.append("trace too short")
            break
        c = trace[pos]
        pos += 1
        if c == ".":
            if xk.bsize(n1) >= xk.bsize(n2):
                for cc in xk.bsplit(n1):
                    st.append((cc, n2))
            else:
                for cc in xk.bsplit(n2):
                    st.append((n1, cc))
        elif c == "U":
            if ch >= len(t["children"]):
                fails.append("U without listed child")
            else:
                want = t["children"][ch]
                if (tuple(want[0]), tuple(want[1])) != (n1, n2):
                    fails.append("U mismatch with listed child")
                lk = links[ch]
                if lk is None or (tuple(lk[0]), tuple(lk[1])) != (n1, n2):
                    fails.append("U mismatch with child task record")
            ch += 1
        elif c == "K":
            kills += 1
            why = xk.kill(n1, n2, r, jb)
            if why:
                reasons[why] = reasons.get(why, 0) + 1
            else:
                ok, k = subtile(n1, n2, r, jb, 16)
                if ok:
                    repairs += 1
                else:
                    fails.append("kill not reproduced: %s %s" % (n1, n2))
        else:
            fails.append("bad symbol %r" % c)
    complete = pos == len(trace) and ch == len(t["children"]) == len(t["child_ids"]) and not st
    return {"id": t["id"], "kills": kills, "repairs": repairs, "reasons": reasons, "fails": fails[:3],
            "nfails": len(fails), "complete": complete, "sec": round(time.time() - t0, 2)}


def main():
    cdir, ck = sys.argv[1], sys.argv[2]
    arg = lambda k, dflt: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else dflt
    procs = int(arg("--procs", "6"))
    stop_at = time.time() + float(arg("--alarm", "1e9"))
    dom = json.load(open(os.path.join(cdir, "domain.json")))
    r = dom["r"]
    assert dom == {"r": r, "jb": True}, "domain is not the full JB domain"
    xk.roots()
    tasks = {}
    for fn in sorted(os.listdir(cdir)):
        if fn.startswith("tasks_"):
            for line in open(os.path.join(cdir, fn)):
                line = line.strip()
                if not line:
                    continue
                t = json.loads(line)
                assert t["id"] not in tasks, "duplicate task id"
                tasks[t["id"]] = t
    assert 0 in tasks
    assert tuple(tasks[0]["box1"]) == (1, 0, 0, 0, 0, 0, 0) and tuple(tasks[0]["box2"]) == (2, 0, 0, 0, 0, 0, 0)
    assert all(t["r"] == r and t["jb"] is True for t in tasks.values())
    child_ids = [c for t in tasks.values() for c in t["child_ids"]]
    tree_ok = len(child_ids) == len(set(child_ids)) and set(child_ids) == set(tasks) - {0}
    done = {}
    if os.path.exists(ck):
        for line in open(ck):
            try:
                o = json.loads(line)
            except ValueError:
                continue
            done[o["id"]] = o
    todo = []
    for i in sorted(tasks):
        if i in done:
            continue
        t = tasks[i]
        links = [((tasks[c]["box1"], tasks[c]["box2"]) if c in tasks else None) for c in t["child_ids"]]
        todo.append((t, links))
    # longest first (by stored node count) for load balance
    todo.sort(key=lambda z: -z[0].get("nodes", 0))
    t0 = time.time()
    with open(ck, "a") as fh, Pool(procs) as pool:
        for k, out in enumerate(pool.imap_unordered(replay, todo, chunksize=1)):
            done[out["id"]] = out
            fh.write(json.dumps(out) + "\n")
            fh.flush()
            if (k + 1) % 500 == 0:
                print("  %d/%d tasks, %.0fs" % (k + 1, len(todo), time.time() - t0), flush=True)
            if time.time() > stop_at:
                pool.terminate()
                break
    if len(done) < len(tasks):
        print("PAUSED: %d of %d tasks replayed" % (len(done), len(tasks)))
        return
    reasons = {}
    for o in done.values():
        for kk, v in o["reasons"].items():
            reasons[kk] = reasons.get(kk, 0) + v
    summ = {"certdir": cdir, "r": r, "tasks": len(tasks), "leaves": sum(o["kills"] for o in done.values()),
            "repairs": sum(o["repairs"] for o in done.values()), "failures": sum(o["nfails"] for o in done.values()),
            "failure_examples": [f for o in done.values() for f in o["fails"]][:5],
            "incomplete": [o["id"] for o in done.values() if not o["complete"]][:10],
            "tree_ok": tree_ok, "reasons": dict(sorted(reasons.items()))}
    summ["VALID"] = bool(summ["failures"] == 0 and not summ["incomplete"] and tree_ok)
    print(json.dumps(summ))
    if "--out" in sys.argv:
        json.dump(summ, open(arg("--out", ""), "w"), indent=1)
    print("XREPLAY VALID: own kernel re-proves every leaf, r=%d" % r if summ["VALID"] else "XREPLAY NOT VALID")


if __name__ == "__main__":
    main()
