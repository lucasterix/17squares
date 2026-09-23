"""HEURISTIC: pinwheel pattern n_t(q - z) of a zone square over the band cell B = [-h/2,h/2]^2.
Also cross-check: N_p(Q) computed directly from probe points equals the pinwheel formula."""
import math, random
V = 11689/2500; s = 3937/4000; d = V - 4*s; h = s - d; o = d + h/2
def n_t(t_deg, y):
    t = math.radians(t_deg); c = math.cos(t); sn = math.sin(t)
    cnt = 0
    for Px in (-1.5*s, -0.5*s, 0.5*s, 1.5*s):
        for Py in (-1.5*s, -0.5*s, 0.5*s, 1.5*s):
            a = y[0] - Px; b = y[1] - Py
            if abs(a*c + b*sn) < 0.5 and abs(-a*sn + b*c) < 0.5: cnt += 1
    return cnt
def N_direct(t_deg, cx, cy, px, py):
    t = math.radians(t_deg); c = math.cos(t); sn = math.sin(t)
    cnt = 0
    for i in range(4):
        for j in range(4):
            a = px + i*s - cx; b = py + j*s - cy
            if abs(a*c + b*sn) < 0.5 and abs(-a*sn + b*c) < 0.5: cnt += 1
    return cnt
if __name__ == '__main__':
    rnd = random.Random(3); bad = 0
    for _ in range(20000):
        t = rnd.uniform(-12, 12); k = rnd.randint(1, 3); l = rnd.randint(1, 3)
        u = rnd.uniform(-0.25, 0.25); v = rnd.uniform(-0.25, 0.25)
        cx = k*s + d/2 + u; cy = l*s + d/2 + v
        qx = rnd.uniform(-h/2, h/2); qy = rnd.uniform(-h/2, h/2)
        Nd = N_direct(t, cx, cy, o + qx, o + qy)
        Np = n_t(t, (qx - u, qy - v))
        if Nd != Np: bad += 1
    print('pinwheel formula vs direct probe count: mismatches', bad, 'of 20000')
    for T in (9, 10, 11.18):
        tt = math.radians(T); w = math.cos(tt) + math.sin(tt)
        print(f'T={T}: hole side eps = s w - 1 = {s*w-1:.5f}; strip width 1 - s cos = {1-s*math.cos(tt):.5f}; h = {h:.5f}')
    T = 10.0; n = 41
    for (u, v) in ((0.0, 0.0), (0.08, 0.05)):
        print(f'pattern T={T}, offset ({u},{v}); rows top->bottom; "." hole(0), " " one, "#" two')
        for j in range(n - 1, -1, -1):
            qy = -h/2 + h*j/(n-1)
            print(''.join({0: '.', 1: ' ', 2: '#'}.get(n_t(T, (-h/2 + h*i/(n-1) - u, qy - v)), '?') for i in range(n)))
