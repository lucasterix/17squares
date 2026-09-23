"""xa_mutate.py -- sensitivity (mutation) tests of the auditor's checker, and row-family
usage statistics over all certificates used by the claims.

Part A (mutations; each must be REJECTED by xa_lib.check_tree / the tiling checks):
  M1 drop one option of a disjunction node          M2 use a row of a sibling option
  M3 scale one multiplier by 10^4                    M4 flip the orientation sign
  M5 widen the tilt box to the full domain           M6 swap the (low, high) poke normals
  M7 wrong sub-label on a B3 component               M8 drop one leaf box of a pair job
Part B (usage): for every complete job used by the closure, count leaves by the row
  families they use (tc / tt / pk / empty) and spatial splits.
Prints XA_MUTATE PASS when every mutation class is detected.
"""
import copy
import gzip
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X   # noqa: E402
import xa_replay as R   # noqa: E402

PROD = R.PROD


def recs(job, n=None):
    out = []
    with gzip.open(os.path.join(PROD, job + ".jsonl.gz"), "rt") as fh:
        for line in fh:
            out.append(json.loads(line))
            if n and len(out) >= n:
                break
    return out


def passes(st, regions, rec, signs, box=None):
    inst = X.Inst(st, regions, box or rec["box"], signs)
    try:
        X.check_tree(inst, rec["tree"], frozenset(), {"leaves": 0, "splits": 0, "minmarg": None})
        return True
    except (AssertionError, ZeroDivisionError, KeyError, ValueError):
        return False


def nodes(tree, kind):
    """yield (parent-dict) nodes of a given kind in a tree."""
    stack = [tree]
    while stack:
        t = stack.pop()
        if kind in t:
            yield t
        if "c" in t:
            stack.extend(t["c"].values())
        if "z" in t:
            stack.extend([t["lo"], t["hi"]])


def fam_of(tree, acc):
    if "e" in tree:
        acc["empty"] = acc.get("empty", 0) + 1
        return
    if "f" in tree:
        fams = tuple(sorted(set(n.split(":")[0] for n, _ in tree["f"])))
        acc["+".join(fams)] = acc.get("+".join(fams), 0) + 1
        return
    if "z" in tree:
        acc["_zsplit"] = acc.get("_zsplit", 0) + 1
        fam_of(tree["lo"], acc)
        fam_of(tree["hi"], acc)
        return
    for sub in tree["c"].values():
        fam_of(sub, acc)


