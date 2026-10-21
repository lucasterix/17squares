"""ax_tamper.py -- the auditor's verifier (ax_verify.py) must reject tampered certificates.

Takes one producer certificate file (X-mode C1c r1 by default), applies one tampering at a time,
writes the tampered file to a temporary directory and runs ax_verify.verify_class on it.
Every tampering must be detected (fail != None).  The untampered file must pass.
Replay: /opt/homebrew/bin/python3 ax_tamper.py   (expected last line: AX-TAMPER PASS)
"""
import gzip, json, os, copy, tempfile, sys
from fractions import Fraction as F
import ax_verify as AV

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "joint-x-decide", "certs", "C1i_r1.jsonl.gz")
S = F(3937, 4000)


def first_leaf(node, path=()):
    if "y" in node:
        return node, path
    for i, ch in enumerate(node["ch"]):
        return first_leaf(ch, path + (i,))


def first_split(node):
    return None if "y" in node else node


def run(recs, ct="C1i", r=1, mode="X", sc1=False, name="t"):
    d = tempfile.mkdtemp(prefix="axt_", dir=HERE)
    fn = os.path.join(d, f"{ct}_r{r}{'' if mode == 'X' else '_' + mode}.jsonl.gz")
    with gzip.open(fn, "wt") as fh:
        for rec in recs:
            fh.write(json.dumps(rec) + "\n")
    out = AV.verify_class((fn, ct, r, S, mode, sc1))
    os.remove(fn)
    os.rmdir(d)
    return out["fail"]


def main():
    recs = [json.loads(l) for l in gzip.open(SRC, "rt")]
    res = {}
    res["untampered passes"] = run(recs) is None
    # pick a record whose certificate has a split
    k = next(i for i, rc in enumerate(recs) if "split" in rc["cert"])

    def tamper(fnc):
        rr = copy.deepcopy(recs)
        fnc(rr)
        return run(rr) is not None

    def zero_leaf(rr):
        leaf, _ = first_leaf(rr[k]["cert"])
        for nm in leaf["y"]:
            leaf["y"][nm] = "0"
    res["zeroed multipliers detected"] = tamper(zero_leaf)

    def halve_leaf(rr):          # scale the separating-axis multiplier down by 1000 (fat rows alone
        leaf, _ = first_leaf(rr[k]["cert"])   # are partly redundant with the box Z, so weaken sat)
        nm = [x for x in leaf["y"] if x.startswith("sat")][0]
        leaf["y"][nm] = str(F(leaf["y"][nm]) / 1000)
    res["weakened sat multiplier detected"] = tamper(halve_leaf)

    def neg_leaf(rr):
        leaf, _ = first_leaf(rr[k]["cert"])
        nm = sorted(leaf["y"])[0]
        leaf["y"][nm] = str(-F(leaf["y"][nm]))
    res["negative multiplier detected"] = tamper(neg_leaf)

    def drop_child(rr):
        rr[k]["cert"]["ch"].pop()
    res["missing option detected"] = tamper(drop_child)

    def inactive_row(rr):
        sp = rr[k]["cert"]
        leaf, path = first_leaf(sp)
        # use a row that belongs to a sibling option of the root split
        if sp["split"] == "sat":
            leaf["y"]["sat:v1-"] = "1"
        else:
            j, Sd = sp["split"].split(":")[1:]
            leaf["y"][f"pw:{j}:{Sd}:4:hi"] = "1"
    res["inactive row detected"] = tamper(inactive_row)

    def wall_split(rr):
        rr[k]["cert"]["split"] = "side:0:T"      # C1i r1 has no wall on T... use a nonexistent name
        rr[k]["cert"]["split"] = "side:0:W"
    res["invalid disjunction name detected"] = tamper(wall_split)

    def drop_record(rr):
        rr.pop(len(rr) // 2)
    res["coverage hole detected"] = tamper(drop_record)

    def st_open(rr):
        rr[k]["st"] = "open"
    res["open leaf (X-mode, no SC1) detected"] = tamper(st_open)

    def st_other(rr):
        rr[k]["st"] = "empty"
    res["foreign status detected"] = tamper(st_other)

    def shift_box(rr):
        rr[k]["b1"] = str(F(rr[k]["b1"]) - F(1, 10 ** 9))
    res["shrunken tilt box detected"] = tamper(shift_box)

    # wall-side split in a wall class: C0 r0 has walls on L and B
    rc0 = [json.loads(l) for l in gzip.open(os.path.join(HERE, "..", "joint-x-decide", "certs", "C0_r0.jsonl.gz"), "rt")]
    k0 = next(i for i, rc in enumerate(rc0) if "split" in rc["cert"])
    rr = copy.deepcopy(rc0)
    rr[k0]["cert"] = {"split": "side:0:L", "ch": [rr[k0]["cert"]] * 6}
    res["split on a WALL side detected"] = run(rr, ct="C0", r=0) is not None

    # R-mode SC1 acceptance must check F > D: take an 'inf' record at small tilts (F <= D region?)
    # construct an 'open' record in a box where f1_lo + f2_lo <= D (large tilts)
    rR = [json.loads(l) for l in gzip.open(os.path.join(HERE, "..", "joint-x-decide", "certs_R", "C1i_r1_R.jsonl.gz"), "rt")]
    big = next(i for i, rc in enumerate(rR) if F(rc["a1"]) > F(3, 10) and F(rc["a2"]) > F(3, 10))
    rr = copy.deepcopy(rR)
    rr[big]["st"] = "open"
    res["SC1 claimed on an F<=D box detected"] = run(rr, mode="R", sc1=True) is not None
    ok = all(res.values())
    json.dump(res, open(os.path.join(HERE, "ax_tamper.json"), "w"), indent=1)
    for kk, v in res.items():
        print(f"{kk:45s} {v}")
    print("AX-TAMPER", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
