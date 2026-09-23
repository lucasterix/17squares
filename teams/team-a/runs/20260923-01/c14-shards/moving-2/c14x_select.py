"""c14x_select.py -- producer-side helper: list the complete pair / coupled-pair jobs of the
structures (and moving patterns) whose closure is complete according to the PRODUCER
summaries.  Its output only restricts which jobs c14x_verify.py spends time on
(C14X_VERIFY_JOBS); the verifier recomputes the closure from what it verifies, so a wrong
list can only make the verified closure smaller, never larger.

Usage: /opt/homebrew/bin/python3 c14x_select.py > certs/verify_selection.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_verify as V      # noqa: E402  (closure logic only)


def main():
    rep = {"jobs": {}}
    summ = {}
    for lvl in ("singles", "pairs", "cpairs", "triples", "msingles", "mpairs", "mcpairs"):
        p = os.path.join(HERE, "certs", lvl + "_summary.json")
        if not os.path.exists(p):
            continue
        for r in json.load(open(p)):
            rep["jobs"][r["job"]] = {"si": r["si"], "regions": r["regions"], "signs": r["signs"],
                                     "complete": not r["open"]}
            summ[r["job"]] = r
    structs = [V.structure([tuple(c) for c in r]) for r in V.orbit_reps()]
    labs_c = lambda comp: [str(comp[2][0]), str(comp[2][1]), "B"] if len(comp[2]) == 2 else ["*"]
    cl = V.closure_of(rep, "", structs, labs_c)
    closed_c = set(c["si"] for c in cl if not c["open_multisets"])
    ms = [V.pattern_structure(k) for k in V.moving_patterns()]
    labs_m = lambda comp: [f"e{j}{j}" for j in comp[2]] + [f"e{j}{j + 1}" for j in comp[2] if j + 1 in comp[2]]
    cm = V.closure_of(rep, "m", ms, labs_m)
    closed_m = set(c["si"] for c in cm if not c["open_multisets"])
    sel = []
    for name, r in summ.items():
        lvl = name.split("_")[0]
        if lvl.endswith("singles") or r["open"]:
            continue
        if lvl.startswith("m") and r["si"] in closed_m:
            sel.append(name)
        if not lvl.startswith("m") and r["si"] in closed_c:
            sel.append(name)
    sys.stderr.write(f"constant structures closed (producer view): {sorted(closed_c)}\n")
    sys.stderr.write(f"moving patterns closed (producer view): {len(closed_m)}\n")
    sys.stderr.write(f"jobs selected: {len(sel)}\n")
    print(json.dumps(sorted(sel)))


if __name__ == "__main__":
    main()