def main():
    cst = [X.const_struct(list(r)) for r, _ in X.hole_orbits()]
    summ = {lv: json.load(open(os.path.join(PROD, lv + "_summary.json"))) for lv in ("singles", "pairs")}
    detected = {}
    # choose sample jobs: a single with poke rows, a pair with tt rows and splits
    pk_single = None
    for js in summ["singles"]:
        if js["boxes"] > 0:
            for r in recs(js["job"], 30):
                if any(n.startswith("pk:") for t in nodes(r["tree"], "f") for n, _ in t["f"]):
                    pk_single = (js, r)
                    break
        if pk_single:
            break
    pr = None
    for js in summ["pairs"]:
        if not js["open"] and js["boxes"] > 0:
            for r in recs(js["job"], 50):
                if any(n.startswith("tt:") for t in nodes(r["tree"], "f") for n, _ in t["f"]):
                    pr = (js, r)
                    break
        if pr:
            break
    samples = [pk_single, pr]
    for js, rec in samples:
        st = cst[js["si"]]
        regs = [tuple(x) for x in js["regions"]]
        sg = js["signs"]
        assert passes(st, regs, rec, sg), "sample does not pass unmutated"
        # M1 drop an option
        m = copy.deepcopy(rec)
        nd = next(nodes(m["tree"], "b"), None)
        if nd is not None:
            k = sorted(nd["c"])[0]
            del nd["c"][k]
            detected.setdefault("M1", []).append(not passes(st, regs, m, sg))
        # M2 row of a sibling option
        m = copy.deepcopy(rec)
        nd = next((t for t in nodes(m["tree"], "b") if all("f" in s for s in t["c"].values())), None)
        if nd is not None:
            ks = sorted(nd["c"])
            a, b = nd["c"][ks[0]], nd["c"][ks[1]]
            # a row that belongs to the SIBLING option of this very disjunction
            brow = next(n for n, _ in b["f"] if n.startswith(nd["b"] + ":"))
            a["f"] = [[brow, a["f"][0][1]]] + a["f"][1:]
            detected.setdefault("M2", []).append(not passes(st, regs, m, sg))
        # M3 scale a multiplier: tested on every Farkas leaf of the record, one at a time
        cnt = 0
        rej = 0
        base = copy.deepcopy(rec)
        for t in list(nodes(base["tree"], "f"))[:40]:
            if len(t["f"]) < 2:
                continue
            old = t["f"][0][1]
            t["f"][0][1] = str(Fr(old) * 10000)
            cnt += 1
            rej += not passes(st, regs, base, sg)
            t["f"][0][1] = old
        if cnt:
            detected.setdefault("M3", []).append(rej > 0)
        # M4 flip signs (a single certificate may legitimately hold for both signs:
        # test a batch of records of the job)
        batch = recs(js["job"], 60)
        detected.setdefault("M4", []).append(any(not passes(st, regs, r, [-g for g in sg]) for r in batch))
        # M5 full-domain box
        full = [[str(X.MMIN), str(X.MMAX)] for _ in rec["box"]]
        detected.setdefault("M5", []).append(not passes(st, regs, rec, sg, box=full))
    # M6: swap poke normals (monkeypatch) on the pk sample job, all records
    js, _ = pk_single
    st = cst[js["si"]]
    regs = [tuple(x) for x in js["regions"]]
    allr = recs(js["job"])
    orig = X.TiltBox.__init__

    def swapped(self, m0, m1, sg):
        orig(self, m0, m1, sg)
        self.sides = {k: (v[1], v[0]) for k, v in self.sides.items()}
    X.TiltBox.__init__ = swapped
    try:
        nrej = sum(1 for r in allr if not passes(st, regs, r, js["signs"]))
    finally:
        X.TiltBox.__init__ = orig
    detected["M6"] = [nrej > 0]
    m6 = {"job": js["job"], "records": len(allr), "rejected_with_swapped_normals": nrej}
    # M7 wrong sub-label: take a single job on a B3 component and relabel it
    m7 = None
    for js in summ["singles"]:
        r0 = js["regions"][0]
        if js["boxes"] > 0 and len(r0) == 4 and (r0[1] not in ("*",) or r0[3] not in ("*",)):
            lab_pos = 1 if r0[1] != "*" else 3
            other = {"B": None}
            st = cst[js["si"]]
            for newlab in {"0", "1", "2", "3", "B"} - {r0[lab_pos]}:
                comp = (st.cx if lab_pos == 1 else st.cy)[r0[lab_pos - 1]]
                if len(comp[2]) != 2 or (newlab != "B" and int(newlab) not in comp[2]):
                    continue
                reg2 = list(r0)
                reg2[lab_pos] = newlab
                allr = recs(js["job"], 200)
                nrej = sum(1 for r in allr if not passes(st, [tuple(reg2)], r, js["signs"]))
                m7 = {"job": js["job"], "relabel": newlab, "records": len(allr), "rejected": nrej}
                break
            if m7:
                break
    detected["M7"] = [bool(m7 and m7["rejected"] > 0)]
    # M8 tiling: drop one leaf from a complete pair job
    js = next(j for j in summ["pairs"] if not j["open"] and j["boxes"] > 3)
    leaves = [R.boxkey(r["box"]) for r in recs(js["job"])]
    targets = sorted(set(R.boxkey(b) for b in js["init_boxes"]))

    def tiles(lv):
        acc = {t: Fr(0) for t in targets}
        for b in lv:
            hit = [t for t in targets if R.inside(b, t)]
            if len(hit) != 1:
                return False
            acc[hit[0]] += R.area(b)
        return R.disjoint_sweep(lv) and all(acc[t] == R.area(t) for t in targets)
    detected["M8"] = [tiles(leaves) and not tiles(leaves[1:])]
    # Part B: usage statistics over complete jobs
    usage = {}
    for lv, mv in (("singles", False), ("pairs", False), ("msingles", True), ("mpairs", True)):
        acc = {}
        for js in json.load(open(os.path.join(PROD, lv + "_summary.json"))):
            if lv.endswith("pairs") and js["open"]:
                continue
            p = os.path.join(PROD, js["job"] + ".jsonl.gz")
            if not os.path.exists(p):
                continue
            with gzip.open(p, "rt") as fh:
                for line in fh:
                    fam_of(json.loads(line)["tree"], acc)
        usage[lv] = acc
    # M4: a certificate may legitimately hold for both orientations (e.g. the pure-tt leaves of
    # pairs_00_0*00-0*00_mm, where every separating option fails for either sign); it is
    # required that SOME sample is sign-sensitive.  All other classes: every sample.
    ok = len(detected) == 8 and all(all(v) for k, v in detected.items() if k != "M4") and any(detected["M4"])
    json.dump({"detected": detected, "M6": m6, "M7": m7, "usage": usage},
              open(os.path.join(HERE, "xa_mutate.json"), "w"), indent=1)
    print("detected:", {k: v for k, v in detected.items()})
    print("M6:", m6, "M7:", m7)
    for lv, acc in usage.items():
        print(lv, dict(sorted(acc.items(), key=lambda kv: -kv[1])))
    print("XA_MUTATE PASS" if ok else "XA_MUTATE FAIL")


if __name__ == "__main__":
    main()
