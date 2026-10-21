"""flt_atc_tonly.py -- FLOAT DISCOVERY ONLY (never evidence).  At fixed tilts of the si-12 coupled witness
(m = 497689/1280000 twice, signs mm, both T squares typed in cell 0102), search T-centre pairs minimising the
violation of: typing rows (C14X B2/B3), container, T-T separation (SAT), ATC(a) on band lines (Fix ranges).
Question: is the T-only model {typing, TT, container, ATC(a)} empty at this tilt point?"""
import math, random, sys
V = 11689/2500; s = 3937/4000; d = V - 4*s; gam = V - 4
EX = 172481/64000; EY = 147339/40000
H = {(0,1),(1,2)}
TOK = [(k,l) for k in range(4) for l in range(4) if (k,l) not in H]
m = 497689/1280000; t = 2*math.atan(m); sg = -1
th = sg*t; c, sn = math.cos(th), math.sin(th)
w = math.cos(t) + math.sin(t); f = w - gam*(w*w - 1)
def verts(x, y):
    return [(x + c*a - sn*b, y + sn*a + c*b) for a, b in ((.5,.5),(-.5,.5),(-.5,-.5),(.5,-.5))]
def chord(x0, y0, axis, t0):
    # open chord of square centred (x0,y0) on line
    if axis == 'v':
        dx = t0 - x0; iv = []
        for coef, const in ((sn, dx*c), (c, -dx*sn)):
            lo = (-.5 - const)/coef; hi = (.5 - const)/coef
            iv.append((min(lo,hi), max(lo,hi)))
    else:
        dy = t0 - y0; iv = []
        for coef, const in ((c, dy*sn), (-sn, dy*c)):
            lo = (-.5 - const)/coef; hi = (.5 - const)/coef
            iv.append((min(lo,hi), max(lo,hi)))
    lo = max(iv[0][0], iv[1][0]); hi = min(iv[0][1], iv[1][1])
    if lo >= hi: return None
    return (lo + (y0 if axis == 'v' else x0), hi + (y0 if axis == 'v' else x0))
NLB = 40; MARG = 3e-4
LINES = []
for k in range(4):
    for r in range(0, NLB + 1):
        LINES.append(("v", k*s + d + (s - d)*(r + 0.5)/(NLB + 1), k))
        LINES.append(("h", k*s + d + (s - d)*(r + 0.5)/(NLB + 1), k))
def atc_def(T):
    tot = 0.0
    for axis, t0, k in LINES:
        # tokens guaranteed: fixed tokens of column k (axis v) / row k (axis h)
        G = []
        for (a, b) in TOK:
            if (axis == 'v' and a == k) or (axis == 'h' and b == k):
                l = b if axis == 'v' else a
                G.append((l*s + d, (l+1)*s))
        G.sort()
        ch = [cc for cc in (chord(x, y, axis, t0) for x, y in T) if cc]
        prev = 0.0; worst = 0.0
        for g, h in G:
            st = max(prev, h - 1)
            moved = True
            while moved:
                moved = False
                for a, b in ch:
                    if st < b and st + 1 > a:
                        st = b; moved = True
            worst = max(worst, st - g, st + 1 - V)
            prev = st + 1
        tot += max(0.0, worst + MARG)**2
    return tot
def tt_pen(T):
    (x1,y1),(x2,y2) = T
    P = verts(x1,y1); Q = verts(x2,y2); best = None
    for n in ((c,sn),(-sn,c)):
        pa = [p[0]*n[0]+p[1]*n[1] for p in P]; qa = [q[0]*n[0]+q[1]*n[1] for q in Q]
        ov = min(max(pa),max(qa)) - max(min(pa),min(qa))
        best = ov if best is None or ov < best else best
    return max(0.0, best)**2
def typ_pen(T):
    pen = 0.0
    for x, y in T:
        for val, lo, hi in ((x - f/2, s, 2*s), (x + f/2, s + d, EX), (y - f/2, 2*s, 3*s), (y + f/2, 2*s + d, EY), (x, w/2, V - w/2), (y, w/2, V - w/2)):
            if val < lo: pen += (lo - val)**2
            if val > hi: pen += (val - hi)**2
    return pen
def E(z):
    T = [(z[0], z[1]), (z[2], z[3])]
    return typ_pen(T) + tt_pen(T) + atc_def(T)
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
lo_x, hi_x = s + f/2, 2*s + f/2; lo_y, hi_y = 2*s + f/2, 3*s + f/2
best = None
for trial in range(400):
    z = [random.uniform(lo_x, hi_x), random.uniform(lo_y, hi_y), random.uniform(lo_x, hi_x), random.uniform(lo_y, hi_y)]
    e = E(z)
    step = 0.05
    for it in range(400):
        z2 = [zi + random.gauss(0, step) for zi in z]
        e2 = E(z2)
        if e2 < e: z, e = z2, e2
        else: step *= 0.985
        if e == 0 or step < 1e-7: break
    if best is None or e < best[0]: best = (e, z)
    if e == 0: break
print('best energy %.3e at T centres %s' % (best[0], [round(v, 5) for v in best[1]]))
T = [(best[1][0], best[1][1]), (best[1][2], best[1][3])]
print('  typing %.2e  TT %.2e  ATC %.2e' % (typ_pen(T), tt_pen(T), atc_def(T)))
