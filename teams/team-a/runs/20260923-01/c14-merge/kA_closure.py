"""kA_closure.py -- c14-merge: closure of the merged set computed by the NON-AUTHOR
kernel only.

Uses kernelA/xa_closure_lists.py, which is the adversary's xa_closure.py with ONE change
(kernelA_closure_patch.diff: the per-structure result also returns the list of open
multisets, not only their number).  Its closure() reads only kernel A's own replay
results (kernelA_out/*.jsonl), builds cells from its own structures (xa_lib), and applies
the sign-wise pigeonhole with singles and pairs (either order).  The adversary's main()
is NOT called (it compares with the producer's wave-3 claims, which no longer apply).

Usage: /opt/homebrew/bin/python3 kA_closure.py [OUTDIR [RESULT.json]]
Prints per-family counts; writes kA_closure.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kernelA"))
import xa_closure_lists as C   # noqa: E402
X = C.X


def stats(rs):
    out = {"jobs": len(rs), "checked": 0, "complete": 0, "fail": [], "leaves": 0, "minmarg": None}
    for r in rs.values():
        if "FAIL" in r:
            out["fail"].append([r["job"], r["FAIL"]])
            continue
        if r.get("checked"):
            out["checked"] += 1
            out["leaves"] += r.get("leaves", 0)
            if r.get("minmarg") is not None:
                out["minmarg"] = r["minmarg"] if out["minmarg"] is None else min(out["minmarg"], r["minmarg"])
        if r.get("complete"):
            out["complete"] += 1
    return out


def main():
    odir = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "kernelA_out")
    resf = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "kA_closure.json")
    C.OUT = odir
    lv = {k: C.load(k) for k in ("singles", "pairs", "msingles", "mpairs")}
    st = {k: stats(v) for k, v in lv.items()}
    for k, v in st.items():
        print(f"kernel A {k}: jobs {v['jobs']}, checked {v['checked']}, complete {v['complete']}, "
              f"failures {len(v['fail'])}, exact leaves {v['leaves']}, min normalised margin {v['minmarg']}")
    orbs = X.hole_orbits()
    cst = [X.const_struct(list(r)) for r, _ in orbs]
    rc = C.closure(cst, lv["singles"], lv["pairs"], False)
    mkeys = X.moving_patterns()
    mst = [X.pattern_struct(k) for k in mkeys]
    rm = C.closure(mst, lv["msingles"], lv["mpairs"], True)
    cex = [r["si"] for r in rc if r["excluded"]]
    mex = [r["si"] for r in rm if r["excluded"]]
    n1 = sum(1 for i in mex if len(mkeys[i][0]) == 1)
    n2 = sum(1 for i in mex if len(mkeys[i][0]) == 2)
    tot1 = sum(1 for k in mkeys if len(k[0]) == 1)
    res = {
        "level_stats": st,
        "constant": [{"si": r["si"], "holes": [list(c) for c in orbs[r["si"]][0]], "orbit_size": orbs[r["si"]][1],
                      "ncells": r["ncells"], "missing_singles": r["missing_singles"], "open": r["open"],
                      "open_multisets": [[list(c) for c in ms] for ms in r["open_list"]]} for r in rc],
        "constant_excluded": cex,
        "constant_excluded_hole_pairs": sum(orbs[i][1] for i in cex),
        "moving": [{"si": r["si"], "ncells": r["ncells"], "missing_singles": r["missing_singles"], "open": r["open"],
                    "open_multisets": [[list(c) for c in ms] for ms in r["open_list"]]} for r in rm],
        "moving_excluded": mex,
        "moving_excluded_one_chain": n1, "moving_excluded_two_chain": n2,
        "moving_total_one_chain": tot1, "moving_total_two_chain": len(mkeys) - tot1,
    }
    with open(resf, "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    print(f"kernel A closure: constant excluded {len(cex)} of {len(orbs)} orbits "
          f"({res['constant_excluded_hole_pairs']} of 120 hole pairs): {cex}")
    print("  constant open:", {r['si']: r['open'] for r in rc if r['open']})
    print(f"  moving excluded {len(mex)} of {len(mkeys)} ({n1} one-chain of {tot1}, {n2} two-chain of {len(mkeys) - tot1})")
    print("  moving open:", {r['si']: r['open'] for r in rm if r['open']})
    nf = sum(len(v["fail"]) for v in st.values())
    print("KA_CLOSURE DONE, kernel A failures", nf)


if __name__ == "__main__":
    main()
