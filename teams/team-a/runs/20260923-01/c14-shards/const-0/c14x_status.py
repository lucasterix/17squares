"""c14x_status.py -- producer-side progress summary (information only, not a certificate).
Prints, per structure, the status of each labeled single cell and pair job:
C = complete certified tiling, F = LP-feasible centre found in some box,
O = open boxes without feasible centre (needs refinement), - = not run."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(level):
    p = os.path.join(HERE, "certs", f"{level}_summary.json")
    if not os.path.exists(p):
        return {}
    with open(p) as fh:
        return {r["job"]: r for r in json.load(fh)}


def status(r):
    if r is None:
        return "-"
    if not r["open"]:
        return "C"
    if any(b[-1] == "F" for b in r["open"]):
        return "F"
    return "O"


def main():
    S = load("singles")
    P = load("pairs")
    T = load("triples")
    by = {}
    for name, r in list(S.items()) + list(P.items()) + list(T.items()):
        lvl, si, regs, sg = name.split("_")
        by.setdefault(int(si), {}).setdefault((lvl, regs), {})[sg] = status(r)
    only = [int(a) for a in sys.argv[1:]] or sorted(by)
    for si in only:
        print("structure", si)
        for (lvl, regs), sgs in sorted(by.get(si, {}).items()):
            agg = "".join(sorted(set(sgs.values())))
            print(f"   {lvl:8s} {regs:20s} {agg:4s} {sgs}")


if __name__ == "__main__":
    main()
