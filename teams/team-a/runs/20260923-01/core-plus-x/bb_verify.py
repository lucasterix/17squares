"""EXACT verifier of a bb_search.py certificate (fractions.Fraction only; never run with python -O).

Usage: /opt/homebrew/bin/python3 bb_verify.py CERTDIR [--procs P] [--out OUT.json]

For every task the DFS trace is replayed from the task's integer boxes with the split rule of bb_boxes.py:
'.' = split (children pushed in split order, the second is popped first), 'U' = the node must equal the next listed
child task (which must itself be present and verified), a letter = a kill that is re-proved here EXACTLY on the
inner squares of Lemma 7 (CORE_PLUS.md sec. 4):
  a/f S1  f_min(box) >= D - F_LOWER          (SC with f_partner >= sqrt2 - gamma > F_LOWER)
  b/g S2  inner square not inside [0,V]^2     (C0)
  c/h S3  clipped area(inner square, B_i x C_l) > 0 for some l != r      (C4)   [clipping, not SAT]
  d/i S4  box inside the Corollary A1 family (r in {1,2})                (Theorem A)
  e/j S5  capacity of [0,V] minus Phi(inner) < 3   (C1, C2, C5; Phi from slab clipping, not chord formulas)
  k   P1  f_min1 + f_min2 > D                   (SC)
  l   P2  clipped area(inner1, inner2) > 0      (C0)
  m   P3  capacity(Phi1 u Phi2 u JBcol) < 3     (C1, C2, C5, JB)
  n   P3o column chord sum of the inner squares > gamma + 1 somewhere in a column band (JB)
  o   P4  row chord sum > budget somewhere in a row band (JB)
If the named test fails, the full exact node test bb_pair.node_kill is tried (recorded as a 'fallback').
Completeness: the root task (id 0) is (ROOT1, ROOT2); every 'U' must be matched by a verified child task.
"""
import base64
import json
import os
import sys
import zlib
from fractions import Fraction as Fr
from multiprocessing import Pool

import bb_pair
import bb_boxes
from bb_boxes import exact, split, size, ROOT1, ROOT2
from bb_core import (box_inner, f_range, frame, DBIG, F_LOWER, contained)
from cpx_exact import V, GAMMA, S, DD, C, B, clip_area, sup_chord_sum

LETTER = {"a": ("S1", 0), "b": ("S2", 0), "c": ("S3", 0), "d": ("S4", 0), "e": ("S5", 0),
          "f": ("S1", 1), "g": ("S2", 1), "h": ("S3", 1), "i": ("S4", 1), "j": ("S5", 1),
          "k": ("P1", None), "l": ("P2", None), "m": ("P3", None), "n": ("P3o", None), "o": ("P4", None)}


def rect(xi, yi):
    return [(xi[0], yi[0]), (xi[1], yi[0]), (xi[1], yi[1]), (xi[0], yi[1])]


def clip_halfplane(P, axis, val, keep_ge):
    out = []
    n = len(P)
    for j in range(n):
        p, q = P[j], P[(j + 1) % n]
        sp = (p[axis] - val) if keep_ge else (val - p[axis])
        sq = (q[axis] - val) if keep_ge else (val - q[axis])
        if sp >= 0:
            out.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def slab_shadow(K, band_y):
    """proj_x(int K cap (R x band)) for an open band in y: open interval spanned by K clipped to the closed slab."""
    lo, hi = band_y
    ys = [p[1] for p in K.P]
    if not (min(ys) < hi and max(ys) > lo):
        return None
    P = clip_halfplane(clip_halfplane(K.P, 1, lo, True), 1, hi, False)
    xs = [p[0] for p in P]
    return (min(xs), max(xs))


def phi_clip(K, r):
    out = []
    g = slab_shadow(K, C[r])
    if g:
        out.append(g)
    for i in range(4):
        fx = slab_shadow(K, B[i])
        if fx is None:
            continue
        for k in range(4):
            a, b = max(fx[0], C[k][0]), min(fx[1], C[k][1])
            if a < b:
                out.append((a, b))
    return out


