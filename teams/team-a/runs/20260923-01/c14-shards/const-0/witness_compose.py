"""witness_compose.py -- exact RELAXATION witness by composition (shard const-0).

Input: a coupled PAIR witness file of witness_pair.py (two T squares + the 14 core centres,
exact rationals).  A third T square (cell, sign, tilt m3) is added; its centre is searched on
a rational grid of its verifier box (discovery), and every candidate is checked EXACTLY with
the byte-identical verifier kernel c14x_verify.Inst for the whole three-square instance:
box rows (B1-B3, all variables incl. core centres), every W2 chain row valid for the boxes,
and for EVERY disjunction (pk for each T square and each side with 0<E<V, tc for each T
square and each of the 14 cores, tt for each pair) some option with all rows satisfied.
Degeneracy of every interval used is asserted (point tilts), so the check is exact.
A PASS is an exact point of the coupled relaxation R14 ^ X14(H) with three T squares:
a relaxation witness, NOT a packing.

Usage: python3 witness_compose.py PAIRFILE CELL3 SIGN3(p|m) M3 GRID > out.json
"""
import json
import os
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R            # noqa: E402
import c14x_tile as TT          # noqa: E402
import c14x_verify as VV        # noqa: E402

pw = json.load(open(sys.argv[1]))
assert pw["coupled"] and pw["EXACT_WITNESS"]
si = pw["si"]
cell3, s3, m3, grid = sys.argv[2], (1 if sys.argv[3] == "p" else -1), Q(sys.argv[4]), int(sys.argv[5])
st = TT.load_structures()[si]
regs = {R.reg_code(r): r for r in R.labeled_regions(st)}
codes = pw["cells"] + [cell3]
rs = [regs[c] for c in codes]
signs = pw["signs"] + [s3]
ms = [Q(x) for x in pw["m"]] + [m3]
vst = VV.structure([tuple(c) for c in VV.orbit_reps()[si]])
inst = VV.Inst(vst, rs, [[str(m), str(m)] for m in ms], signs, coupled=True)
assert not inst.empty
n = len(inst.lo)
old = [Q(x) for x in pw["centres_abs"]]          # layout: T0 x,y, T1 x,y, cores (sorted keys) x,y
N = 3
keys = sorted(vst["cores"])
assert len(old) == 4 + 2 * len(keys)


def full(z3):
    return old[:4] + list(z3) + old[4:]


def check(Z):
    delta = [Z[j] - inst.zeta[j] for j in range(n)]
    if not all(inst.lo[j] <= Z[j] <= inst.hi[j] for j in range(n)):
        return None

    def row_ok(name):
        coef, rho = inst.row(name)
        assert rho[0] == rho[1], ("non-degenerate rhs", name)
        s = Q(0)
        for j, c in coef.items():
            assert c[0] == c[1], ("non-degenerate coefficient", name)
            s += c[0] * delta[j]
        return rho[0] - s
    for a in keys:
        for b in keys:
            for ax in ("x", "y"):
                try:
                    sl = row_ok(f"ch:{ax}:{a}:{b}")
                except AssertionError:
                    continue
                if sl < 0:
                    return None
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
    sat, worst = {}, None
    for dn in disjs:
        good = None
        for on, rws in inst.options(dn).items():
            sls = [row_ok(r) for r in rws]
            if min(sls) >= 0 and (good is None or min(sls) > good[1]):
                good = (on, min(sls))
        if good is None:
            return None
        sat[dn] = good[0]
        worst = good[1] if worst is None else min(worst, good[1])
    return sat, worst, len(disjs)


x0, x1, y0, y1 = inst.lo[4], inst.hi[4], inst.lo[5], inst.hi[5]
best = None
for a in range(grid + 1):
    for b in range(grid + 1):
        z3 = (x0 + (x1 - x0) * Q(a, grid), y0 + (y1 - y0) * Q(b, grid))
        r = check(full(z3))
        if r is not None and (best is None or r[1] > best[1]):
            best = (z3, r[1], r[0], r[2])
out = {"si": si, "cells": codes, "signs": signs, "m": [str(m) for m in ms], "coupled": True,
       "grid": grid, "T3_box": [str(x0), str(x1), str(y0), str(y1)]}
if best is None:
    out["EXACT_WITNESS"] = False
else:
    out.update({"EXACT_WITNESS": True, "min_option_slack": str(best[1]), "min_option_slack_float": float(best[1]),
                "n_disjunctions": best[3], "centres_abs": [str(x) for x in full(best[0])], "options": best[2]})
print(json.dumps(out, indent=0))
