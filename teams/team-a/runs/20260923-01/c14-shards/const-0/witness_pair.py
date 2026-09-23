"""witness_pair.py -- exact RELAXATION witness search (shard const-0).

Discovery part (floats): the producer's branch and bound (c14x_tile.bnb, decoupled or coupled)
at POINT tilts, stopped at the first LP-feasible leaf; its centred point z is recorded.
For every disjunction the option with the largest float slack at z is chosen, and the float
min-max LP (flt_lp.solve) over the chosen rows plus the box rows is re-solved to push z into
the interior.  z is rounded to rationals.

Exact part (Fractions, the byte-identical VERIFIER's kernel c14x_verify.Inst, not the
producer's rows): with the absolute point Z = zeta_prod + z,
  - every variable lies in the verifier's box [lo, hi]  (rows B1-B3),
  - for EVERY disjunction of the relaxation -- pk:i:S for each T square and each side S whose
    end E satisfies 0 < E < V, tt:i:j for each pair, tc:i:kl for each T square and each of the
    14 occupied cells (all of them, no relevance filter) -- some option has all its rows
    satisfied exactly: sum_j c_j delta_j <= rho with delta = Z - zeta_verifier, where every
    interval used is checked to be degenerate (point tilts), so the check is exact.
A PASS is an exact point of the relaxation R14 ^ X14(H) restricted to these T squares (a
relaxation witness, NOT a packing).  It shows that the corresponding job can never be
completed by the certificate method at those tilts.

Usage: python3 witness_pair.py SI CODES SIGNS M1/.. M2/.. [coupled] > out.json
  e.g. 20 0101-0101 pp 3395843/10240000 21826889/60000000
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

si = int(sys.argv[1])
codes = sys.argv[2].split("-")
signs = [1 if c == "p" else -1 for c in sys.argv[3]]
ms = [Q(x) for x in sys.argv[4:4 + len(codes)]]
coupled = len(sys.argv) > 4 + len(codes) and sys.argv[4 + len(codes)] == "coupled"
TT.COUPLED = coupled
st = TT.load_structures()[si]
regs = {R.reg_code(r): r for r in R.labeled_regions(st)}
rs = [regs[c] for c in codes]
boxes = [(m, m, g) for m, g in zip(ms, signs)]

# ---------------- discovery: record the LP point of the feasible leaf
rec = {}
orig = TT.solve_compressed


def spy(Pp, active, Lb, boxrows, full=False):
    out = orig(Pp, active, Lb, boxrows, full)
    if out[0] is not None and out[0] <= TT.TOL:
        rec["z"], rec["P"] = out[1], Pp
    return out


TT.solve_compressed = spy
status, tree, nn = TT.solve_box(st, rs, boxes, int(os.environ.get("WIT_NODES", "20000")), 0, stop_at_feasible=True)
res = {"si": si, "cells": codes, "signs": signs, "m": [str(m) for m in ms], "coupled": coupled,
       "bnb_status": status}
if status != "feasible":
    print(json.dumps(res))
    sys.exit(0)
P, z = rec["P"], rec["z"]
_, L, names, dead, Lb = P._prep
chosen = {}
rows = []
for dn in names:
    best = None
    for on, rws in L[dn]:
        v = max(sum(a * zz for a, zz in zip(x[2][0], z)) - x[2][1] for x in rws)
        if best is None or v < best[0]:
            best = (v, on, rws)
    chosen[dn] = best[1]
    rows += [x[2] for x in best[2]]
rows += [x[2] for x in Lb]
n = P.n
for j in range(n):
    e = [0.0] * n
    e[j] = 1.0
    rows.append((e, float(P.hw[j])))
    e = [0.0] * n
    e[j] = -1.0
    rows.append((e, float(P.hw[j])))
val, z2, _ = solve(rows, n)
res["float_minmax_slack"] = -val
Zabs = [P.zeta[j] + Q(z2[j]).limit_denominator(10 ** 9) for j in range(n)]

# ---------------- exact check with the verifier's kernel
vst = VV.structure([tuple(c) for c in VV.orbit_reps()[si]])
inst = VV.Inst(vst, rs, [[str(m), str(m)] for m in ms], signs, coupled=coupled)
assert not inst.empty
delta = [Zabs[j] - inst.zeta[j] for j in range(n)]
box_ok = all(inst.lo[j] <= Zabs[j] <= inst.hi[j] for j in range(n))
minslack = [None]


def row_ok(name):
    coef, rho = inst.row(name)
    assert rho[0] == rho[1], ("non-degenerate rhs", name)
    s = Q(0)
    for j, c in coef.items():
        assert c[0] == c[1], ("non-degenerate coefficient", name)
        s += c[0] * delta[j]
    sl = rho[0] - s
    return sl >= 0, sl


disjs = []
N = len(rs)
for i in range(N):
    for side in "LRBT":
        if inst.valid_end(i, side) is not None:
            disjs.append(f"pk:{i}:{side}")
    for key in sorted(vst["cores"]):
        disjs.append(f"tc:{i}:{key}")
for i in range(N):
    for j in range(i + 1, N):
        disjs.append(f"tt:{i}:{j}")
chain_ok = True
if coupled:
    # every W2 chain row that is valid for these boxes must hold as well
    ks = sorted(vst["cores"])
    for a in ks:
        for b in ks:
            for ax in ("x", "y"):
                try:
                    ok, sl = row_ok(f"ch:{ax}:{a}:{b}")
                except AssertionError:
                    continue            # chain row not applicable to these boxes
                chain_ok &= ok
sat = {}
worst = None
for dn in disjs:
    opts = inst.options(dn)
    good = None
    for on, rws in opts.items():
        oks = [row_ok(r) for r in rws]
        if all(o for o, _ in oks):
            sl = min(s for _, s in oks)
            if good is None or sl > good[1]:
                good = (on, sl)
    sat[dn] = good[0] if good else None
    if good is not None:
        worst = good[1] if worst is None else min(worst, good[1])
res["n_disjunctions"] = len(disjs)
res["unsatisfied"] = [d for d, o in sat.items() if o is None]
res["box_ok"] = box_ok
res["chain_ok"] = chain_ok
res["min_option_slack"] = str(worst) if worst is not None else None
res["centres_abs"] = [str(x) for x in Zabs]
res["options"] = sat
res["EXACT_WITNESS"] = bool(box_ok and chain_ok and not res["unsatisfied"])
print(json.dumps(res, indent=0))