def capacity(forb):
    """number of disjoint open s-intervals in [0,V] minus the union of the open intervals forb (independent code:
    sweep over sorted endpoints)."""
    ev = sorted(forb)
    free = []
    cur = Fr(0)
    for a, b in ev:
        if a > cur:
            free.append(a - cur)
        if b > cur:
            cur = b
    if V > cur:
        free.append(V - cur)
    return sum((L // S) for L in free)   # Fraction // Fraction = floor


def fmin(box):
    return f_range(box[0], box[1])[0]


_SC = {}


def check_single(code, box, r):
    key = (code, box, r)
    v = _SC.get(key)
    if v is None:
        if len(_SC) > 300000:
            _SC.clear()
        v = _check_single(code, box, r)
        _SC[key] = v
    return v


def _check_single(code, box, r):
    if code == "S1":
        return fmin(box) >= DBIG - F_LOWER
    K, m = box_inner(box)
    if K is None:
        return False
    if code == "S2":
        return not contained(K)
    if code == "S3":
        return any(clip_area(K.P, rect(B[i], C[l])) > 0 for l in range(4) if l != r for i in range(4))
    if code == "S4":
        if r not in (1, 2):
            return False
        t0, t1, x0, x1, y0, y1 = box
        ya, yb = (y0, y1) if r == 1 else (V - y1, V - y0)
        rho = max(abs(x0 - V / 2), abs(x1 - V / 2), abs(ya - V / 2), abs(yb - V / 2))
        if not rho < (1 - DD) / 2:
            return False
        cg = max(abs(frame(t)[0] - frame(t)[1]) for t in (t0, t1))
        return cg <= DD - 2 * rho
    if code == "S5":
        return capacity(phi_clip(K, r)) < 3
    return False


def check_pair(code, b1, b2, r, jb):
    if code == "P1":
        return fmin(b1) + fmin(b2) > DBIG
    K1, _ = box_inner(b1)
    K2, _ = box_inner(b2)
    if K1 is None or K2 is None:
        return False
    if code == "P2":
        return clip_area(K1.P, K2.P) > 0
    if code in ("P3", "P3o"):
        extra, over = bb_pair.jb_col_forbidden(K1, K2) if jb else ([], False)
        if code == "P3o":
            return jb and over
        return capacity(phi_clip(K1, r) + phi_clip(K2, r) + extra) < 3
    if code == "P4":
        if not jb:
            return False
        return any(sup_chord_sum([K1, K2], 0, C[l][0], C[l][1])[0] > GAMMA + (1 if l == r else 0)
                   for l in range(4))
    return False


def verify_task(arg):
    t, dom = arg
    bb_boxes.set_domain(dom)
    r, jb = t["r"], t["jb"]
    trace = zlib.decompress(base64.b64decode(t["trace_z"])).decode()
    stack = [(tuple(t["box1"]), tuple(t["box2"]))]
    pos = 0
    ch = 0
    fallbacks = 0
    fails = []
    kills = 0
    while stack:
        n1, n2 = stack.pop()
        c = trace[pos]
        pos += 1
        if c == ".":
            if size(n1) >= size(n2):
                for cc in split(n1):
                    stack.append((cc, n2))
            else:
                for cc in split(n2):
                    stack.append((n1, cc))
            continue
        if c == "U":
            want = t["children"][ch]
            if (tuple(want[0]), tuple(want[1])) != (n1, n2):
                fails.append(("U mismatch", pos))
            ch += 1
            continue
        code, which = LETTER[c]
        e1, e2 = exact(n1), exact(n2)
        ok = check_single(code, e1 if which == 0 else e2, r) if which is not None else check_pair(code, e1, e2, r, jb)
        if not ok:
            if bb_pair.node_kill(e1, e2, r, jb):
                fallbacks += 1
                ok = True
        if not ok:
            fails.append((c, n1, n2))
        kills += 1
    complete = (pos == len(trace)) and (ch == len(t["children"]))
    return {"id": t["id"], "kills": kills, "fallbacks": fallbacks, "fails": fails[:5], "nfails": len(fails),
            "complete_trace": complete, "children": t["child_ids"]}


def main():
    cdir = sys.argv[1]
    arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    procs = int(arg("--procs", "8"))
    tasks = {}
    for fn in sorted(os.listdir(cdir)):
        if fn.startswith("tasks_"):
            for line in open(os.path.join(cdir, fn)):
                t = json.loads(line)
                tasks[t["id"]] = t
    dpath = os.path.join(cdir, "domain.json")
    dom = json.load(open(dpath)) if os.path.exists(dpath) else {}
    bb_boxes.set_domain(dom)
    assert 0 in tasks and tuple(tasks[0]["box1"]) == ROOT1 and tuple(tasks[0]["box2"]) == ROOT2
    r = tasks[0]["r"]
    jb = tasks[0]["jb"]
    assert all(t["r"] == r and t["jb"] == jb for t in tasks.values())
    res = {}
    with Pool(procs) as pool:
        for out in pool.imap_unordered(verify_task, [(t, dom) for t in tasks.values()], chunksize=4):
            res[out["id"]] = out
    missing = [c for o in res.values() for c in o["children"] if c not in tasks]
    nfails = sum(o["nfails"] for o in res.values())
    bad_trace = [o["id"] for o in res.values() if not o["complete_trace"]]
    kills = sum(o["kills"] for o in res.values())
    fb = sum(o["fallbacks"] for o in res.values())
    # every task other than the root must be somebody's child (tree structure)
    child_ids = [c for o in res.values() for c in o["children"]]
    tree_ok = sorted(child_ids) == sorted(i for i in tasks if i != 0) and len(set(child_ids)) == len(child_ids)
    summary = {"domain": dom, "r": r, "jb": jb, "tasks": len(tasks), "verified_kills": kills, "fallbacks": fb, "failures": nfails,
               "incomplete_traces": bad_trace[:10], "missing_children": len(missing), "tree_ok": tree_ok,
               "CERTIFIED": nfails == 0 and not bad_trace and not missing and tree_ok}
    print(json.dumps(summary))
    if "--out" in sys.argv:
        json.dump(summary, open(arg("--out", ""), "w"), indent=1)
    print("CERTIFICATE VALID: R_core has no data for missing row %d%s" % (r, "" if jb else " (without JB)")
          if summary["CERTIFIED"] else "CERTIFICATE NOT VALID / INCOMPLETE")


if __name__ == "__main__":
    main()
