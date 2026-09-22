#!/usr/bin/env python
"""Exact/rigorous measure computations for the scope accounting, plus a Monte-Carlo
   estimate of the residual (hard-core) measure rho."""
from fractions import Fraction as F
import sys, math
import numpy as np

def exact_bounds(Lstr, n=17):
    L = F(Lstr)
    # E1: containment.  Every admissible packing has every centre in [1/2, L-1/2]^2
    # (Lemma CONT with w(theta) >= 1).  Complement measure per coordinate: (L-1)/L.
    A = ((L - 1) / L) ** (2 * n)
    # E2: hard core.  Partition the reduced box [1/2,L-1/2]^2 (side L-1) into m x m
    # half-open cells; if the cell diameter is < 1, two centres in one cell are at
    # distance < 1, hence their squares overlap (Lemma DIST).
    best = None
    for m in range(2, 40):
        side = (L - 1) / m
        if side * side * 2 >= 1:      # diameter^2 = 2*side^2 must be < 1
            continue
        cells = m * m
        if cells < n:
            continue
        B = F(1)
        for k in range(n):
            B *= (1 - F(k, cells))
        if best is None or B < best[0]:
            best = (B, m, side)
    B, m, side = best
    rho_up = A * B
    return dict(L=L, A=A, B=B, m=m, side=side, rho_up=rho_up)

def mc_rho(L, n=17, trials=200_000_000, batch=200_000, seed=12345):
    """Monte-Carlo estimate of P(17 iid uniform centres in the reduced box are
       pairwise at distance >= 1)  --- HEURISTIC (statistical)."""
    rng = np.random.default_rng(seed)
    side = L - 1.0
    hits = 0; tot = 0
    while tot < trials:
        b = min(batch, trials - tot)
        p = rng.random((b, n, 2)) * side
        d2 = ((p[:, :, None, :] - p[:, None, :, :]) ** 2).sum(-1)
        iu = np.triu_indices(n, 1)
        ok = (d2[:, iu[0], iu[1]] >= 1.0).all(axis=1)
        hits += int(ok.sum()); tot += b
        if hits > 20000: break
    return hits, tot

if __name__ == "__main__":
    for Lstr in ["93/20", "4675529/1000000", "4675530093604551/1000000000000000"]:
        d = exact_bounds(Lstr)
        print("L = %s = %.12f" % (Lstr, float(d["L"])))
        print("   mu(all centres in reduced box)      = %.6e   (cells %dx%d, side %.5f)"
              % (float(d["A"]), d["m"], d["m"], float(d["side"])))
        print("   mu(distinct cells | reduced box)   <= %.6e" % float(d["B"]))
        print("   => rho = mu(residual set R)        <= %.6e" % float(d["rho_up"]))
        print("   => explicit closed-form exclusion   >= 1 - %.6e" % float(d["rho_up"]))
    L = 93 / 20
    hits, tot = mc_rho(L)
    print("MC: hard-core hits %d / %d  -> P(hardcore | reduced box) ~ %.4e" % (hits, tot, hits / tot))
    d = exact_bounds("93/20")
    print("MC: rho ~ %.4e  (= A * that)" % (float(d["A"]) * hits / tot))
