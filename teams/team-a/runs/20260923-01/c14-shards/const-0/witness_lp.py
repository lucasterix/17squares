"""witness_lp.py -- exact RELAXATION witness by option selection + LP (shard const-0).

All rows are the byte-identical VERIFIER's rows (c14x_verify.Inst.row), in the verifier's
centred variables.  Discovery (floats): start from a guess (a coupled pair witness for the
first two T squares and their cores, the third T square at its box centre, or given
centres), choose for every disjunction the option with the largest float slack at the
current point, solve the float min-max LP (flt_lp.solve) over the chosen rows + all W2 chain
rows valid for the boxes + the box rows, and repeat a few times.  The final point is rounded
to rationals and checked EXACTLY (Fractions, degenerate intervals asserted): box, chain rows,
and some fully satisfied option in EVERY disjunction (pk each side with 0<E<V, tc each of the
14 cores, tt each pair).  A PASS is an exact point of the coupled relaxation R14 ^ X14(H) with
these T squares at these point tilts: a relaxation witness, NOT a packing.

Usage: python3 witness_lp.py PAIRFILE CELL3 SIGN3 M3 [ITERS] > out.json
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
from flt_lp import solve        # noqa: E402

pw = json.load(open(sys.argv[1]))
assert pw["coupled"] and pw["EXACT_WITNESS"]
si = pw["si"]
cell3, s3, m3 = sys.argv[2], (1 if sys.argv[3] == "p" else -1), Q(sys.argv[4])
iters = int(sys.argv[5]) if len(sys.argv) > 5 else 6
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
N = 3
keys = sorted(vst["cores"])
old = [Q(x) for x in pw["centres_abs"]]
Z = old[:4] + [inst.zeta[4], inst.zeta[5]] + old[4:]

ROWS = {}


def row(name):
    if name not in ROWS:
        coef, rho = inst.row(name)
        assert rho[0] == rho[1], ("non-degenerate rhs", name)
        for c in coef.values():
            assert c[0] == c[1], ("non-degenerate coefficient", name)
        ROWS[name] = ({j: c[0] for j, c in coef.items()}, rho[0])
    return ROWS[name]


chains = []
for a in keys:
    for b in keys:
        for ax in ("x", "y"):
            try:
                row(f"ch:{ax}:{a}:{b}")
                chains.append(f"ch:{ax}:{a}:{b}")
            except AssertionError:
                pass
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
OPTS = {dn: inst.options(dn) for dn in disjs}


def slack(name, delta):
    coef, rho = row(name)
    return rho - sum(c * delta[j] for j, c in coef.items())


def choose(delta, exact=False):
    ch = {}
    for dn in disjs:
        best = None
        for on, rws in OPTS[dn].items():
            v = min(slack(r, delta) for r in rws)
            if best is None or v > best[0]:
                best = (v, on)
        ch[dn] = best
    return ch


delta = [float(Z[j] - inst.zeta[j]) for j in range(n)]
hist = []
for it in range(iters):
    ch = choose(delta)
    rows = []
    for dn, (v, on) in ch.items():
        for r in OPTS[dn][on]:
            coef, rho = row(r)
            a = [0.0] * n
            for j, c in coef.items():
                a[j] = float(c)
            rows.append((a, float(rho)))
    for r in chains:
        coef, rho = row(r)
        a = [0.0] * n
        for j, c in coef.items():
            a[j] = float(c)
        rows.append((a, float(rho)))
    for j in range(n):
        e = [0.0] * n
        e[j] = 1.0
        rows.append((e, float(inst.hw[j])))
        e = [0.0] * n
        e[j] = -1.0
        rows.append((e, float(inst.hw[j])))
    val, z, _ = solve(rows, n)
    hist.append(-val)
    delta = z
    if -val > 1e-7:
        break
# exact check
dq = [Q(x).limit_denominator(10 ** 9) for x in delta]
Zabs = [inst.zeta[j] + dq[j] for j in range(n)]
dq = [Zabs[j] - inst.zeta[j] for j in range(n)]
box_ok = all(inst.lo[j] <= Zabs[j] <= inst.hi[j] for j in range(n))
chain_ok = all(slack(r, dq) >= 0 for r in chains)
ch = choose(dq)
unsat = [dn for dn, (v, on) in ch.items() if v < 0]
worst = min(v for v, on in ch.values())
out = {"si": si, "cells": codes, "signs": signs, "m": [str(m) for m in ms], "coupled": True,
       "lp_slack_history": hist, "box_ok": box_ok, "chain_ok": chain_ok, "n_chain_rows": len(chains),
       "n_disjunctions": len(disjs), "unsatisfied": unsat, "min_option_slack": str(worst),
       "min_option_slack_float": float(worst),
       "EXACT_WITNESS": bool(box_ok and chain_ok and not unsat)}
if out["EXACT_WITNESS"]:
    out["centres_abs"] = [str(x) for x in Zabs]
    out["options"] = {dn: on for dn, (v, on) in ch.items()}
print(json.dumps(out, indent=0))
