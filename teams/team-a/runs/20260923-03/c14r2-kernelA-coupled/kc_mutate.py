"""kc_mutate.py -- mutation tests of my coupled checker on the 8 si-20 cpairs (c14-merge/certs, in memory
only; no certificate file is modified).  Each mutation must be REJECTED (or, for the "load-bearing"
probes, the rejection counts are reported as information).

Must reject (every instance):
  M1 reversed ch row (ch:ax:a:b -> ch:ax:b:a)                  -> kernel refuses unordered boxes
  M2 lc/hc row with its window index changed (mK -> m(K+-1))   -> row not on the path
  M3 tc row pointed at another core                            -> row not on the path
  M4 in a >=2-row leaf, a coupled-tc row that alone does not certify, multiplier x 10^4 -> rejected
  M5 one option of a tc disjunction removed                    -> options incomplete
  M6 a leaf box dropped from a job                             -> tiling incomplete
  M7 kernel variant that offers NO linked rows                 -> every leaf using lc/hc rejected
Informational (load-bearing probes):
  P1 the lc/hc rows deleted from the leaves that use them      -> count of leaves still valid
  P2 the ch rows deleted from the leaves that use them         -> count
  P3 all signs of a job flipped                                -> records rejected / total
  P4 a sub-label changed (x label '1' <-> '2')                 -> records rejected / total
Prints KC_MUTATE PASS/FAIL.
"""
import copy
import gzip
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X          # noqa: E402
import kc_coupled as KC     # noqa: E402

CERTS = os.path.normpath(os.path.join(HERE, "..", "..", "20260923-01", "c14-merge", "certs"))
JOBS = [f"cpairs_20_{c}_{s}" for c in ("0102-0102", "0201-0201") for s in ("pp", "pm", "mp", "mm")]
ST = [X.const_struct(list(r)) for r, _ in X.hole_orbits()]


class NoLinked(KC.CInst):
    def child(self, j, c, side):
        return NoLinked(*self.cbase, splits=self.csplits + ((j, c, side),))

    def covering(self, i, side):
        return None


def ok(inst_cls, st, regions, box, signs, tree):
    try:
        KC.check_tree_c(inst_cls(st, regions, box, signs), tree, frozenset(), KC.new_stats())
        return True
    except (KC.LeafFail, AssertionError):
        return False


def leaves(tree, path=()):
    """yield (node, path) for every Farkas leaf."""
    if "f" in tree:
        yield tree, path
        return
    if "e" in tree:
        return
    if "z" in tree:
        yield from leaves(tree["lo"], path)
        yield from leaves(tree["hi"], path)
        return
    for on, sub in tree["c"].items():
        yield from leaves(sub, path + ((tree["b"], on),))


def disjunction_nodes(tree):
    if "b" in tree:
        yield tree
        for sub in tree["c"].values():
            yield from disjunction_nodes(sub)
    elif "z" in tree:
        yield from disjunction_nodes(tree["lo"])
        yield from disjunction_nodes(tree["hi"])


