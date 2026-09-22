"""HEURISTIC (for the eye only): random + local search for two near-45-degree squares in cell (1,1),
R(r=1, kappa==1), minimising the total positive atom excess with the independent evaluator.
Frame (697/985,696/985) (tilt 44.9999 deg). Not a proof of anything."""
import random, math, sys, time
from fractions import Fraction as F
sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/r3_20260922/xaudit-family-C")
from myR import evaluate, L0, S0, G0
s, g = S0, G0; d = L0 - 4 * s
u = (F(697, 985), F(696, 985))
f = (u[0] + u[1]) - g * ((u[0] + u[1])**2 - 1)
alpha, beta = s + f / 2, 2 * s + d - f / 2
def tot(p):
    z1 = (F(p[0]).limit_denominator(10**7), F(p[1]).limit_denominator(10**7))
    z2 = (F(p[2]).limit_denominator(10**7), F(p[3]).limit_denominator(10**7))
    return sum(max(F(0), v) for _, v in evaluate((z1, u), (z2, u), 1, (d, s, s)))
rng = random.Random(1)
t0 = time.time(); best = (None, None); n = 0
lo, hi = float(alpha), float(beta)
while time.time() - t0 < 150:
    p = [rng.uniform(lo, hi) for _ in range(4)]
    v = tot(p); n += 1
    if best[0] is None or v < best[0]: best = (v, p)
# local refinement (coordinate descent) from the best
v, p = best
step = 0.05
while step > 1e-6:
    improved = False
    for i in range(4):
        for sgn in (1, -1):
            q = list(p); q[i] += sgn * step
            vq = tot(q)
            if vq < v: v, p, improved = vq, q, True
    if not improved: step /= 2
eta = float(s) + math.sqrt(2) / 2 - 1 - float(g)
print(f"samples={n}; best total excess (float) = {float(v):.6f} at {p}; 2*eta = {2*eta:.6f}; done {n}/{n} samples (HEURISTIC)")
