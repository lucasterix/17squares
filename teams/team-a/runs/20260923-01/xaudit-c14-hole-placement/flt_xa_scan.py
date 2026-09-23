"""HEURISTIC float discovery (auditor's own code): minimum over centres of area(T(t,z) cap G_per)
for tilts in each bin of the producer's bga_bins.txt; compares with the claimed threshold.
Never evidence.  usage: python3 flt_xa_scan.py BINFILE [mode]  (mode: all|home|line)"""
import math, sys
S = 3937/4000; V = 11689/2500; D = V - 4*S; H = S - D

def clipx(P, v, ge, ax):
    out = []; n = len(P)
    for i in range(n):
        p = P[i]; q = P[(i+1) % n]
        pin = p[ax] >= v if ge else p[ax] <= v
        qin = q[ax] >= v if ge else q[ax] <= v
        if pin: out.append(p)
        if pin != qin:
            t = (v - p[ax])/(q[ax]-p[ax]); out.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
    return out

def ar(P):
    if len(P) < 3: return 0.0
    return abs(sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))))/2

def boxes(P):
    xs=[p[0] for p in P]; ys=[p[1] for p in P]; out={}
    for k in range(math.floor(min(xs)/S)-1, math.floor(max(xs)/S)+1):
        Q = clipx(clipx(P, k*S+D, True, 0), (k+1)*S, False, 0)
        if len(Q) < 3: continue
        for l in range(math.floor(min(ys)/S)-1, math.floor(max(ys)/S)+1):
            R = clipx(clipx(Q, l*S+D, True, 1), (l+1)*S, False, 1)
            a = ar(R)
            if a > 1e-13: out[(k,l)] = a
    return out

def sq(t, x, y):
    c, s_ = math.cos(t)/2, math.sin(t)/2
    return [(x+c-s_, y+s_+c), (x-c-s_, y-s_+c), (x-c+s_, y-s_-c), (x+c+s_, y+s_-c)]

def indiag(B):
    if len(B) <= 1: return True
    if len(B) > 2: return False
    (a,b),(c,e) = sorted(B); return abs(a-c)==1 and abs(b-e)==1
def inline(B):
    return len({k for k,l in B}) <= 1 or len({l for k,l in B}) <= 1

def val(mode, t, x, y):
    B = boxes(sq(t, x, y))
    if mode == 'all': return sum(B.values())
    if mode == 'home': return (max(B.values()) if B else 0.0) if indiag(B) else 9.0
    return sum(B.values()) if inline(B) else 9.0

def minz(mode, t, n=48):
    o = D/2; best = (9e9, None)
    for i in range(n+1):
        for j in range(n+1):
            x = o + S/2*i/n; y = o + S/2*j/n
            v = val(mode, t, x, y)
            if v < best[0]: best = (v, (x, y))
    # local refine
    v0, (x, y) = best; st = S/2/n
    while st > 1e-6:
        imp = False
        for dx, dy in ((st,0),(-st,0),(0,st),(0,-st),(st,st),(-st,-st),(st,-st),(-st,st)):
            v = val(mode, t, x+dx, y+dy)
            if v < v0: v0, x, y, imp = v, x+dx, y+dy, True
        if not imp: st /= 2
    return v0, (x, y)

if __name__ == '__main__':
    from fractions import Fraction as Fr
    mode = sys.argv[2] if len(sys.argv) > 2 else 'all'
    worst = 9
    for line in open(sys.argv[1]):
        line = line.split('#')[0].strip()
        if not line: continue
        a, b, th = line.split(); a = float(Fr(a)); b = float(Fr(b)); th = float(Fr(th))
        mins = []
        for f in (0, 0.5, 1.0):
            t = math.radians(a + f*(b-a))
            for sg in (1, -1):
                mins.append(minz(mode, sg*t)[0])
        m = min(mins); worst = min(worst, m - th)
        print(f"{a:7.3f} {b:7.3f} theta {th:.7f} fmin {m:.7f} margin {m-th:+.2e}", flush=True)
    print('WORST_MARGIN', worst)
