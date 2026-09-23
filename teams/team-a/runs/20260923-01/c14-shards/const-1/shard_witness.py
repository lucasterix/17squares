"""shard_witness.py (shard const-1, NEW).  Exact feasible points of the relaxation
R14 ^ X14 (DECOUPLED mode, the rows of C14X.md s3) at point tilts.

Stage 1 (FLOAT DISCOVERY): for the job (si, regions, signs), take the first F-domain initial
box whose centre tilt the producer's c14x_tile.center_feasible reports LP-feasible; capture
the producer LP point there; re-solve the min-max-violation LP (flt_lp) on the rows of the
options satisfied at that point to get a point with a positive margin.
Stage 2 (EXACT, independent rows): round the point to rationals and check it with the
VERIFIER's row constructors (c14x_verify.Inst, its own structure and tilt code) at the
point tilt box [m, m]: the variable box (B1)-(B3) and, for EVERY disjunction of the relaxation
-- pk:i:side for every end that is a valid window end, tt:i:j for every pair, tc:i:key for
EVERY one of the 14 occupied cells -- at least one option all of whose rows hold, each row
evaluated conservatively (sum_j max(c_lo d_j, c_hi d_j) <= rhs_lo).
A pass is an exact certificate that the decoupled relaxation is FEASIBLE at those tilts,
hence no decoupled job containing that tilt tuple can ever be complete.  It is NOT a packing.
Usage: python3 shard_witness.py si 'REGIONS_JSON' 'SIGNS_JSON' [OUT.json]
"""
import itertools
import json
import os
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_tile as TT          # noqa: E402  (float discovery only)
import c14x_run as R            # noqa: E402
import c14x_verify as VF        # noqa: E402  (exact check)
from flt_lp import solve        # noqa: E402

TOLV = 1e-9


def discover(si, regs, sg, coupled=False):
    TT.COUPLED = coupled
    st = TT.load_structures()[si]
    ss = {r["job"]: r for r in json.load(open(os.path.join(HERE, "certs", "singles_summary.json")))}
    fl = [[b[0] for b in ss[R.job_name("singles", si, (regs[q],), (sg[q],))]["open"]] for q in range(len(regs))]
    cap = {}
    orig = TT.solve_compressed

    def spy(Pp, active, Lb, boxrows, full=False):
        out = orig(Pp, active, Lb, boxrows, full)
        cap["P"], cap["z"] = Pp, out[1]
        return out
    TT.solve_compressed = spy
    cand = list(itertools.product(*fl))
    fb = os.environ.get("WITNESS_BOX")          # optional: explicit box (JSON [[m0,m1],...])
    if fb:
        cand = [json.loads(fb)]
    try:
        for b in cand:
            box = [(Q(x[0]), Q(x[1])) for x in b]
            mids = [(a + c) / 2 for a, c in box]
            cap.clear()
            if TT.center_feasible(st, regs, sg, box, 3000):
                return st, mids, cap["P"], cap["z"]
    finally:
        TT.solve_compressed = orig
    return None


def improve(P, z):
    """rows of the options satisfied at z (+ the box rows); min-max-violation LP."""
    n = P.n
    TT.HWF = P.hw
    rows = []
    for name, opts in P.disj:
        best = None
        for on, rws in opts:
            v = max(sum(a * zz for a, zz in zip(TT.lin(r, n)[0], z)) - TT.lin(r, n)[1] for rn, r in rws)
            if best is None or v < best[0]:
                best = (v, rws)
        rows += [TT.lin(r, n) for rn, r in best[1]]
    rows += [TT.lin(r, n) for rn, r in getattr(P, "base", [])]      # coupled mode: W2 chain rows
    for j in range(n):
        e = [0.0] * n
        e[j] = 1.0
        rows.append((e, float(P.hw[j])))
        e = [0.0] * n
        e[j] = -1.0
        rows.append((e, float(P.hw[j])))
    val, z2, y = solve(rows, n)
    return val, z2


