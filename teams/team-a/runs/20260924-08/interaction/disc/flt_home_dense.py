"""flt_home_dense.py -- FLOAT DISCOVERY ONLY (bounded).  C13 HOME (holes (0,0),(1,1),(2,2); Fix ranges),
four T squares with the accepted rank restrictions t1>=28, t2>=5.8, t3>=2.95 deg (H16-R3, H16W105; t1>28 is
the HOME hypothesis), T-only model: container + T-T SAT + ATC(a) on NLB lines per band per axis with a margin.
Random starts + coordinate pattern search, wall-clock bounded.  Reports the best residual."""
import math, random, sys, time
V = 11689/2500; s = 3937/4000; d = V - 4*s
H = {(0,0),(1,1),(2,2)}
TOK = [(k,l) for k in range(4) for l in range(4) if (k,l) not in H]
NLB = 25; MARG = 3e-4
LINES = []
for ax in ('v','h'):
    for k in range(4):
        G = sorted(((l*s + d, (l+1)*s) for (a, b) in TOK for l in [b if ax == 'v' else a] if (a if ax == 'v' else b) == k))
        for r in range(NLB):
            LINES.append((ax, k*s + d + (s - d)*(r + 0.5)/NLB, G))
LOW = [math.radians(28), math.radians(5.8), math.radians(2.95), 1/64]
def geom(z):
    out = []
    for x, y, th in z:
        out.append((x, y, math.cos(th), math.sin(th)))
    return out
def verts(x, y, c, sn):
    return [(x + c*a - sn*b, y + sn*a + c*b) for a, b in ((.5,.5),(-.5,.5),(-.5,-.5),(.5,-.5))]
def chord(q, ax, t0):
    x0, y0, c, sn = q
    if ax == 'v':
        dx = t0 - x0; pr = ((sn, dx*c), (c, -dx*sn)); base = y0
    else:
        dy = t0 - y0; pr = ((c, dy*sn), (-sn, dy*c)); base = x0
    lo, hi = -1e9, 1e9
    for coef, const in pr:
        if abs(coef) < 1e-15:
            if abs(const) >= .5: return None
            continue
        a = (-.5 - const)/coef; b = (.5 - const)/coef
        if a > b: a, b = b, a
        lo = max(lo, a); hi = min(hi, b)
    return None if lo >= hi else (lo + base, hi + base)
def E(z):
    Q = geom(z); tot = 0.0
    for i, (x, y, th) in enumerate(z):
        t = abs(th) % (math.pi/2); t = min(t, math.pi/2 - t)
        if t < LOW[i]: tot += (LOW[i] - t)**2
        for vx, vy in verts(*Q[i]):
            tot += max(0, -vx)**2 + max(0, vx - V)**2 + max(0, -vy)**2 + max(0, vy - V)**2
    for i in range(4):
        for j in range(i+1, 4):
            if (z[i][0]-z[j][0])**2 + (z[i][1]-z[j][1])**2 > 2.0: continue
            P = verts(*Q[i]); R = verts(*Q[j]); best = None
            for q in (Q[i], Q[j]):
                for n in ((q[2], q[3]), (-q[3], q[2])):
                    pa = [p[0]*n[0] + p[1]*n[1] for p in P]; ra = [r[0]*n[0] + r[1]*n[1] for r in R]
                    ov = min(max(pa), max(ra)) - max(min(pa), min(ra))
                    best = ov if best is None or ov < best else best
            tot += max(0.0, best)**2
    for ax, t0, G in LINES:
        ch = [c for c in (chord(q, ax, t0) for q in Q) if c]
        if not ch: continue
        prev = 0.0; worst = -1.0
        for g, h in G:
            st = max(prev, h - 1); mv = True
            while mv:
                mv = False
                for a, b in ch:
                    if st < b and st + 1 > a: st = b; mv = True
            worst = max(worst, st - g, st + 1 - V); prev = st + 1
        if worst + MARG > 0: tot += (worst + MARG)**2
    return tot
def pattern(z, e, step=0.04, tmax=60):
    t0 = time.time()
    while step > 2e-6 and time.time() - t0 < tmax:
        imp = False
        for i in range(4):
            for j in range(3):
                for sg in (1, -1):
                    z2 = [list(q) for q in z]; z2[i][j] += sg*step
                    e2 = E(z2)
                    if e2 < e: z, e, imp = z2, e2, True
        if not imp: step *= 0.5
        if e == 0: break
    return z, e
seed = int(sys.argv[1]); budget = float(sys.argv[2]); random.seed(seed)
T0 = time.time(); best = None; n = 0
while time.time() - T0 < budget:
    n += 1
    z = []
    for i in range(4):
        th = random.choice((-1, 1))*random.uniform(LOW[i], math.pi/4)
        z.append([random.uniform(.55, V - .55), random.uniform(.55, V - .55), th])
    e = E(z)
    z, e = pattern(z, e)
    if best is None or e < best[0]: best = (e, z)
    if e == 0: break
e, z = best
print('seed %d starts %d best residual %.3e' % (seed, n, e))
for q in z:
    t = abs(q[2]) % (math.pi/2); t = min(t, math.pi/2 - t)
    print('   (%.5f, %.5f) angle %.5f rad tilt %.3f deg' % (q[0], q[1], q[2], math.degrees(t)))
