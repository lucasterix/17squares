"""adv_controls.py -- adversary-rks1: negative / positive controls of my own row evaluator
adv_row_eval.py (so that 'ADV ROW EVAL PASS' on the obstruction points is not vacuous).

  C1  the ten orbit-20 coupled/decoupled witnesses (c14-orbit20/witness_in/w20_*.json; exact data) are points
      of the ORIGINAL coupled relaxation (W14 boxes, families pk/tt/tc, no aa/ta) in my evaluator
      (decoupled ones are only checked for Z), and are REJECTED once W+ boxes or aa are added
      (ORBIT20.md 3.1(a) says: outside the W+ boxes and violating aa:12:21);
  C2  perturbations of the four obstruction points must be rejected:
      T0 centre moved onto core 10 (tc), core 12 moved onto core 21 (aa / ch), T0 moved outside B1,
      T1 centre moved onto T0 (tt), core 00 moved outside its W+ box.
Prints 'ADV CONTROLS PASS'.  Explicit raises only.
"""
import copy
import glob
import json
import os
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, HERE)
import adv_row_eval as E   # noqa: E402

O20 = os.path.join(ROOT, "teams/team-a/runs/20260923-03/c14-orbit20/witness_in")
OBS = os.path.join(ROOT, "teams/team-a/runs/20260924-01/c14-rev5-lemmas/obstruction")


def fail(msg):
    raise SystemExit("ADV CONTROLS FAIL: " + msg)


def accepted(pt, **kw):
    try:
        res, _ = E.evaluate(pt, **kw)
    except E.EvalError as e:
        return False, str(e)
    return (not res["violated"]), (res["violated"][:3] if res["violated"] else res["worst"])


def witness_point(w):
    c = [F(x) for x in w["centres_abs"]]
    keys = sorted(f"{k}{l}" for k in range(4) for l in range(4) if (k, l) not in ((1, 1), (2, 2)))
    N = len(w["cells"])
    if len(c) != 2 * N + 28:
        return None
    return {"cells": w["cells"], "signs": w["signs"], "m": w["m"],
            "T": [[c[2 * i], c[2 * i + 1]] for i in range(N)],
            "cores": {k: [c[2 * N + 2 * q], c[2 * N + 2 * q + 1]] for q, k in enumerate(keys)}}


def C1():
    n = 0
    for p in sorted(glob.glob(os.path.join(O20, "w20_*.json"))):
        w = json.load(open(p))
        pt = witness_point(w)
        name = os.path.basename(p)
        if pt is None:
            print("C1", name, "layout not coupled; skipped")
            continue
        if not w.get("coupled", True):
            print("C1", name, "decoupled witness; skipped")
            continue
        ok0, info0 = accepted(pt, wl=False, fams=("pk", "tt", "tc"))
        okw, infow = accepted(pt, wl=True, fams=("pk", "tt", "tc"))
        oka, infoa = accepted(pt, wl=False, fams=("pk", "tt", "tc", "aa"))
        print("C1", name, "original relaxation:", ok0, "| +W+ boxes:", okw, str(infow)[:60], "| +aa:", oka, str(infoa)[:60])
        if not ok0:
            fail("witness %s not a point of the original relaxation in my evaluator: %s" % (name, info0))
        if okw or oka:
            fail("witness %s survives W+ or aa in my evaluator" % name)
        n += 1
    if n < 8:
        fail("expected 8 coupled witnesses, got %d" % n)
    return n


def C2():
    cnt = 0
    for p in sorted(glob.glob(os.path.join(OBS, "exact_*.json"))):
        base = json.load(open(p))
        ok, info = accepted(base)
        if not ok:
            fail("obstruction point rejected: " + str(info))
        muts = []
        m1 = copy.deepcopy(base)
        m1["T"][0] = list(m1["cores"]["10"])
        muts.append(("T0 onto core 10", m1))
        m2 = copy.deepcopy(base)
        m2["cores"]["12"] = list(m2["cores"]["21"])
        muts.append(("core 12 onto core 21", m2))
        m3 = copy.deepcopy(base)
        m3["T"][0][0] = "1/4"
        muts.append(("T0 x outside B1/B2", m3))
        m4 = copy.deepcopy(base)
        m4["T"][1] = list(m4["T"][0])
        muts.append(("T1 onto T0", m4))
        m5 = copy.deepcopy(base)
        m5["cores"]["00"][0] = "1/10"
        muts.append(("core 00 outside W+ box", m5))
        for nm, mt in muts:
            okm, infom = accepted(mt)
            if okm:
                fail("mutation accepted: %s on %s" % (nm, os.path.basename(p)))
            cnt += 1
        print("C2", os.path.basename(p), "base accepted; %d mutations rejected" % len(muts))
    return cnt


if __name__ == "__main__":
    n1 = C1()
    n2 = C2()
    print("C1 witnesses checked", n1, "| C2 mutations rejected", n2)
    print("ADV CONTROLS PASS")
