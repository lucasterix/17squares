"""exact_point_check.py -- own EXACT checker (worker c14-rev5-lemmas) of a point of the strengthened
coupled relaxation R14X+ at a fixed tilt pair, against the rows of TWO kernels (o20_verify.py of
c14-orbit20 and kernel A kc_strong.py, both sha256-pinned and loaded through c14_rankcut_s1red.py).

A point (tilts m, signs, T centres, 14 core centres; exact rationals) is accepted iff, for each kernel:
  * it lies in the kernel's variable box Z at the point-tilt instance;
  * every base row ch:ax:a:b that the kernel accepts holds;
  * every disjunction a certificate could branch on has an option all of whose rows hold:
      pk:i:S for every T square i and every side S with a valid interior end, tt:0:1,
      tc:i:K for ALL 14 cores, aa:a:b for ALL 91 core pairs (not only the 11 diagonal pairs of the
      producer's search), ta:i:K for ALL cores.
At a point tilt every row coefficient is a degenerate interval (checked); slacks are exact.

Consequence (stated in REPORT.txt with its scope): no certificate of these kernels with strong
{wl, aa, ta} can exclude a tilt box containing this tilt point -- a Farkas leaf's rows would all
hold at the point, which lies in every node box on its path.  This is a statement about the
RELAXATION, not an actual packing.
Usage: python3 exact_point_check.py POINT.json [...]      (last line: EXACT POINT CHECK PASS)
"""
import itertools
import json
import os
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14_rankcut_s1red as M   # noqa: E402


def need(c, msg):
    if not c:
        raise RuntimeError("POINT CHECK FAILED: " + msg)


def slack_o20(inst, name, delta):
    coef, rho = inst.row(name)
    need(rho[0] == rho[1] and all(c[0] == c[1] for c in coef.values()), "non-degenerate o20 row " + name)
    return rho[0] - sum(c[0] * delta[j] for j, c in coef.items())


def slack_kc(inst, name, delta):
    coef, rhi = inst.row(name)
    need(all(c[0] == c[1] for c in coef.values()), "non-degenerate kc row " + name)
    return rhi - sum(c[0] * delta[j] for j, c in coef.items())


def check_kernel(kern, pt):
    holes = [[1, 1], [2, 2]]
    m = [F(x) for x in pt["m"]]
    strong = ["aa", "ta", "wl"]
    if kern == "o20":
        mod = M.load_o20()
        st = mod.structure_for(holes, True)
        inst = mod.Inst(st, pt["cells"], [(m[0], m[0]), (m[1], m[1])], pt["signs"], strong)
        slack = slack_o20
        valid_end = lambda i, S: inst.end(i, S) is not None                      # noqa: E731
    else:
        KS = M.load_kc()
        inst = KS.SInst(KS.struct_for(holes, True), [KS.parse_cell(c) for c in pt["cells"]],
                        [(m[0], m[0]), (m[1], m[1])], pt["signs"], strong)
        slack = slack_kc
        valid_end = lambda i, S: inst.end(i, S) is not None                      # noqa: E731
    need(not inst.empty, "empty variable box")
    keys = sorted(inst.cv)
    need(len(keys) == 14, "14 cores")
    z = [F(c) for t in pt["T"] for c in t] + [F(c) for k in keys for c in pt["cores"][k]]
    need(len(z) == len(inst.lo), "dimension")
    for k in keys:
        need(inst.cv[k] == 2 * inst.N + 2 * keys.index(k), "core variable layout")
    need(all(inst.lo[j] <= z[j] <= inst.hi[j] for j in range(len(z))), "point outside the variable box")
    delta = [a - b for a, b in zip(z, inst.zeta)]
    nbase, bmin = 0, None
    for ax in "xy":
        for a in keys:
            for b in keys:
                if a == b:
                    continue
                try:
                    inst.row(f"ch:{ax}:{a}:{b}")
                except AssertionError:
                    continue
                v = slack(inst, f"ch:{ax}:{a}:{b}", delta)
                nbase += 1
                bmin = v if bmin is None else min(bmin, v)
                need(v >= 0, "base row violated")
    dis = []
    for i in range(inst.N):
        for S in "LRBT":
            if valid_end(i, S):
                dis.append(f"pk:{i}:{S}")
    dis += [f"tt:{i}:{j}" for i, j in itertools.combinations(range(inst.N), 2)]
    dis += [f"tc:{i}:{k}" for i in range(inst.N) for k in keys]
    dis += [f"aa:{a}:{b}" for a, b in itertools.combinations(keys, 2)]
    dis += [f"ta:{i}:{k}" for i in range(inst.N) for k in keys]
    worst = None
    for dn in dis:
        best = None
        for on, rows in inst.options(dn).items():
            v = min(slack(inst, r, delta) for r in rows)
            best = v if best is None or v > best else best
        need(best is not None and best >= 0, "disjunction without a satisfied option: " + dn)
        if worst is None or best < worst[1]:
            worst = (dn, best)
    return {"base_rows": nbase, "base_min": float(bmin) if bmin is not None else None,
            "disjunctions": len(dis), "worst": [worst[0], float(worst[1])]}


def main():
    for path in sys.argv[1:]:
        pt = json.load(open(path))
        need(pt.get("exact_point_of_relaxation", True), "input not flagged as a candidate point")
        res = {k: check_kernel(k, pt) for k in ("o20", "kc")}
        m = [F(x) for x in pt["m"]]
        print(os.path.basename(path), "cells", pt["cells"], "signs", pt["signs"], "m", pt["m"],
              "in_rank_cut", M.rank_cut_contains([[m[0], m[0]], [m[1], m[1]]]), res)
    print("EXACT POINT CHECK PASS")


if __name__ == "__main__":
    main()
