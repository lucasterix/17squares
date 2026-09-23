"""xa_tamper.py -- negative tests of xa_check.py (Team B, xaudit-a-fifteen).
Each manipulation of a genuine certificate record must be REJECTED by xa_check.check_record,
and the genuine record must be accepted.  Exact; standard library only.
Usage: python xa_tamper.py <certdir>
"""
import sys, os, gzip, json, copy, random
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_check as X


def load(certdir, name, k=None):
    recs = [json.loads(l) for l in gzip.open(os.path.join(certdir, name), "rt")]
    return recs


def first_leaf(node):
    while "split" in node:
        node = node["ch"][0]
    return node


def deepest_split(node):
    if "split" not in node:
        return None
    for c in node["ch"]:
        d = deepest_split(c)
        if d is not None:
            return d
    return node


def run(rec, ct, r, mode="X", s="3937/4000", sc1=False):
    out = X.check_record((rec, ct, r, s, mode, sc1))
    return out["err"] is None and out["kind"] in ("inf", "empty", "sc1"), out


def main():
    cd = sys.argv[1]
    rng = random.Random(20260923)
    tests = []
    recs = load(cd, "C1c_r1.jsonl.gz")
    big = [r for r in recs if "split" in r["cert"] and deepest_split(r["cert"]) is not None
           and deepest_split(r["cert"])["split"].startswith("side")]
    base = rng.choice(big)
    ok, _ = run(base, "C1c", 1)
    tests.append(("genuine C1c:r1 record accepted", ok, True))
    # 1 scale one multiplier of a leaf down by 1/2 (breaks the combination)
    t = copy.deepcopy(base)
    lf = first_leaf(t["cert"])
    k = max(lf["y"], key=lambda n: F(lf["y"][n]))
    lf["y"][k] = str(F(lf["y"][k]) / 2)
    tests.append(("halve the largest multiplier of a leaf", run(t, "C1c", 1)[0], False))
    # 2 negative multiplier
    t = copy.deepcopy(base)
    lf = first_leaf(t["cert"])
    k = next(iter(lf["y"]))
    lf["y"][k] = str(-F(lf["y"][k]))
    tests.append(("negate a multiplier", run(t, "C1c", 1)[0], False))
    # 3 drop one child of a split
    t = copy.deepcopy(base)
    sp = deepest_split(t["cert"])
    sp["ch"] = sp["ch"][:-1]
    tests.append(("drop the last child of a side split", run(t, "C1c", 1)[0], False))
    # 4 swap two children of the sat split (option/row mismatch)
    t = copy.deepcopy(base)
    c = t["cert"]
    if c.get("split") == "sat":
        c["ch"][0], c["ch"][1] = c["ch"][1], c["ch"][0]
        tests.append(("swap sat children u0+ / u0-", run(t, "C1c", 1)[0], False))
    # 5 use a row from a non-chosen option: rename np row to pw row of other option
    t = copy.deepcopy(base)
    sp = deepest_split(t["cert"])
    kid = first_leaf(sp["ch"][1])            # option m0
    kid["y"]["pw:0:L:3:lo"] = "1"
    tests.append(("use a row of an unchosen option", run(t, "C1c", 1)[0], False))
    # 6 wrong class: C1c:r1 record checked as C2c:r1 and as C1c:r0
    tests.append(("C1c:r1 record checked as class C2c:r1", run(base, "C2c", 1)[0], False))
    tests.append(("C1c:r1 record checked as class C1c:r0", run(base, "C1c", 0)[0], False))
    # 7 widen the tilt box (certificate is box-specific) -- choose a record of depth >= 1
    deep = [r for r in recs if r["depth"] >= 2]
    t = copy.deepcopy(rng.choice(deep))
    ok0 = run(t, "C1c", 1)[0]
    t["a1"] = "0"
    t["b1"] = str(X.MMAX)
    tests.append(("genuine depth>=2 record accepted", ok0, True))
    tests.append(("same certificate on the whole m1 range", run(t, "C1c", 1)[0], False))
    # 8 X-mode certificates checked in R-mode (weaker rows): expect some rejections among 200
    sample = rng.sample(recs, 200)
    rej = sum(1 for r in sample if not run(r, "C1c", 1, mode="R")[0])
    tests.append((f"X-mode C1c:r1 sample checked with R-mode rows ({rej}/200 rejected)", rej == 0, False))
    # 9 alternative scale certificates checked at the official scale should not all pass (info)
    # 10 status 'open' not accepted without sc1
    t = copy.deepcopy(base)
    t["st"] = "open"
    tests.append(("status open without --sc1", run(t, "C1c", 1)[0], False))
    # 11 unknown split name
    t = copy.deepcopy(base)
    sp = deepest_split(t["cert"])
    sp["split"] = "side:0:Z"
    tests.append(("unknown disjunction name", run(t, "C1c", 1)[0], False))
    # 12 wall side disjunction for C0 (left side is a wall): take a C0 record with a side:*:L split
    recs0 = load(cd, "C0_r1.jsonl.gz")
    g = next(r for r in recs0 if "split" in r["cert"])
    ok0 = run(g, "C0", 1)[0]
    tests.append(("genuine C0:r1 record accepted", ok0, True))
    t = copy.deepcopy(g)
    sp = deepest_split(t["cert"]) or t["cert"]
    sp["split"] = "side:0:L"
    tests.append(("split on the wall side of C0", run(t, "C0", 1)[0], False))
    allpass = True
    for name, got, want in tests:
        good = (got == want)
        allpass &= good
        print(f"{'OK ' if good else 'BAD'} {name}: accepted={got} expected={want}")
    print("TAMPER", "PASS" if allpass else "FAIL")


if __name__ == "__main__":
    main()
