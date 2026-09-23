"""xc_cert2_structure.py -- own structural check of the Route III certificate files (core-plus-x/cert2).

Own code; no geometry (the kill tests are NOT re-proved here -- that remains the adversary's xverify.py).
For r = 1 and r = 0:
  (a) task ids unique; task 0 exists and has the root boxes (1,0,...,0), (2,0,...,0);
  (b) every trace (base64+zlib) uses only the alphabet {'.', 'K', 'U'} and is a complete preorder binary
      split tree: '.' = split into two children, 'K' = killed leaf, 'U' = unresolved leaf handed to a child task;
  (c) the number of 'U' leaves of a task equals len(child_ids) and len(children); every child id exists and
      has exactly one parent; every non-root task has a parent (so the task forest is one tree rooted at 0);
  (d) the per-task number of 'K' equals the adversary's per-task re-proved kill count
      (xaudit-core-plus-x/out/xreplay_r*.jsonl), whose records are all clean (nfails = repairs = 0, complete);
  (e) totals equal 3,206,184 (r = 1) and 16,750,399 (r = 0).
Expected final line: XC-CERT2 STRUCTURE PASS
"""
import base64, json, os, zlib, sys

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAD = []


def fail(m):
    BAD.append(m)
    print("FAIL", m)


def complete_tree(tr):
    """preorder: '.' internal (two subtrees), 'K'/'U' leaves.  Returns True iff the string is exactly one tree."""
    need = 1
    for ch in tr:
        if need == 0:
            return False
        if ch == ".":
            need += 1
        elif ch in "KU":
            need -= 1
        else:
            return False
    return need == 0


out = {}
for r, total in ((1, 3206184), (0, 16750399)):
    cdir = os.path.join(RUN, "core-plus-x", "cert2", "r%d_jb" % r)
    tasks = {}
    for fn in sorted(os.listdir(cdir)):
        if fn.startswith("tasks_"):
            for line in open(os.path.join(cdir, fn)):
                if line.strip():
                    t = json.loads(line)
                    if t["id"] in tasks:
                        fail("dup id")
                    tasks[t["id"]] = t
    adv = {}
    for line in open(os.path.join(RUN, "xaudit-core-plus-x", "out", "xreplay_r%d.jsonl" % r)):
        o = json.loads(line)
        adv[o["id"]] = o
    if 0 not in tasks or tasks[0]["box1"] != [1, 0, 0, 0, 0, 0, 0] or tasks[0]["box2"] != [2, 0, 0, 0, 0, 0, 0]:
        fail("root task r=%d" % r)
    parents = {}
    nK = 0
    bad_tree = 0
    mism = 0
    for i, t in tasks.items():
        if t["r"] != r or t["jb"] is not True:
            fail("task %s wrong r/jb" % i)
        tr = zlib.decompress(base64.b64decode(t["trace_z"])).decode()
        if not complete_tree(tr):
            bad_tree += 1
        u = tr.count("U")
        k = tr.count("K")
        nK += k
        ch = t.get("child_ids", [])
        if u != len(ch) or u != len(t.get("children", [])):
            fail("r=%d task %s: %d U vs %d child ids" % (r, i, u, len(ch)))
        for c in ch:
            if c in parents:
                fail("r=%d child %s has two parents" % (r, c))
            parents[c] = i
            if c not in tasks:
                fail("r=%d missing child %s" % (r, c))
        a = adv.get(i)
        if a is None or a["kills"] != k:
            mism += 1
        elif a["nfails"] or a["repairs"] or not a["complete"]:
            fail("adversary record not clean %s" % i)
    orphans = [i for i in tasks if i != 0 and i not in parents]
    if orphans:
        fail("r=%d orphans %s" % (r, orphans[:5]))
    if bad_tree:
        fail("r=%d %d malformed traces" % (r, bad_tree))
    if mism:
        fail("r=%d %d kill-count mismatches" % (r, mism))
    if set(tasks) != set(adv):
        fail("r=%d id sets differ" % r)
    if nK != total:
        fail("r=%d total %d != %d" % (r, nK, total))
    out["r%d" % r] = {"tasks": len(tasks), "K": nK, "adversary_kills": sum(a["kills"] for a in adv.values()),
                      "orphans": len(orphans), "malformed": bad_tree, "mismatches": mism}
    print(r, out["r%d" % r])
json.dump(out, open(os.path.join(RUN, "xaudit-closure-writeup", "out", "xc_cert2_structure.json"), "w"), indent=1)
print("XC-CERT2 STRUCTURE PASS" if not BAD else "XC-CERT2 STRUCTURE FAIL (%d)" % len(BAD))
