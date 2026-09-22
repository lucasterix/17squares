"""Full exact run: 256 nodes x (1 I1 + 32 I2) certificates, all replayed exactly over K."""
import sys, json, time, itertools, hashlib
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal')
import numpy as np
from setup import (ROWS, NV, IL, N, FIXED_ROWS, FREE_PAIRS, MULTI, BRANCH_ROWS, angles_of, A)
from lpdisc import solve_I1, solve_I2
import exactcert as E
import kexact as K
from kexact import ZERO, ONE, kc, ksign

COLS = {k: E.dense_col(ROWS[k][1]) for k in range(len(ROWS))}
eL = [ZERO]*NV; eL[IL] = ONE
mEL = [-v for v in eL]
BIN = [p for p in FREE_PAIRS if len(MULTI[p]) == 2]
QUAD = [p for p in FREE_PAIRS if len(MULTI[p]) == 4]

def run_node(bits, log):
    rs = list(FIXED_ROWS)
    for p, b in zip(BIN, bits): rs += BRANCH_ROWS[(p, MULTI[p][b])]
    rs = sorted(set(rs))
    J = angles_of(rs)
    out = {"bits": list(bits), "A_size": len(rs), "A_rows": rs, "J": J, "certs": {}}
    # ---- I1
    ok, lam, sup, r = solve_I1(rs)
    assert ok, f"LP I1 infeasible at node {bits} (status {r.status})"
    cols = [COLS[k] for k in sup]
    sol = E.ksolve(cols, eL)
    assert sol is not None, f"exact I1 system inconsistent at {bits}"
    x, rank, _ = sol
    bad = E.verify(cols, x, eL)
    sg = [ksign(v) for v in x]
    fres = float(np.abs(A[:, sup] @ np.array([K.kf(v) for v in x]) - np.eye(NV)[IL]).max())
    assert not bad, f"I1 exact identity FAILED at {bits}, components {bad}"
    assert min(sg) >= 1, f"I1 nonnegativity FAILED at {bits}: signs {sg}"
    out["certs"]["I1"] = {"support": sup, "rank": rank, "nneg": True, "min_sign": min(sg),
                          "float_resid": fres, "sum_float": sum(K.kf(v) for v in x)}
    # ---- I2
    for j in J:
        for s in (1, -1):
            ok2, mu, rho, sup2, r2 = solve_I2(rs, j, s)
            assert ok2, f"LP I2 infeasible node {bits} j={j} s={s}"
            cols2 = [COLS[k] for k in sup2] + [mEL]
            tgt = [ZERO]*NV; tgt[3*j+2] = kc(-s)
            sol2 = E.ksolve(cols2, tgt)
            assert sol2 is not None, f"exact I2 system inconsistent node {bits} j={j} s={s}"
            x2, rank2, _ = sol2
            bad2 = E.verify(cols2, x2, tgt)
            sg2 = [ksign(v) for v in x2]
            assert not bad2, f"I2 exact identity FAILED node {bits} j={j} s={s}, comps {bad2}"
            assert min(sg2) >= 0, f"I2 nonnegativity FAILED node {bits} j={j} s={s}: {sg2}"
            assert min(sg2[:-1]) >= 1, f"I2 mu zero in support node {bits} j={j} s={s}"
            out["certs"][f"I2_{j}_{s}"] = {"support": sup2, "rank": rank2,
                                           "rho_sign": sg2[-1], "rho_float": K.kf(x2[-1]),
                                           "min_mu_sign": min(sg2[:-1])}
    return out

if __name__ == "__main__":
    lo, hi, outfile = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    allbits = list(itertools.product(*[range(2)]*len(BIN)))
    done = []
    t0 = time.time()
    for idx in range(lo, hi):
        bits = allbits[idx]
        r = run_node(bits, None)
        r["node_index"] = idx
        done.append(r)
        print(f"node {idx:3d} bits={''.join(map(str,bits))} |A|={r['A_size']} "
              f"I1sup={len(r['certs']['I1']['support'])} certs={len(r['certs'])} "
              f"t={time.time()-t0:.1f}s", flush=True)
    json.dump(done, open(outfile, "w"))
    print(f"DONE {hi-lo} nodes, {sum(len(d['certs']) for d in done)} certificates, "
          f"{time.time()-t0:.1f}s", flush=True)
