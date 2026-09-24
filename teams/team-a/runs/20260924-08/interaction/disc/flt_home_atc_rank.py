"""flt_home_atc_rank.py -- as flt_home_atc.py plus the accepted rank restrictions t1>=28, t2>=5.8, t3>=2.95 deg (FLOAT DISCOVERY ONLY).
four T squares (t1 >= 28 deg, all tilts in (1/64 rad, 45 deg]), T-only model:
container + T-T separation + ATC(a) on band lines (both axes).  Is it empty?  (R2M is silent here.)"""
import math, random, sys
V = 11689/2500; s = 3937/4000; d = V - 4*s
H = {(0,0),(1,1),(2,2)}
TOK = [(k,l) for k in range(4) for l in range(4) if (k,l) not in H]
NL = int(sys.argv[2]) if len(sys.argv) > 2 else 9
LINES = [(ax, k*s + d + (s-d)*r/(NL+1), k) for ax in ('v','h') for k in range(4) for r in range(1, NL+1)]
def sq(z):
    x, y, th = z; c, sn = math.cos(th), math.sin(th); return x, y, c, sn
def verts(x, y, c, sn):
    return [(x + c*a - sn*b, y + sn*a + c*b) for a, b in ((.5,.5),(-.5,.5),(-.5,-.5),(.5,-.5))]
def chord(q, axis, t0):
    x0, y0, c, sn = q
    if axis == 'v':
        dx = t0 - x0; pairs = ((sn, dx*c), (c, -dx*sn)); base = y0
    else:
        dy = t0 - y0; pairs = ((c, dy*sn), (-sn, dy*c)); base = x0
    lo, hi = -1e9, 1e9
    for coef, const in pairs:
        if abs(coef) < 1e-15:
            if abs(const) >= .5: return None
            continue
        a = (-.5 - const)/coef; b = (.5 - const)/coef
        lo = max(lo, min(a, b)); hi = min(hi, max(a, b))
    return None if lo >= hi else (lo + base, hi + base)
def atc(Q):
    tot = 0.0
    for axis, t0, k in LINES:
        G = sorted(((l*s + d, (l+1)*s) for (a, b) in TOK for l in [b if axis == 'v' else a] if (a if axis == 'v' else b) == k))
        ch = [c for c in (chord(q, axis, t0) for q in Q) if c]
        prev = 0.0; worst = 0.0
        for g, h in G:
            st = max(prev, h - 1); mv = True
            while mv:
                mv = False
                for a, b in ch:
                    if st < b and st + 1 > a: st = b; mv = True
            worst = max(worst, st - g, st + 1 - V); prev = st + 1
        tot += max(0.0, worst)**2
    return tot
def sep(Q):
    tot = 0.0
    for i in range(4):
        for j in range(i+1, 4):
            P = verts(*Q[i]); R = verts(*Q[j]); best = None
            for q in (Q[i], Q[j]):
                for n in ((q[2], q[3]), (-q[3], q[2])):
                    pa = [p[0]*n[0] + p[1]*n[1] for p in P]; ra = [r[0]*n[0] + r[1]*n[1] for r in R]
                    ov = min(max(pa), max(ra)) - max(min(pa), min(ra))
                    best = ov if best is None or ov < best else best
            tot += max(0.0, best)**2
    for q in Q:
        for vx, vy in verts(*q):
            tot += max(0, -vx)**2 + max(0, vx - V)**2 + max(0, -vy)**2 + max(0, vy - V)**2
    return tot
def tilt_pen(z):
    pen = 0.0
    for i, (x, y, th) in enumerate(z):
        t = abs(th) % (math.pi/2); t = min(t, math.pi/2 - t)
        lo = [math.radians(28), math.radians(5.8), math.radians(2.95), 1/64][i]
        if t < lo: pen += (lo - t)**2
    return pen
def E(z):
    Q = [sq(q) for q in z]
    return sep(Q) + atc(Q) + tilt_pen(z)
random.seed(int(sys.argv[1]))
best = None
for trial in range(300):
    z = [[random.uniform(.6, V-.6), random.uniform(.6, V-.6), random.uniform(-math.pi/4, math.pi/4)] for _ in range(4)]
    z[0][2] = random.choice((-1, 1))*random.uniform(math.radians(28), math.pi/4); z[1][2] = random.choice((-1,1))*random.uniform(math.radians(5.8), math.pi/4); z[2][2] = random.choice((-1,1))*random.uniform(math.radians(2.95), math.pi/4)
    e = E(z); step = .08
    for it in range(1500):
        z2 = [[v + random.gauss(0, step) for v in q] for q in z]
        e2 = E(z2)
        if e2 < e: z, e = z2, e2
        else: step *= .993
        if e == 0 or step < 1e-7: break
    if best is None or e < best[0]: best = (e, z)
    if e == 0: break
e, z = best
print('seed', sys.argv[1], 'best energy %.3e' % e)
for q in z:
    t = abs(q[2]) % (math.pi/2); t = min(t, math.pi/2 - t)
    print('   T at (%.4f, %.4f) tilt %.2f deg' % (q[0], q[1], math.degrees(t)))
Q = [sq(q) for q in z]
print('   sep %.2e atc %.2e tilt %.2e' % (sep(Q), atc(Q), tilt_pen(z)))
