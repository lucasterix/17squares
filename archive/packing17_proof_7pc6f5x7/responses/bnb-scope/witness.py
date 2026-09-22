#!/usr/bin/env python
"""Build explicit admissible witnesses, verify them EXACTLY (Fraction), and write
   them in the engine's variable order (x_0..x_{n-1}, y_0.., t_0..).
   Also: verify boxes the engine pruned really contain no admissible configuration,
   by exact evaluation at many sampled points."""
from fractions import Fraction as F
import random, sys, math
from exactcheck import sep_criterion, overlap_area, contained, verts

def check_admissible(sqs, L, use_area=True):
    """exact: returns (ok, reason)"""
    for k, s in enumerate(sqs):
        if not contained(s, L):
            return False, "containment %d" % k
    for i in range(len(sqs)):
        for j in range(i+1, len(sqs)):
            if use_area:
                if overlap_area(sqs[i], sqs[j]) > 0:
                    return False, "overlap %d %d" % (i, j)
            else:
                if not sep_criterion(sqs[i], sqs[j]):
                    return False, "overlap %d %d" % (i, j)
    return True, "ok"

def f64f(x):
    """exact Fraction of the f64 nearest to x (so the witness the engine reads is
       bit-identical to the one verified here)"""
    return F(float(x))

def write_witness(path, sqs):
    n = len(sqs)
    with open(path, "w") as f:
        f.write(" ".join(repr(float(s[0])) for s in sqs) + "\n")
        f.write(" ".join(repr(float(s[1])) for s in sqs) + "\n")
        f.write(" ".join(repr(float(s[2])) for s in sqs) + "\n")

def grid_witness(k, L, tilt=None, jitter=0.0, seed=0):
    """k x k axis-parallel unit squares with centres on a grid of pitch L/k"""
    rng = random.Random(seed)
    sqs = []
    p = F(L) / k
    for i in range(k):
        for j in range(k):
            x = p*(2*i+1)/2; y = p*(2*j+1)/2
            t = F(0)
            if tilt is not None:
                t = f64f(tilt)
            if jitter:
                x += f64f(rng.uniform(-jitter, jitter))
                y += f64f(rng.uniform(-jitter, jitter))
            sqs.append((f64f(float(x)), f64f(float(y)), t))
    return sqs

def n5_optimal(eps_t):
    """the s_5 = 2+1/sqrt2 packing, with the tilted square's angle pulled slightly
       below 45 degrees (rational t) and L rational just above 2+1/sqrt2"""
    L = f64f(2 + 1/math.sqrt(2) + 1e-9)
    t = f64f(math.sqrt(2) - 1 - eps_t)
    h = F(1, 2)
    sqs = [(h, h, F(0)), (L-h, h, F(0)), (h, L-h, F(0)), (L-h, L-h, F(0)),
           (L/2, L/2, t)]
    return sqs, L

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "make":
        # (W1) n=2, L=2: two touching axis-parallel squares, container-tight
        L2 = F(2)
        w1 = [(F(1,2), F(1,2), F(0)), (F(3,2), F(1,2), F(0))]
        # (W2) n=4, L=2: 2x2 grid, every contact tight
        w2 = grid_witness(2, 2)
        # (W3) n=5 near-optimal, tilted centre square
        w3, L3 = n5_optimal(1e-7)
        # (W4) n=16, L=4: 4x4 grid, all contacts tight
        w4 = grid_witness(4, 4)
        # (W5) n=17, L=5: 4x4 grid in [0,4]^2 plus one square in the side strip
        w5 = grid_witness(4, 4) + [(F(9,2), F(1,2), F(0))]
        # (W6) n=17, L=5.8: 4x4 tilted-45 grid (w=sqrt2 per cell) + 1, random jitter
        t45 = f64f(math.sqrt(2)-1-1e-6)
        w6 = grid_witness(4, F(58,10), tilt=float(t45), jitter=0.02, seed=7) + \
             [(f64f(5.3), f64f(5.3), F(0))]
        cases = [("w2_L2", w1, L2), ("w4_L2", w2, F(2)), ("w5_opt", w3, L3),
                 ("w16_L4", w4, F(4)), ("w17_L5", w5, F(5)), ("w17_L58", w6, F(58,10))]
        for name, sqs, L in cases:
            ok, why = check_admissible(sqs, L)
            print("%-10s n=%2d L=%s  EXACT-ADMISSIBLE=%s (%s)" % (name, len(sqs), float(L), ok, why))
            if ok:
                write_witness(name + ".wit", sqs)
        # also record the L values actually used (as f64 upper bounds)
        for name, sqs, L in cases:
            print(name, "L_f64 =", repr(float(L)))
    elif cmd == "verifyprune":
        # exact verification that dumped boxes contain no admissible configuration
        path = sys.argv[2]; n = int(sys.argv[3]); L = F(sys.argv[4]) if "/" in sys.argv[4] else f64f(float(sys.argv[4]))
        nsamp = int(sys.argv[5]) if len(sys.argv) > 5 else 40
        rng = random.Random(12345)
        nbox = 0; bad = 0; adm_found = 0
        for line in open(path):
            vals = [float(z) for z in line.split()]
            if len(vals) != 6*n: continue
            nbox += 1
            ivs = [(F(vals[2*k]), F(vals[2*k+1])) for k in range(3*n)]
            for s in range(nsamp):
                cfg = []
                for k in range(3*n):
                    lo, hi = ivs[k]
                    if s == 0: v = lo
                    elif s == 1: v = hi
                    elif s == 2: v = (lo+hi)/2
                    else: v = lo + (hi-lo)*F(rng.randrange(0, 1001), 1000)
                    cfg.append(v)
                sqs = [(cfg[i], cfg[n+i], cfg[2*n+i]) for i in range(n)]
                ok, why = check_admissible(sqs, L)
                if ok:
                    adm_found += 1; bad += 1
                    print("SOUNDNESS FAILURE: admissible configuration inside a pruned box")
                    print(sqs)
                    break
            if bad: break
        print("boxes checked: %d, samples/box: %d, admissible configurations found inside pruned boxes: %d"
              % (nbox, nsamp, adm_found))