def exact_check(si, regs, sg, mids, absx, coupled=False, chain_names=()):
    reps = VF.orbit_reps()
    st = VF.structure([tuple(c) for c in reps[si]])
    boxes = [[str(m), str(m)] for m in mids]
    inst = VF.Inst(st, regs, boxes, sg, coupled=coupled)
    assert not inst.empty
    N = len(regs)
    nv = len(inst.lo)
    assert len(absx) == nv
    for j in range(nv):
        assert inst.lo[j] <= absx[j] <= inst.hi[j], ("variable box", j)
    delta = [absx[j] - inst.zeta[j] for j in range(nv)]

    def holds(rowname):
        coef, rhs = inst.row(rowname)
        lhs = sum(max(c[0] * delta[j], c[1] * delta[j]) for j, c in coef.items())
        return lhs <= rhs[0], rhs[0] - lhs
    names = []
    for i in range(N):
        for side in "LRBT":
            if inst.valid_end(i, side) is not None:
                names.append(f"pk:{i}:{side}")
    for i in range(N):
        for j in range(i + 1, N):
            names.append(f"tt:{i}:{j}")
    for i in range(N):
        for key in sorted(st["cores"]):
            names.append(f"tc:{i}:{key}")
    chosen = {}
    minmarg = None
    if coupled:                                # every chain row the VERIFIER accepts (not only the producer's list)
        acc = []
        for ax in "xy":
            for a in sorted(st["cores"]):
                for b in sorted(st["cores"]):
                    if a == b:
                        continue
                    try:
                        inst.row(f"ch:{ax}:{a}:{b}")
                    except AssertionError:
                        continue
                    acc.append(f"ch:{ax}:{a}:{b}")
        missing = sorted(set(acc) - set(chain_names))
        print("verifier-acceptable chain rows:", len(acc), "producer list:", len(chain_names), "extra checked:", len(missing))
        chain_names = sorted(set(acc) | set(chain_names))
    for cn in chain_names:                     # coupled mode: every W2 chain row must hold
        h, m = holds(cn)
        if not h:
            return False, cn, None, None
        minmarg = m if minmarg is None else min(minmarg, m)
    for dn in names:
        ok = None
        for on, rows in inst.options(dn).items():
            res = [holds(r) for r in rows]
            if all(h for h, m in res):
                marg = min(m for h, m in res)
                if ok is None or marg > ok[1]:
                    ok = (on, marg)
        if ok is None:
            return False, dn, None, None
        chosen[dn] = [ok[0], str(ok[1])]
        minmarg = ok[1] if minmarg is None else min(minmarg, ok[1])
    return True, chosen, minmarg, len(names)


def main():
    si = int(sys.argv[1])
    regs = [tuple(r) for r in json.loads(sys.argv[2])]
    sg = json.loads(sys.argv[3])
    coupled = "--coupled" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--coupled"]
    sys.argv = [sys.argv[0]] + args
    d = discover(si, regs, sg, coupled)
    if d is None:
        print("no feasible initial-box centre found")
        return
    st, mids, P, z = d
    val, z2 = improve(P, z)
    print("float margin of improved point:", -val)
    absx = [Q(P.zeta[j]) + Q(z2[j]).limit_denominator(10 ** 9) for j in range(P.n)]
    chains = [rn for rn, r in getattr(P, "base", [])]
    ok, info, minmarg, nd = exact_check(si, regs, sg, mids, absx, coupled, chains)
    job = R.job_name(("c" if coupled else "") + ("triples" if len(regs) == 3 else "pairs"), si, regs, sg)
    if not ok:
        print("EXACT CHECK FAILED at disjunction", info)
        return
    print(f"WITNESS PASS {job}: tilts m={[str(m) for m in mids]}, {nd} disjunctions, min exact margin {float(minmarg):.3e}")
    rec = {"job": job, "si": si, "regions": [list(r) for r in regs], "signs": sg, "mode": "coupled" if coupled else "decoupled",
           "chain_rows_checked": chains,
           "m": [str(m) for m in mids], "centres": [str(x) for x in absx], "options": info,
           "min_margin": str(minmarg)}
    if len(sys.argv) > 4:
        json.dump(rec, open(sys.argv[4], "w"), indent=0)


if __name__ == "__main__":
    main()
