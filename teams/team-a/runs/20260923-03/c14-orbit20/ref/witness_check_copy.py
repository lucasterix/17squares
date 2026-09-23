"""witness_check.py -- EXACT replay of a relaxation witness file (shard const-0).

No floats.  Rebuilds the byte-identical verifier's instance c14x_verify.Inst for the
witness's structure, cells, signs and POINT tilts (coupled or decoupled), and checks with
Fractions:
  (1) every variable (T centres; in coupled mode also the 14 core centres) lies in the
      verifier's box [lo, hi]                                  (rows B1-B3, W14 boxes);
  (2) coupled mode: every W2 chain row ch:ax:a:b that the verifier accepts for these boxes
      holds;
  (3) the disjunction list is complete: pk:i:S for each T square and each side S whose end E
      has 0 < E < V, tc:i:kl for each T square and each of the 14 occupied cells, tt:i:j for
      each pair; for each of them the option recorded in the file has ALL its rows
      satisfied (sum_j c_j delta_j <= rho, delta = centre - verifier zeta), where every
      coefficient and right-hand side interval is asserted to be degenerate.
Why this blocks every certificate: for any tilt box containing these tilts, the verifier's
rows are enclosures valid at these tilts, the variable box contains this point, and a Farkas
leaf on the branch of the recorded options would give -sum|S_j|hw_j <= sum y rho, contradicting
its defining inequality.  So no job whose initial boxes contain these tilts can be complete.
Usage: python3 witness_check.py FILE [FILE ...]"""
import json
import os
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_verify_copy as VV        # noqa: E402

LAB = {"0": "0", "1": "1", "2": "2", "B": "B"}


def region(si_struct, code):
    # labelled region (ix, lx, iy, ly) from the 4-character code used in job names
    return (int(code[0]), code[1], int(code[2]), code[3])


def check(path):
    w = json.load(open(path))
    si = w["si"]
    vst = VV.structure([tuple(c) for c in VV.orbit_reps()[si]])
    rs = [region(vst, c) for c in w["cells"]]
    ms = [Q(x) for x in w["m"]]
    inst = VV.Inst(vst, rs, [[str(m), str(m)] for m in ms], w["signs"], coupled=w["coupled"])
    assert not inst.empty
    Z = [Q(x) for x in w["centres_abs"]]
    n = len(inst.lo)
    assert len(Z) == n, ("variable count", len(Z), n)
    assert all(inst.lo[j] <= Z[j] <= inst.hi[j] for j in range(n)), "box"
    delta = [Z[j] - inst.zeta[j] for j in range(n)]

    def sl(name):
        coef, rho = inst.row(name)
        assert rho[0] == rho[1], ("non-degenerate rhs", name)
        s = Q(0)
        for j, c in coef.items():
            assert c[0] == c[1], ("non-degenerate coefficient", name)
            s += c[0] * delta[j]
        return rho[0] - s
    keys = sorted(vst["cores"])
    nch = 0
    if w["coupled"]:
        for a in keys:
            for b in keys:
                for ax in ("x", "y"):
                    try:
                        v = sl(f"ch:{ax}:{a}:{b}")
                    except AssertionError:
                        continue
                    assert v >= 0, ("chain row violated", ax, a, b)
                    nch += 1
    N = len(rs)
    disjs = []
    for i in range(N):
        for side in "LRBT":
            if inst.valid_end(i, side) is not None:
                disjs.append(f"pk:{i}:{side}")
        for key in keys:
            disjs.append(f"tc:{i}:{key}")
    for i in range(N):
        for j in range(i + 1, N):
            disjs.append(f"tt:{i}:{j}")
    rec = w.get("options")
    if rec is not None:
        assert set(disjs) == set(rec), "disjunction list differs"
    worst = None
    for dn in disjs:
        opts = inst.options(dn)
        if rec is not None:
            on = rec[dn]
            v = min(sl(r) for r in opts[on])
        else:
            # no recorded option (e.g. a witness mapped by a symmetry): take the best option
            v, on = max((min(sl(r) for r in rws), o) for o, rws in opts.items())
        assert v >= 0, ("option violated", dn, on, float(v))
        worst = v if worst is None else min(worst, v)
    print(os.path.basename(path), "si", si, "cells", w["cells"], "signs", w["signs"], "coupled", w["coupled"],
          "disjunctions", len(disjs), "chain rows", nch, "min slack %.3e" % float(worst), "WITNESS PASS")


for p in sys.argv[1:]:
    check(p)
