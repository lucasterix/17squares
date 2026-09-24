"""xk_neg.py -- negative controls and mutation tests of the auditor's kernel (xaudit-c14-orbit20-2).

Every tampered certificate below MUST be rejected by xk_verify.verify_record; every kernel mutation that weakens a
row family below MUST make at least one genuine record fail (non-vacuity: the family is load-bearing and the
kernel really evaluates it).  Usage: python3 xk_neg.py"""
import copy
import gzip
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xk_verify as XV   # noqa: E402
import xk_core as XC     # noqa: E402

PROD = os.path.normpath(os.path.join(HERE, "..", "c14-orbit20-2"))


def load(base, sub="certs_tile"):
    b = os.path.join(PROD, sub, base)
    h = json.load(open(b + ".header.json"))
    with gzip.open(b + ".jsonl.gz", "rt") as fh:
        recs = [json.loads(line) for line in fh]
    return h, recs


def ok(h, r, cells=None, signs=None, strong=None, box=None, tree=None):
    try:
        XV.verify_record(h["holes"], cells or h["cells"], signs or h["signs"], box or r["box"], strong if strong is not None else h["strong"],
                         tree if tree is not None else r["tree"])
        return True
    except (AssertionError, KeyError, ValueError, IndexError):
        return False


def find(t, pred, path=()):
    """first subtree path satisfying pred."""
    if pred(t):
        return path
    if "c" in t:
        for k, s in t["c"].items():
            p = find(s, pred, path + (("c", k),))
            if p is not None:
                return p
    if "z" in t:
        for k in ("lo", "hi"):
            p = find(t[k], pred, path + ((k,),))
            if p is not None:
                return p
    return None


def get(t, path):
    for step in path:
        t = t[step[0]][step[1]] if step[0] == "c" else t[step[0]]
    return t


def uses(t, fam):
    if "f" in t:
        return any(n.startswith(fam + ":") for n, _ in t["f"])
    if "c" in t:
        return any(uses(s, fam) for s in t["c"].values())
    if "z" in t:
        return uses(t["lo"], fam) or uses(t["hi"], fam)
    return False


def main():
    res = []

    def rec(name, rejected):
        res.append((name, rejected))
        print("%-72s %s" % (name, "REJECTED" if rejected else "ACCEPTED (!)"))

    h, recs = load("S_010B_m")
    r = next(x for x in recs if uses(x["tree"], "ta"))
    assert ok(h, r)
    rec("1. S_010B_m record using ta, verified with strong without 'ta'", not ok(h, r, strong=[x for x in h["strong"] if x != "ta"]))
    t = copy.deepcopy(r["tree"])
    p = find(t, lambda n: "b" in n and n["b"].startswith("ta:"))
    node = get(t, p)
    node["c"].pop(sorted(node["c"])[0])
    rec("2. same record, one option of a ta branch deleted", not ok(h, r, tree=t))
    h2, recs2 = load("S_0102_p")
    rec("3. S_0102_p record 0 verified as a record of cell 0101 (not closable)", not ok(h2, recs2[0], cells=["0101"]))
    hd, recsd = load("S_0102_p__D", "certs_derived")
    rec("4. D image record verified under the ORIGINAL header (0102, +)", not ok(h2, recsd[20], cells=h2["cells"], signs=h2["signs"]))
    hp, recsp = load("H1H1_pm")
    # (record 0 happens to be valid for (+,+) as well -- its tree does not depend on T1's sign; that is not unsound)
    nfail = sum(1 for y in recsp[:30] if not ok(hp, y, signs=[1, 1]))
    print("   (H1H1_pm records 0..29 read with signs (+,+): %d of 30 rejected)" % nfail)
    rec("5. H1H1_pm records read with signs (+,+): some rejected", nfail > 0)
    # 6. a multi-row leaf with one multiplier divided by 1000
    done = False
    for x in recsp:
        t = copy.deepcopy(x["tree"])
        p = find(t, lambda n: "f" in n and len(n["f"]) >= 2)
        if p is None:
            continue
        lf = get(t, p)
        for k in range(len(lf["f"])):
            t2 = copy.deepcopy(t)
            l2 = get(t2, p)
            l2["f"][k][1] = str(F(l2["f"][k][1]) / 1000)
            if not ok(hp, x, tree=t2):
                rec("6. H1H1_pm multi-row leaf, one multiplier / 1000", True)
                done = True
                break
        if done:
            break
    if not done:
        rec("6. H1H1_pm multi-row leaf, one multiplier / 1000", False)
    # 7. row not on the path: replace the row of a one-row tc leaf by the row of a sibling option
    t = copy.deepcopy(recs2[0]["tree"])
    t["c"]["xr"]["f"][0][0] = "tc:0:12:xl"
    rec("7. S_0102_p record 0, leaf 'xr' uses the sibling option's row", not ok(h2, recs2[0], tree=t))
    # 8. tilt box widened by one step towards 45 degrees (last box of H1H1_pm_tb)
    ht, recst = load("H1H1_pm_tb")
    x = recst[-1]
    b = [list(c) for c in x["box"]]
    w = F(b[0][1]) - F(b[0][0])
    b[0][0] = str(F(b[0][0]) - w)
    rec("8. H1H1_pm_tb last record, tilt box of T0 widened by its own width", not ok(ht, x, box=b))
    # 9. strong without 'wl' (W14 core boxes instead of Lemma W+ boxes) on an S_0102_p record that needs it?
    rej = any(not ok(h2, y, strong=["aa", "ta"]) for y in recs2)
    rec("9. S_0102_p records verified without 'wl' (some record must fail)", rej)
    # --- kernel mutations (non-vacuity): weaken ONE row family by adding 1/100 to its centred right-hand side;
    # some genuine record that uses the family must then fail (the family is load-bearing and evaluated).
    orig_row = XV.Node.row
    hpp, recspp = load("H1H1_pp")
    for fam, (hh, rr) in (("tc", (h2, recs2)), ("ta", (h, recs)), ("aa", (hpp, recspp[:40])), ("tt", (hpp, recspp[:40])), ("pk", (hpp, recspp[:40]))):
        def mut(self, name, _o=orig_row, _f=fam):
            coef, rhs = _o(self, name)
            if name.split(":")[0] == _f:
                rhs = rhs + F(1, 100)
            return coef, rhs
        XV.Node.row = mut
        rej = any(not ok(hh, y) for y in rr)
        XV.Node.row = orig_row
        rec("10. mutation: family %s weakened by 1/100 -> some genuine record fails" % fam, rej)
    assert all(v for _, v in res), "a negative control or mutation was not rejected"
    print("XK NEG PASS (%d tampered certificates / kernel mutations rejected)" % len(res))


if __name__ == "__main__":
    main()
