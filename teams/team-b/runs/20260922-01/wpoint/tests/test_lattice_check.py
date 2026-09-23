#!/usr/bin/env python3
"""Self-test of nu_lattice_check.py: (1) 4x4 axis grid in [0,4]^2 (expected D = 4 at interior grid
corners since touching h-squares overlap); (2) random tilted squares: the row-sweep coverage is
compared with brute-force exact evaluation of cov_h at every lattice point of a coarse lattice."""
import sys, os, json, random, subprocess
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import nu_lattice_check as NL

def brute(fam, N, M, h):
    best = F(-1)
    for X in range(M + 1):
        for Y in range(M + 1):
            px, py = F(X, N), F(Y, N)
            tot = F(0)
            for (x, y, c, s, m) in fam:
                dx, dy = px - x, py - y
                if abs(dx * c + dy * s) <= h and abs(-dx * s + dy * c) <= h:
                    tot += m
            best = max(best, tot)
    return best

def sweep(fam, N, M, h):
    Dm = 1
    for f in fam:
        Dm = NL.lcm(Dm, f[4].denominator)
    SQ = []
    for f in fam:
        Y0, Y1, lo, hi, m = NL.square_rows(f, N, M, h)
        if Y0 <= Y1:
            SQ.append((Y0, Y1, tuple(lo), tuple(hi), int(m * Dm)))
    NL.G.update({'SQ': SQ, 'M': M})
    b, bp, npairs = NL.work((0, M))
    return F(b, Dm)

# (1) grid
fam = [(F(2 * i + 1, 2), F(2 * j + 1, 2), F(1), F(0), F(1)) for i in range(4) for j in range(4)]
N, h = 8, F(1, 2) + F(1, 10)
M = 4 * N
a, b = sweep(fam, N, M, h), brute(fam, N, M, h)
print("grid: sweep", a, "brute", b, "OK" if a == b == 4 else "MISMATCH")
ok = a == b
# (2) random tilted squares in [0,3]^2
rng = random.Random(5)
for trial in range(6):
    L0 = F(3)
    N = 10; M = 30
    h = F(1, 2) + F(rng.randrange(0, 50), 1000)
    fam = []
    for k in range(12):
        p, q = rng.randrange(0, 60), 128
        den = q * q + p * p
        c, s = F(q * q - p * p, den), F(2 * p * q, den)
        r = (c + s) / 2
        x = r + F(rng.randrange(0, 1000), 1000) * (L0 - 2 * r)
        y = r + F(rng.randrange(0, 1000), 1000) * (L0 - 2 * r)
        if rng.random() < 0.3:          # put some centres/edges exactly on lattice-related values
            x = F(round(x * N), N)
            y = F(round(y * N), N)
        fam.append((x, y, c, s, F(rng.randrange(1, 100), 97)))
    a, b = sweep(fam, N, M, h), brute(fam, N, M, h)
    print(f"random {trial}: sweep {float(a):.6f} brute {float(b):.6f}", "OK" if a == b else "MISMATCH")
    ok = ok and a == b
print("ALL OK" if ok else "FAILURES")
