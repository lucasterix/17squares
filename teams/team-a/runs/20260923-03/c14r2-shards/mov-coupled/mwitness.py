"""mwitness.py -- exact RELAXATION witness search for MOVING-hole patterns (shard mov-coupled).
Own code; the design follows const-0's witness_pair.py (round 1, constant structures),
adapted to patterns (load_patterns / elabeled_regions / verifier pattern_structure).

Discovery (floats, labelled): the producer's branch and bound (c14x_tile, decoupled or coupled)
at POINT tilts, stopped at the first LP-feasible leaf; for every disjunction the option with
the largest float slack is chosen, the min-max LP over the chosen rows is re-solved and the
point is rounded to rationals.
Exact part (Fractions, the byte-identical VERIFIER kernel c14x_verify.Inst):
  every variable in the verifier's box; coupled: every W2 chain row the verifier accepts
  holds; for EVERY disjunction (pk:i:S for each non-wall end, tc:i:k for each of the 14
  tokens, no relevance filter, tt:i:j) some option has all rows satisfied, with every
  interval asserted degenerate (point tilts).
PASS = an exact point of R14 ^ X14 restricted to these T squares: NOT a packing.
Usage: mwitness.py SI CODE-CODE SIGNS M1 M2 [coupled]   (prints JSON)"""
import json, os, sys
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R            # noqa: E402
import c14x_tile as TT          # noqa: E402
import c14x_verify as VV        # noqa: E402
from flt_lp import solve        # noqa: E402

def run(si, codes, signs, ms, coupled, nodes=20000):
    TT.COUPLED = coupled
    st = TT.load_patterns()[si]
    regs = {R.reg_code(r): r for r in R.elabeled_regions(st)}
    rs = [regs[c] for c in codes]
    boxes = [(m, m, g) for m, g in zip(ms, signs)]
    rec = {}
    orig = TT.solve_compressed
    def spy(Pp, active, Lb, boxrows, full=False):
        out = orig(Pp, active, Lb, boxrows, full)
        if out[0] is not None and out[0] <= TT.TOL:
            rec["z"], rec["P"] = out[1], Pp
        return out
    TT.solve_compressed = spy
    try:
        status, tree, nn = TT.solve_box(st, rs, boxes, nodes, 0, stop_at_feasible=True)
    finally:
        TT.solve_compressed = orig
    res = {"si": si, "cells": codes, "signs": signs, "m": [str(m) for m in ms], "coupled": coupled,
           "bnb_status": status}
    if status != "feasible":
        return res
    P, z = rec["P"], rec["z"]
    _, L, names, dead, Lb = P._prep
    rows = []
    for dn in names:
        best = None
        for on, rws in L[dn]:
            v = max(sum(a * zz for a, zz in zip(x[2][0], z)) - x[2][1] for x in rws)
            if best is None or v < best[0]:
                best = (v, on, rws)
        rows += [x[2] for x in best[2]]
    rows += [x[2] for x in Lb]
    n = P.n
    for j in range(n):
        e = [0.0] * n; e[j] = 1.0; rows.append((e, float(P.hw[j])))
        e = [0.0] * n; e[j] = -1.0; rows.append((e, float(P.hw[j])))
    val, z2, _ = solve(rows, n)
    res["float_minmax_slack"] = -val
    Zabs = [P.zeta[j] + Q(z2[j]).limit_denominator(10 ** 9) for j in range(n)]
    res["centres_abs"] = [str(x) for x in Zabs]
    res.update(check(si, rs, ms, signs, coupled, Zabs))
    return res

def check(si, rs, ms, signs, coupled, Zabs):
    vst = VV.pattern_structure(VV.moving_patterns()[si])
    inst = VV.Inst(vst, rs, [[str(m), str(m)] for m in ms], signs, coupled=coupled)
    assert not inst.empty
    n = len(inst.lo)
    assert len(Zabs) == n
    delta = [Zabs[j] - inst.zeta[j] for j in range(n)]
    box_ok = all(inst.lo[j] <= Zabs[j] <= inst.hi[j] for j in range(n))
    def row_ok(name):
        coef, rho = inst.row(name)
        assert rho[0] == rho[1], ("non-degenerate rhs", name)
        s = Q(0)
        for j, c in coef.items():
            assert c[0] == c[1], ("non-degenerate coefficient", name)
            s += c[0] * delta[j]
        sl = rho[0] - s
        return sl >= 0, sl
    N = len(rs)
    disjs = []
    for i in range(N):
        for side in "LRBT":
            if inst.valid_end(i, side) is not None:
                disjs.append(f"pk:{i}:{side}")
        for key in sorted(vst["cores"]):
            disjs.append(f"tc:{i}:{key}")
    for i in range(N):
        for j in range(i + 1, N):
            disjs.append(f"tt:{i}:{j}")
    chain_ok, nchain = True, 0
    if coupled:
        ks = sorted(vst["cores"])
        for a in ks:
            for b in ks:
                if a == b:
                    continue
                for ax in ("x", "y"):
                    try:
                        ok, sl = row_ok(f"ch:{ax}:{a}:{b}")
                    except AssertionError:
                        continue
                    nchain += 1
                    chain_ok &= ok
    sat, worst = {}, None
    for dn in disjs:
        good = None
        for on, rws in inst.options(dn).items():
            oks = [row_ok(r) for r in rws]
            if all(o for o, _ in oks):
                sl = min(s for _, s in oks)
                if good is None or sl > good[1]:
                    good = (on, sl)
        sat[dn] = good[0] if good else None
        if good is not None:
            worst = good[1] if worst is None else min(worst, good[1])
    unsat = [d for d, o in sat.items() if o is None]
    return {"n_disjunctions": len(disjs), "n_chain_rows": nchain, "unsatisfied": unsat,
            "box_ok": box_ok, "chain_ok": chain_ok,
            "min_option_slack": str(worst) if worst is not None else None, "options": sat,
            "EXACT_WITNESS": bool(box_ok and chain_ok and not unsat)}

if __name__ == "__main__":
    si = int(sys.argv[1]); codes = sys.argv[2].split("-")
    signs = [1 if c == "p" else -1 for c in sys.argv[3]]
    ms = [Q(x) for x in sys.argv[4:4 + len(codes)]]
    coupled = len(sys.argv) > 4 + len(codes) and sys.argv[4 + len(codes)] == "coupled"
    print(json.dumps(run(si, codes, signs, ms, coupled), indent=0))
