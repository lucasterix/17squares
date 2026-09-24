"""o20_controls.py -- exact controls for o20_verify.py (worker c14-orbit20).  Own code; imports only
o20_verify.py.

(1) POSITIVE control / independent witness replay: every COUPLED const-0 witness is a point of MY
    re-derivation of the original coupled relaxation R14 ^ X14 (strong = []): it lies in the box Z,
    satisfies every W2 base row ch:*, and for every disjunction (pk at each valid end, tc for each
    T square and each of the 14 cores, tt) some option has all its rows satisfied (exact).
(2) The same witness point VIOLATES each strengthened relaxation: 'wl' (outside the tightened core
    boxes) and 'aa' (no option of aa:12:21 holds).
(3) NEGATIVE controls for the checker: a point certificate produced for a strengthened relaxation
    must be REJECTED when re-labelled as a certificate of the original relaxation (strong = []), and
    when one Farkas multiplier is perturbed or one branch option is deleted.
Usage: python3 o20_controls.py WITNESS_DIR CERT.json [CERT.json ...]"""
import copy
import glob
import json
import os
import sys
from fractions import Fraction as Q

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import o20_verify as OV       # noqa: E402

HOLES = [(1, 1), (2, 2)]


def slack(inst, delta, name):
    coef, rho = inst.row(name)
    assert rho[0] == rho[1], name
    tot = Q(0)
    for j, c in coef.items():
        assert c[0] == c[1], name
        tot += c[0] * delta[j]
    return rho[0] - tot


def witness_point(inst, Z):
    """returns (in_box, min over base rows, min over disjunctions of best-option slack, worst name)."""
    inb = all(inst.lo[j] <= Z[j] <= inst.hi[j] for j in range(len(Z)))
    if inst.empty:
        return inb, None, None, None
    delta = [Z[j] - inst.zeta[j] for j in range(len(Z))]
    chmin = None
    for a in inst.keys:
        for b in inst.keys:
            for ax in "xy":
                try:
                    v = slack(inst, delta, f"ch:{ax}:{a}:{b}")
                except AssertionError:
                    continue
                chmin = v if chmin is None else min(chmin, v)
    dis = []
    for i in range(inst.N):
        for side in "LRBT":
            if inst.end(i, side) is not None:
                dis.append(f"pk:{i}:{side}")
        for k in inst.keys:
            dis.append(f"tc:{i}:{k}")
    for i in range(inst.N):
        for j in range(i + 1, inst.N):
            dis.append(f"tt:{i}:{j}")
    if "aa" in inst.strong:
        for ia, a in enumerate(inst.keys):
            for b in inst.keys[ia + 1:]:
                dis.append(f"aa:{a}:{b}")
    worst, wname = None, None
    for dn in dis:
        best = max(min(slack(inst, delta, r) for r in rows) for rows in inst.options(dn).values())
        if worst is None or best < worst:
            worst, wname = best, dn
    return inb, chmin, worst, wname


def main():
    wdir = sys.argv[1]
    ok = True
    for wf in sorted(glob.glob(os.path.join(wdir, "*_coupled*.json"))):
        w = json.load(open(wf))
        Z = [Q(v) for v in w["centres_abs"]]
        box = [(Q(m), Q(m)) for m in w["m"]]
        res = {}
        for strong in ([], ["wl"], ["aa"]):
            st = OV.structure_for(HOLES, "wl" in strong)
            inst = OV.Inst(st, w["cells"], box, w["signs"], strong)
            res[",".join(strong) or "orig"] = witness_point(inst, Z)
        o = res["orig"]
        pos = o[0] and o[1] >= 0 and o[2] >= 0
        wlk = not res["wl"][0]
        a = res["aa"]
        aak = a[0] and a[2] < 0
        ok = ok and pos and wlk and aak
        print(os.path.basename(wf), "orig: in box %s, ch min %.2e, min best-option slack %.3e -> %s |" % (
            o[0], float(o[1]), float(o[2]), "WITNESS OK" if pos else "WITNESS FAIL"),
            "wl: in tightened box %s -> %s |" % (res["wl"][0], "KILLED" if wlk else "not killed"),
            "aa: worst disjunction %s slack %.3e -> %s" % (a[3], float(a[2]), "KILLED" if aak else "not killed"))
    for cf in sys.argv[2:]:
        c = json.load(open(cf))
        # (3a) relabel as original relaxation
        rej = []
        try:
            OV.verify_record(HOLES, c["cells"], c["signs"], c["box"], [], c["tree"])
            rej.append(False)
        except (AssertionError, KeyError, ValueError):
            rej.append(True)
        # (3b) perturb the first Farkas multiplier found (scale it by 1/1000)
        t2 = copy.deepcopy(c["tree"])

        def first_f(t):
            if "f" in t and len(t["f"]) >= 2:
                return t
            for key in ("lo", "hi"):
                if key in t:
                    r = first_f(t[key])
                    if r is not None:
                        return r
            if "c" in t:
                for sub in t["c"].values():
                    r = first_f(sub)
                    if r is not None:
                        return r
            return None
        leaf = first_f(t2)
        if leaf is not None:
            leaf["f"][0][1] = str(Q(leaf["f"][0][1]) / 1000)
            try:
                OV.verify_record(HOLES, c["cells"], c["signs"], c["box"], c["strong"], t2)
                rej.append(False)
            except AssertionError:
                rej.append(True)
        # (3c) delete one option of the first branch node
        t3 = copy.deepcopy(c["tree"])

        def first_b(t):
            if "b" in t:
                return t
            for key in ("lo", "hi"):
                if key in t:
                    r = first_b(t[key])
                    if r is not None:
                        return r
            return None
        bn = first_b(t3)
        if bn is not None:
            k0 = sorted(bn["c"])[0]
            del bn["c"][k0]
            try:
                OV.verify_record(HOLES, c["cells"], c["signs"], c["box"], c["strong"], t3)
                rej.append(False)
            except AssertionError:
                rej.append(True)
        ok = ok and all(rej)
        print(os.path.basename(cf), "negative controls rejected:", rej)
    print("O20 CONTROLS PASS" if ok else "O20 CONTROLS FAIL")


if __name__ == "__main__":
    main()
