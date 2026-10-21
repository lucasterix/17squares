"""flt_pack_search.py -- HEURISTIC (floating point, never evidence).  Adversary's attempt to construct
17 unit squares in [0,V]^2 with all unsigned tilts <= TMAX deg and pairwise disjoint interiors
(a counterexample to RD-EXT would be such a packing).  Penalty = sum over pairs of squared minimal
separating-axis penetration + squared containment violations; randomised local moves with a
shrinking step, several restarts (random starts and a tilted 4x4 block plus one extra square).
A zero penalty would have to be re-verified exactly; a positive minimum proves nothing.
Usage: python3 flt_pack_search.py [TMAX] [RESTARTS] [ITERS] [N] [L]   (positive control: N=16 at L=V)
"""
import math, random, sys, json, os

V = float(sys.argv[5]) if len(sys.argv) > 5 else 11689 / 2500
N = int(sys.argv[4]) if len(sys.argv) > 4 else 17
TMAX = float(sys.argv[1]) if len(sys.argv) > 1 else 9.0
RESTARTS = int(sys.argv[2]) if len(sys.argv) > 2 else 6
ITERS = int(sys.argv[3]) if len(sys.argv) > 3 else 60000
random.seed(4242)

def corners(x, y, t):
    c, s = math.cos(t), math.sin(t)
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))]

def pen_pair(P, Q, tp, tq):
    best = float("inf")
    for t in (tp, tq):
        for ang in (t, t + math.pi / 2):
            nx, ny = math.cos(ang), math.sin(ang)
            a = [nx * x + ny * y for x, y in P]; b = [nx * x + ny * y for x, y in Q]
            ov = min(max(a), max(b)) - max(min(a), min(b))
            if ov <= 0:
                return 0.0
            best = min(best, ov)
    return best

def cont(P):
    v = 0.0
    for x, y in P:
        v += max(0, -x) ** 2 + max(0, x - V) ** 2 + max(0, -y) ** 2 + max(0, y - V) ** 2
    return v

def energy_of(i, S, C):
    e = cont(C[i])
    for j in range(len(S)):
        if j != i:
            p = pen_pair(C[i], C[j], S[i][2], S[j][2])
            e += p * p
    return e

def total(S, C):
    e = sum(cont(P) for P in C)
    for i in range(len(S)):
        for j in range(i + 1, len(S)):
            p = pen_pair(C[i], C[j], S[i][2], S[j][2]); e += p * p
    return e

def run(start):
    S = [list(s) for s in start]
    C = [corners(*s) for s in S]
    tm = math.radians(TMAX)
    step = 0.2
    E = total(S, C)
    for it in range(ITERS):
        i = random.randrange(len(S))
        old = S[i][:]; oldC = C[i]
        e0 = energy_of(i, S, C)
        S[i][0] += random.gauss(0, step); S[i][1] += random.gauss(0, step)
        S[i][2] = max(-tm, min(tm, S[i][2] + random.gauss(0, step * 0.3)))
        C[i] = corners(*S[i])
        e1 = energy_of(i, S, C)
        if e1 <= e0:
            E += e1 - e0
        else:
            S[i] = old; C[i] = oldC
        if it % 2000 == 1999:
            step = max(step * 0.85, 1e-5)
    return total(S, C), S

starts = []
for r in range(RESTARTS - 2):
    starts.append([(random.uniform(0.5, V - 0.5), random.uniform(0.5, V - 0.5),
                    math.radians(random.uniform(-TMAX, TMAX))) for _ in range(N)])
ph = math.radians(min(TMAX, 8.279))
blk = [(V / 2 + (i - 1.5) * math.cos(ph) - (j - 1.5) * math.sin(ph),
        V / 2 + (i - 1.5) * math.sin(ph) + (j - 1.5) * math.cos(ph), ph) for i in range(4) for j in range(4)]
starts.append((blk + [(0.55, 0.55, 0.0)])[:N])
g = (V - 4) / 3
grid = [(0.5 + i * (1 + g), 0.5 + j * (1 + g), 0.0) for i in range(4) for j in range(4)]
starts.append((grid + [(V / 2, V / 2, math.radians(TMAX))])[:N])
res = []
for k, st in enumerate(starts):
    E, S = run(st)
    res.append(E)
    print(f"restart {k}: final penalty {E:.3e}  max|tilt| {max(abs(math.degrees(s[2])) for s in S):.3f} deg", flush=True)
print(f"HEURISTIC: minimum penalty over {len(starts)} restarts = {min(res):.3e} (> 0: no packing found; proves nothing)")
json.dump({"N": N, "L": V, "TMAX": TMAX, "restarts": len(starts), "iters": ITERS, "penalties": res, "label": "HEURISTIC"},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"flt_pack_search_N{N}.json"), "w"), indent=1)
