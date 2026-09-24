"""flt_single_map.py -- FLOAT DISCOVERY ONLY.  si 12, cell 0102, tilt m = 497689/1280000, sign -1.
Map single-T positions (typing box) that satisfy ATC(a) (single T, dense band lines), then test whether two
such positions are T-T separated.  Heuristic support for a T-only tilt-point exclusion."""
import math, sys
V = 11689/2500; s = 3937/4000; d = V - 4*s; gam = V - 4
EX = 172481/64000; EY = 147339/40000
H = {(0,1),(1,2)}
TOK = [(k,l) for k in range(4) for l in range(4) if (k,l) not in H]
m = 497689/1280000; t = 2*math.atan(m); sg = int(sys.argv[1]) if len(sys.argv) > 1 else -1
th = sg*t; c, sn = math.cos(th), math.sin(th)
w = math.cos(t) + math.sin(t); f = w - gam*(w*w - 1)
NLB = 60
LINES = []
for ax in ('v','h'):
    for k in range(4):
        G = sorted(((l*s + d, (l+1)*s) for (a, b) in TOK for l in [b if ax == 'v' else a] if (a if ax == 'v' else b) == k))
        for r in range(NLB + 1):
            LINES.append((ax, k*s + d + (s - d)*(r + 0.001 + 0.998*r/NLB)/(NLB + 1) if False else k*s + d + (s - d)*(0.0005 + 0.999*r/NLB), G))
def chord(x0, y0, ax, t0):
    if ax == 'v':
        dx = t0 - x0; pr = ((sn, dx*c), (c, -dx*sn)); base = y0
    else:
        dy = t0 - y0; pr = ((c, dy*sn), (-sn, dy*c)); base = x0
    lo, hi = -1e9, 1e9
    for coef, const in pr:
        a = (-.5 - const)/coef; b = (.5 - const)/coef
        if a > b: a, b = b, a
        lo = max(lo, a); hi = min(hi, b)
    return None if lo >= hi else (lo + base, hi + base)
def single_ok(x, y, tol=0.0):
    for ax, t0, G in LINES:
        ch = chord(x, y, ax, t0)
        if ch is None: continue
        prev = 0.0
        for g, h in G:
            st = max(prev, h - 1)
            if st < ch[1] and st + 1 > ch[0]: st = ch[1]
            if st > g + tol or st + 1 > V + tol: return False
            prev = st + 1
    return True
x_lo, x_hi = s + f/2, min(2*s + f/2, EX - f/2); y_lo, y_hi = 2*s + f/2, min(3*s + f/2, EY - f/2)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 120
pts = []
for i in range(N + 1):
    for j in range(N + 1):
        x = x_lo + (x_hi - x_lo)*i/N; y = y_lo + (y_hi - y_lo)*j/N
        if single_ok(x, y): pts.append((x, y))
print('sign', sg, 'typing box x [%.4f, %.4f] y [%.4f, %.4f]; single-T ATC-feasible grid points: %d of %d' % (x_lo, x_hi, y_lo, y_hi, len(pts), (N+1)**2))
if pts:
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    print('  feasible region bbox x [%.4f, %.4f] y [%.4f, %.4f]' % (min(xs), max(xs), min(ys), max(ys)))
n1 = (c, sn); n2 = (-sn, c)
best = None
for p in pts:
    for q in pts:
        dx, dy = q[0]-p[0], q[1]-p[1]
        sep = max(abs(dx*n1[0] + dy*n1[1]), abs(dx*n2[0] + dy*n2[1]))
        if best is None or sep > best[0]: best = (sep, p, q)
print('  max over feasible pairs of the T-T separation (need >= 1): %.4f' % (best[0] if best else float('nan')), best[1:] if best else '')
