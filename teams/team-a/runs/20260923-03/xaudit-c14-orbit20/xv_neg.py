"""xv_neg.py -- negative controls for the auditor's verifier xv_verify.py: tampered certificates MUST be
rejected.  Usage: python3 xv_neg.py CERT_aa.json CERT_wl.json
 (1) aa certificate re-labelled as a certificate of the original relaxation (strong = [])
 (2) one Farkas multiplier scaled by 1/1000 (first leaf with >= 2 rows)
 (3) one branch option deleted (first branch)
 (4) a row of an option NOT on the path inserted into a leaf (first tc leaf, other tc option)
 (5) wl certificate checked without the W+ boxes (strong = [])
 (6) aa certificate checked at a different tilt point (m + 1/1000 for both squares)"""
import copy
import json
import sys
from fractions import Fraction as F

import xv_verify as XV


def rejected(c, strong=None, box=None):
    try:
        XV.verify(XV.HOLES20, c["cells"], c["signs"], box if box is not None else c["box"],
                  c["strong"] if strong is None else strong, c["tree"])
    except AssertionError:
        return True
    return False


def first(tree, pred):
    stack = [tree]
    while stack:
        t = stack.pop()
        if pred(t):
            return t
        if "z" in t:
            stack += [t["hi"], t["lo"]]
        elif "b" in t:
            stack += list(t["c"].values())
    return None


def main(pa, pw):
    ca, cw = json.load(open(pa)), json.load(open(pw))
    assert not rejected(ca) and not rejected(cw), "unmodified certificates must pass"
    res = {}
    res["1 aa->original"] = rejected(ca, strong=[])
    c2 = copy.deepcopy(ca)
    lf = first(c2["tree"], lambda t: "f" in t and len(t["f"]) >= 2)
    lf["f"][0][1] = str(F(lf["f"][0][1]) / 1000)
    res["2 multiplier/1000"] = rejected(c2)
    c3 = copy.deepcopy(ca)
    br = first(c3["tree"], lambda t: "b" in t)
    del br["c"][sorted(br["c"])[0]]
    res["3 option deleted"] = rejected(c3)
    c4 = copy.deepcopy(ca)
    br = first(c4["tree"], lambda t: "b" in t and t["b"].startswith("tc:") and all("f" in v for v in t["c"].values()))
    if br is not None:
        k = sorted(br["c"])
        br["c"][k[0]]["f"].append([br["b"] + ":" + k[1], "1"])
        res["4 off-path row"] = rejected(c4)
    res["5 wl->original"] = rejected(cw, strong=[])
    box6 = [(str(F(a) + F(1, 1000)), str(F(b) + F(1, 1000))) for a, b in ca["box"]]
    res["6 other tilt point"] = rejected(ca, box=box6)
    for k, v in res.items():
        print("%-22s rejected: %s" % (k, v))
    assert all(res.values())
    print("XV NEGATIVE CONTROLS PASS")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
