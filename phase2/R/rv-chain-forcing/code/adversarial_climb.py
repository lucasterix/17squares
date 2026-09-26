"""adversarial_climb.py -- try to REFUTE Theorem 4.2 by hill-climbing the excess  E = max_psi B_psi(P) - L(c+s)
over families of unit squares in [0,L]^2 (overlaps allowed, squares snapped to walls and to each other).
Random restarts; each step perturbs one square (position/angle, with snapping) or L, keeps containment, accepts if E grows.
Any E > 1e-9 would be a counterexample (and is written out).  Also a negative control (correction dropped) to show the climber finds violations when they exist.
"""
import sys, os, json, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mychain as mc
rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
RESTARTS = int(sys.argv[2]) if len(sys.argv) > 2 else 150
STEPS = int(sys.argv[3]) if len(sys.argv) > 3 else 250
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs'); os.makedirs(OUT, exist_ok=True)
def om(a): return abs(math.cos(a)) + abs(math.sin(a))
PSIS = [0.0, math.pi / 2, math.pi / 4, 0.3, 0.6, 0.876, 1.1, 1.4]
def excess(P, L, correct=True, tau=0.0):
    best = -1e9
    for Q in (P, mc.reflect(P, L)):
        for psi in PSIS + [math.atan2(sq[3], sq[2]) % (math.pi / 2) for sq in Q[:4]]:
            c, s = math.cos(psi), math.sin(psi)
            B, m = mc.chain_bound(Q, L, c, s, tau=tau, correct=correct)
            best = max(best, B - L * (c + s))
    return best
def clamp_sq(x, y, ph, L):
    h = om(ph) / 2
    if 2 * h > L: ph = 0.0; h = 0.5
    x = min(max(x, h), L - h); y = min(max(y, h), L - h)
    return (x, y, math.cos(ph), math.sin(ph))
def snap(P, i, L):
    x, y, c, s = P[i]; ph = math.atan2(s, c); h = om(ph) / 2
    r = rng.random()
    if r < 0.15: x = h
    elif r < 0.3: x = L - h
    elif r < 0.45: y = h
    elif r < 0.6: y = L - h
    elif r < 0.9 and len(P) > 1:      # snap to another square along an axis or its normal (touching)
        j = rng.randrange(len(P))
        if j != i:
            d = rng.choice([(1, 0), (0, 1), (P[j][2], P[j][3]), (-P[j][3], P[j][2]), (c, s)])
            need = mc.hi(P[j], d) - mc.lo(P[i], d)     # shift i so that lo_i = hi_j along d
            x += need * d[0]; y += need * d[1]
    return clamp_sq(x, y, ph, L)
t0 = time.time(); worst = -1e9; worst_conf = None; nacc = 0
for r in range(RESTARTS):
    n = rng.randint(2, 9); L = rng.uniform(1.5, 4.5)
    P = [clamp_sq(rng.uniform(0, L), rng.uniform(0, L), rng.choice([0.0, math.pi / 4, rng.uniform(-1, 1), rng.uniform(0, 6.3)]), L) for _ in range(n)]
    E = excess(P, L)
    for step in range(STEPS):
        Q = list(P); L2 = L
        i = rng.randrange(n)
        if rng.random() < 0.5:
            x, y, c, s = Q[i]; ph = math.atan2(s, c) + rng.gauss(0, 0.3) * rng.choice([0, 1, 0.01])
            Q[i] = clamp_sq(x + rng.gauss(0, 0.3), y + rng.gauss(0, 0.3), ph, L2)
        else:
            Q[i] = snap(Q, i, L2)
        if rng.random() < 0.1:
            L2 = max(1.0, L * (1 + rng.gauss(0, 0.02)))
            Q = [clamp_sq(sq[0], sq[1], math.atan2(sq[3], sq[2]), L2) for sq in Q]
        E2 = excess(Q, L2)
        if E2 > E:
            P, L, E = Q, L2, E2; nacc += 1
    if E > worst:
        worst = E; worst_conf = dict(L=L, P=P)
print('adversarial climb: restarts', RESTARTS, 'steps', STEPS, 'accepted moves', nacc, 'worst excess', worst, 'time', round(time.time() - t0, 1))
# negative control: same climber against the invalid variant (correction dropped, tau = 0.2)
worstn = -1e9
for r in range(20):
    n = rng.randint(2, 9); L = rng.uniform(1.5, 4.5)
    P = [clamp_sq(rng.uniform(0, L), rng.uniform(0, L), rng.uniform(-1, 1), L) for _ in range(n)]
    E = excess(P, L, correct=False, tau=0.2)
    for step in range(60):
        Q = list(P); i = rng.randrange(n); x, y, c, s = Q[i]
        Q[i] = clamp_sq(x + rng.gauss(0, 0.3), y + rng.gauss(0, 0.3), math.atan2(s, c) + rng.gauss(0, 0.2), L)
        E2 = excess(Q, L, correct=False, tau=0.2)
        if E2 > E: P, E = Q, E2
    worstn = max(worstn, E)
print('negative control (correction dropped): worst excess', worstn)
json.dump(dict(worst_excess=worst, worst_conf=worst_conf, negctl_worst_excess=worstn, restarts=RESTARTS, steps=STEPS, time_s=time.time() - t0),
          open(os.path.join(OUT, 'adversarial_climb.json'), 'w'), indent=1)
ok = worst <= 1e-9 and worstn > 1e-6
print('RESULT', 'OK' if ok else 'FAIL')
sys.exit(0 if ok else 1)