def main():
    res = {k: [0, 0] for k in ("M1", "M2", "M3", "M4", "M5", "M7")}   # [tested, rejected]
    info = {"P1": [0, 0], "P2": [0, 0], "P3": [0, 0], "P4": [0, 0]}  # [tested, still valid]
    m6 = []
    summ = {js["job"]: js for js in json.load(open(os.path.join(CERTS, "cpairs_summary.json")))}
    for job in JOBS:
        js = summ[job]
        st = ST[js["si"]]
        regions = [tuple(r) for r in js["regions"]]
        signs = js["signs"]
        recs = [json.loads(line) for line in gzip.open(os.path.join(CERTS, job + ".jsonl.gz"), "rt")]
        for rec in recs:
            box, tree = rec["box"], rec["tree"]
            assert ok(KC.CInst, st, regions, box, signs, tree), "original record must pass"
            # ---- leaf-level mutations (first few instances per record and kind)
            per = {k: 0 for k in res}
            for leaf, path in list(leaves(tree)):
                names = [n for n, _ in leaf["f"]]
                has_link = [k for k, n in enumerate(names) if n.endswith((":lc", ":hc"))]
                has_ch = [k for k, n in enumerate(names) if n.startswith("ch:")]
                tcs = [k for k, n in enumerate(names) if n.startswith("tc:")]
                if has_ch and per["M1"] < 3:
                    k = has_ch[0]
                    t2 = copy.deepcopy(tree)
                    for lf, _ in leaves(t2):
                        if lf["f"] == leaf["f"]:
                            p = lf["f"][k][0].split(":")
                            lf["f"][k][0] = f"ch:{p[1]}:{p[3]}:{p[2]}"
                            break
                    res["M1"][0] += 1
                    res["M1"][1] += not ok(KC.CInst, st, regions, box, signs, t2)
                    per["M1"] += 1
                if has_link and per["M2"] < 3:
                    k = has_link[0]
                    p = names[k].split(":")
                    mm = int(p[3][1:])
                    new_m = mm + 1 if mm < 3 else mm - 1
                    t2 = copy.deepcopy(tree)
                    for lf, _ in leaves(t2):
                        if lf["f"] == leaf["f"]:
                            lf["f"][k][0] = ":".join(p[:3] + [f"m{new_m}", p[4]])
                            break
                    res["M2"][0] += 1
                    res["M2"][1] += not ok(KC.CInst, st, regions, box, signs, t2)
                    per["M2"] += 1
                if tcs and per["M3"] < 2:
                    k = tcs[0]
                    p = names[k].split(":")
                    other = [c for c in sorted(st.cores) if c != p[2]][0]
                    t2 = copy.deepcopy(tree)
                    for lf, _ in leaves(t2):
                        if lf["f"] == leaf["f"]:
                            lf["f"][k][0] = ":".join([p[0], p[1], other, p[3]])
                            break
                    res["M3"][0] += 1
                    res["M3"][1] += not ok(KC.CInst, st, regions, box, signs, t2)
                    per["M3"] += 1
                # M4: in a leaf with >= 2 rows, a tc row that does NOT certify on its own (single-row
                # margin <= 0) scaled by 10^4 must break the certificate
                cand = []
                if len(names) >= 2 and per["M4"] < 2:
                    base_inst = KC.CInst(st, regions, box, signs)
                    cand = [q for q in tcs if base_inst.farkas_margin([(names[q], Fr(1))]) <= 0]
                if cand:
                    k = cand[0]
                    t2 = copy.deepcopy(tree)
                    for lf, _ in leaves(t2):
                        if lf["f"] == leaf["f"]:
                            lf["f"][k][1] = str(Fr(lf["f"][k][1]) * 10 ** 4)
                            break
                    res["M4"][0] += 1
                    res["M4"][1] += not ok(KC.CInst, st, regions, box, signs, t2)
                    per["M4"] += 1
                if has_link:
                    t2 = copy.deepcopy(tree)
                    for lf, _ in leaves(t2):
                        if lf["f"] == leaf["f"]:
                            lf["f"] = [e for e in lf["f"] if not e[0].endswith((":lc", ":hc"))]
                            break
                    info["P1"][0] += 1
                    info["P1"][1] += ok(KC.CInst, st, regions, box, signs, t2)
                if has_ch:
                    t2 = copy.deepcopy(tree)
                    for lf, _ in leaves(t2):
                        if lf["f"] == leaf["f"]:
                            lf["f"] = [e for e in lf["f"] if not e[0].startswith("ch:")]
                            break
                    info["P2"][0] += 1
                    info["P2"][1] += ok(KC.CInst, st, regions, box, signs, t2)
            # ---- M5: drop an option of the first tc disjunction
            t2 = copy.deepcopy(tree)
            for nd in disjunction_nodes(t2):
                if nd["b"].startswith("tc:"):
                    del nd["c"][sorted(nd["c"])[0]]
                    break
            res["M5"][0] += 1
            res["M5"][1] += not ok(KC.CInst, st, regions, box, signs, t2)
            # ---- M7: kernel without linked rows; records that use lc/hc must now fail
            uses = any(n.endswith((":lc", ":hc")) for lf, _ in leaves(tree) for n, _ in lf["f"])
            if uses:
                res["M7"][0] += 1
                res["M7"][1] += not ok(NoLinked, st, regions, box, signs, tree)
            # ---- P3 / P4
            info["P3"][0] += 1
            info["P3"][1] += ok(KC.CInst, st, regions, box, [-g for g in signs], tree)
            lab = regions[0][1]
            alt = "2" if lab == "1" else "1"
            regs2 = [(r[0], alt, r[2], r[3]) for r in regions]
            info["P4"][0] += 1
            try:
                info["P4"][1] += ok(KC.CInst, st, regs2, box, signs, tree)
            except (AssertionError, KeyError):
                pass
        # ---- M6: drop one leaf box -> the job's tiling must fail
        boxes = [tuple((Fr(a), Fr(b)) for a, b in rec["box"]) for rec in recs]
        targets = [tuple((Fr(a), Fr(b)) for a, b in t) for t in js["init_boxes"]]

        def vol(b):
            r = Fr(1)
            for lo, hi in b:
                r *= hi - lo
            return r
        kept = boxes[1:]
        filled = all(sum(vol(b) for b in kept if all(t[i][0] <= b[i][0] and b[i][1] <= t[i][1] for i in range(2)))
                     == vol(t) for t in targets)
        m6.append(not filled)
    res["M6"] = [len(m6), sum(m6)]
    fails = [k for k, (t, r) in res.items() if t == 0 or r != t]
    out = {"jobs": JOBS, "must_reject": res, "informational_still_valid": info, "fails": fails}
    json.dump(out, open(os.path.join(HERE, "kc_mutate.json"), "w"), indent=1)
    for k, v in res.items():
        print(k, "tested", v[0], "rejected", v[1])
    for k, v in info.items():
        print(k, "tested", v[0], "still valid", v[1])
    print("KC_MUTATE PASS" if not fails else f"KC_MUTATE FAIL {fails}")


if __name__ == "__main__":
    main()
