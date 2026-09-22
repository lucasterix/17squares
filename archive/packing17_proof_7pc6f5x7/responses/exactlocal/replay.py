"""STANDALONE REPLAY of every certificate, from the stored supports only.

Rebuilds K = Q[t]/(P_t) and the whole configuration from scratch, re-solves each
stored support exactly, re-verifies all 52 component identities exactly, re-decides
every multiplier sign by sound interval bisection, and prints coverage counts.
Also produces certified RATIONAL upper bounds for sum(lambda) and for
M = max over all (B,j,s) of sum(mu), by outward interval Horner on an isolating
interval of t0 (this is the constant M of the steering lemma).
"""
import sys, json, time, itertools
from fractions import Fraction as F
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal')
import kexact as K
from kexact import ZERO, ONE, kc, ksign, _RS
import exactcert as E
from setup import ROWS, NV, IL, FIXED_ROWS, FREE_PAIRS, MULTI, BRANCH_ROWS, angles_of

COLS = {k: E.dense_col(ROWS[k][1]) for k in range(len(ROWS))}
eL = [ZERO]*NV; eL[IL] = ONE
mEL = [-v for v in eL]
BIN = [p for p in FREE_PAIRS if len(MULTI[p]) == 2]
QUAD = [p for p in FREE_PAIRS if len(MULTI[p]) == 4]

def upper_bound(kel, extra_refine=40):
    """certified rational UPPER bound for the real number kel(t0)."""
    c = list(reversed(kel.coeffs_asc()))
    for _ in range(extra_refine):
        lo, hi = _RS._ih(c, _RS.a, _RS.b)
        if hi - lo < F(1, 10**6): return hi
        _RS.refine()
    return hi

def main():
    data = []
    for f in ("certs_A.json", "certs_B.json"):
        data += json.load(open('/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal/' + f))
    data.sort(key=lambda d: d["node_index"])
    nodes_done = len(data)
    t0 = time.time()
    nI1 = nI2 = 0; sumlam_max = F(0); M_max = F(0); worst = None
    Jall = set(); Asizes = set(); rhozero = 0
    for d in data:
        bits = tuple(d["bits"])
        rs = list(FIXED_ROWS)
        for p, b in zip(BIN, bits): rs += BRANCH_ROWS[(p, MULTI[p][b])]
        rs = sorted(set(rs))
        assert rs == d["A_rows"], "stored atom set does not match the node"
        J = angles_of(rs); assert J == d["J"]
        Jall.add(tuple(J)); Asizes.add(len(rs))
        # I1
        sup = d["certs"]["I1"]["support"]
        assert set(sup) <= set(rs), "I1 support leaves the node's atom set"
        cols = [COLS[k] for k in sup]
        sol = E.ksolve(cols, eL); assert sol is not None
        x = sol[0]
        assert not E.verify(cols, x, eL), "I1 identity failed"
        sgs = [ksign(v) for v in x]; assert min(sgs) >= 1, "I1 lambda not > 0"
        tot = x[0]
        for v in x[1:]: tot = tot + v
        sumlam_max = max(sumlam_max, upper_bound(tot))
        nI1 += 1
        # I2
        for j in J:
            for s in (1, -1):
                key = f"I2_{j}_{s}"
                sup2 = d["certs"][key]["support"]
                assert set(sup2) <= set(rs), "I2 support leaves the node's atom set"
                cols2 = [COLS[k] for k in sup2] + [mEL]
                tgt = [ZERO]*NV; tgt[3*j+2] = kc(-s)
                sol2 = E.ksolve(cols2, tgt); assert sol2 is not None
                x2 = sol2[0]
                assert not E.verify(cols2, x2, tgt), f"I2 identity failed {bits} {j} {s}"
                sg2 = [ksign(v) for v in x2]
                assert min(sg2[:-1]) >= 1, "I2 mu not > 0"
                assert sg2[-1] >= 0, "I2 rho negative"
                if sg2[-1] == 0: rhozero += 1
                tot2 = x2[0]
                for v in x2[1:-1]: tot2 = tot2 + v
                ub = upper_bound(tot2)
                if ub > M_max: M_max, worst = ub, (list(bits), j, s)
                nI2 += 1
        if d["node_index"] % 32 == 0:
            print(f"  replayed node {d['node_index']:3d}  ({time.time()-t0:.0f}s)", flush=True)
    print("\n================ REPLAY SUMMARY ================")
    print(f"nodes replayed        : {nodes_done} / 256")
    print(f"I1 certificates       : {nI1}")
    print(f"I2 certificates       : {nI2}   (expected {nodes_done*32})")
    print(f"total certificates    : {nI1+nI2}")
    print(f"distinct |A_sigma|    : {sorted(Asizes)}")
    print(f"distinct J sets       : {Jall}")
    print(f"rho = 0 occurrences   : {rhozero}")
    print(f"certified sum(lambda) <= {sumlam_max}  ~ {float(sumlam_max):.9f}")
    print(f"certified M = max sum(mu) <= {M_max}  ~ {float(M_max):.6f}   attained near {worst}")
    nass = 1
    for p in FREE_PAIRS: nass *= len(MULTI[p])
    cover = nodes_done * (4 if QUAD else 1)
    print(f"\nCOVERAGE: nodes {nodes_done}/256, assignments covered {cover}/{nass}")
    json.dump({"nodes": nodes_done, "I1": nI1, "I2": nI2, "total_certs": nI1+nI2,
               "sum_lambda_ub": str(sumlam_max), "M_ub": str(M_max), "M_ub_float": float(M_max),
               "assignments_covered": cover, "assignments_total": nass,
               "A_sizes": sorted(Asizes), "J": sorted(Jall)[0], "rho_zero_count": rhozero},
              open('/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal/replay_summary.json','w'), indent=1)
main()
