"""xa_closure.py -- auditor's own sign-wise pigeonhole closure, computed ONLY from the
auditor's replay results (xa_out/*.jsonl) and the auditor's own structures/cells.

A T square lies in exactly one chosen cell (live x-component with sub-label, live
y-component with sub-label).  A multiset of three cells is excluded when some
sub-multiset S is closed: for every sign vector of S, the job of S (either order) is a
verified complete tiling, or (|S| >= 2) the verified single job of one member with its
sign is complete.  A structure/pattern is excluded when every 3-multiset is excluded.

Compares the result with the producer's claims and with certs/verify.json (data only).
Prints XA_CLOSURE PASS / FAIL and writes xa_closure.json.
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X   # noqa: E402

OUT = os.path.join(HERE, "xa_out")
PROD = os.path.normpath(os.path.join(HERE, "..", "c14-struct-decide", "certs"))


def norm(r):
    r = tuple(r)
    return (r[0], "*", r[1], "*") if len(r) == 2 else r


def load(level):
    p = os.path.join(OUT, level + ".jsonl")
    rs = {}
    if os.path.exists(p):
        for line in open(p):
            r = json.loads(line)
            rs[r["job"]] = r
    return rs


def cells_of(st, moving):
    def labs(comp):
        b = comp[2]
        if moving:
            return [f"e{j}{j}" for j in b] + [f"e{j}{j + 1}" for j in b if j + 1 in b]
        return [str(b[0]), str(b[1]), "B"] if len(b) == 2 else ["*"]
    return [(ix, lx, iy, ly) for ix, cx in enumerate(st.cx) for lx in labs(cx)
            for iy, cy in enumerate(st.cy) for ly in labs(cy)]


def closure(structs, singles, pairs, moving):
    comp1 = {}
    for r in singles.values():
        if "FAIL" in r or not r.get("checked"):
            continue
        comp1[(r["si"], norm(r["region"]), r["sign"])] = r["complete"]
    comp2 = {}
    for r in pairs.values():
        if "FAIL" in r or not r.get("checked") or not r.get("complete"):
            continue
        a, b = norm(r["regions"][0]), norm(r["regions"][1])
        sa, sb = r["signs"]
        comp2[(r["si"], a, b, sa, sb)] = True
        comp2[(r["si"], b, a, sb, sa)] = True
    memo = {}

    def closed(si, S):
        key = (si, S)
        if key in memo:
            return memo[key]
        ok = True
        for sg in itertools.product((1, -1), repeat=len(S)):
            if len(S) == 1:
                if comp1.get((si, S[0], sg[0]), False):
                    continue
                ok = False
                break
            if any(comp1.get((si, S[q], sg[q]), False) for q in range(len(S))):
                continue
            if len(S) == 2 and comp2.get((si, S[0], S[1], sg[0], sg[1]), False):
                continue
            ok = False
            break
        memo[key] = ok
        return ok

    res = []
    for si, st in enumerate(structs):
        cells = cells_of(st, moving)
        # every cell of this structure must have its two single jobs verified (F-domains)
        missing = [(c, g) for c in cells for g in (1, -1) if (si, c, g) not in comp1]
        openms = []
        for ms in itertools.combinations_with_replacement(cells, 3):
            hit = any(closed(si, (c,)) for c in ms) or \
                any(closed(si, tuple(sorted((ms[a], ms[b]), key=str))) or closed(si, (ms[a], ms[b]))
                    for a, b in ((0, 1), (0, 2), (1, 2)))
            if not hit:
                openms.append(ms)
        res.append({"si": si, "ncells": len(cells), "open": len(openms), "open_list": openms, "missing_singles": len(missing),
                    "excluded": len(openms) == 0})
    return res


def main():
    fails = []
    orbs = X.hole_orbits()
    cst = [X.const_struct(list(r)) for r, _ in orbs]
    rc = closure(cst, load("singles"), load("pairs"), False)
    excl = [r["si"] for r in rc if r["excluded"]]
    claimed = [0, 1, 2, 4, 5, 6, 7, 8, 9, 11, 14, 16, 17]
    print("constant: excluded", excl, "pairs covered", sum(orbs[i][1] for i in excl))
    if sorted(excl) != claimed:
        fails.append(("constant closure differs from claim", excl))
    ver = json.load(open(os.path.join(PROD, "verify.json")))
    vopen = [len(c["open_multisets"]) for c in ver["closure"]]
    mine = [r["open"] for r in rc]
    print("constant open counts (auditor)", mine)
    print("constant open counts (producer)", vopen)
    mkeys = X.moving_patterns()
    mst = [X.pattern_struct(k) for k in mkeys]
    rm = closure(mst, load("msingles"), load("mpairs"), True)
    mex = [r["si"] for r in rm if r["excluded"]]
    n1 = sum(1 for i in mex if len(mkeys[i][0]) == 1)
    n2 = sum(1 for i in mex if len(mkeys[i][0]) == 2)
    # patterns excluded by singles alone
    rs = closure(mst, load("msingles"), {}, True)
    ns = sum(1 for r in rs if r["excluded"])
    print("moving: excluded", len(mex), "one-chain", n1, "two-chain", n2, "by singles alone", ns)
    vm = [c["si"] for c in ver.get("closure_moving", []) if not c["open_multisets"]]
    if sorted(vm) != sorted(mex):
        fails.append(("moving closure differs from producer", len(vm), len(mex)))
    if (len(mex), n1, n2, ns) != (95, 25, 70, 54):
        fails.append(("moving counts differ from claim", len(mex), n1, n2, ns))
    json.dump({"constant": rc, "moving_excluded": mex, "moving_counts": [len(mex), n1, n2, ns],
               "moving_open_counts": [r["open"] for r in rm], "fails": fails},
              open(os.path.join(HERE, "xa_closure.json"), "w"), indent=1, default=str)
    print("XA_CLOSURE PASS" if not fails else f"XA_CLOSURE FAIL {fails}")


if __name__ == "__main__":
    main()
