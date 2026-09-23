"""DISCOVERY ONLY (floats): thresholds of the grid+chord argument (R2) per junction type.
Covered set K contains (T x A0) u (A0 x T) where
  A0 = U_k (L-5+k, k)                       (loose grid, gaps < 1)
  T  = U_k (L-A-(4-k)l, A+(k-1)l)           (tight grid, gaps < l)
  A = w - (w^2-1)/2, l = w - (w^2-1)       (w = max width)
Disk centre p must lie in an A0-junction; for each junction maximise over p the minimum
of the corner-constraint slacks; the disk is excluded iff this max-min is < 1/4 (squared dist).
"""
import math
V = 11689/2500

def sets(w, L=V):
    A = w - (w*w-1)/2; l = w - (w*w-1)
    T = [(L-A-(4-k)*l, A+(k-1)*l) for k in range(1,5)]
    A0 = [(L-5+k, k) for k in range(1,5)]
    return A, l, T, A0

def gaps(ints, L=V):
    out = [(0.0, ints[0][0])]
    for i in range(3): out.append((ints[i][1], ints[i+1][0]))
    out.append((ints[3][1], L))
    return out

def worst(w, L=V, n=121):
    A, l, T, A0 = sets(w, L)
    if any(a >= b for a, b in T): return None
    Tg, Ag = gaps(T, L), gaps(A0, L)
    if max(b-a for a,b in Tg) >= 1: return 'T-gap >= 1'
    res = {}
    for i in range(5):
        for j in range(i, 5):
            ax, bx = Ag[i]; ay, by = Ag[j]
            tx, ux = Tg[i]; ty, uy = Tg[j]
            best = -1; bp = None
            xs = [max(ax, 0.5) + (min(bx, L-0.5) - max(ax, 0.5))*t/(n-1) for t in range(n)] if min(bx, L-0.5) >= max(ax, 0.5) else []
            ys = [max(ay, 0.5) + (min(by, L-0.5) - max(ay, 0.5))*t/(n-1) for t in range(n)] if min(by, L-0.5) >= max(ay, 0.5) else []
            for px in xs:
                for py in ys:
                    m = 1e9
                    # horizontal chords at y-edges (A0 edges that are not walls) must stay inside T-gap (tx,ux)
                    for z in (ay, by):
                        if z in (0.0, L): continue
                        dz = (z-py)**2
                        if tx > 0: m = min(m, (px-tx)**2 + dz)
                        if ux < L: m = min(m, (ux-px)**2 + dz)
                    for z in (ax, bx):
                        if z in (0.0, L): continue
                        dz = (z-px)**2
                        if ty > 0: m = min(m, (py-ty)**2 + dz)
                        if uy < L: m = min(m, (uy-py)**2 + dz)
                    if m > best: best, bp = m, (px, py)
            res[(i, j)] = (best, bp)
    return res

for w in (1.0, 1.01, 1.02, 1.025, 1.028, 1.029, 1.03, 1.04, 1.05, 1.06, 1.07, 1.08, 1.09, 1.095):
    r = worst(w)
    if not isinstance(r, dict): print(w, r); continue
    t = math.degrees(math.asin(w/math.sqrt(2)) - math.pi/4)
    s = ' '.join('%d%d:%.4f' % (k[0], k[1], v[0]) for k, v in sorted(r.items()) if v[0] >= 0)
    print('w=%.3f tilt=%.2f  %s' % (w, t, s))

# bisection thresholds per junction type (float discovery)
def thr(key):
    lo, hi = 1.0, 1.0957
    for _ in range(30):
        mid = (lo+hi)/2
        r = worst(mid, n=161)
        ok = isinstance(r, dict) and r[key][0] < 0.25
        if ok: lo = mid
        else: hi = mid
    return lo
print('thresholds (largest w with exclusion), float:')
for key in [(2,2),(1,2),(1,1),(0,0),(0,1),(0,2)]:
    w = thr(key); print(key, round(w, 5), 'tilt %.3f deg' % math.degrees(math.asin(w/math.sqrt(2))-math.pi/4))
A = lambda w: w-(w*w-1)/2
l = lambda w: w-(w*w-1)
# T nonempty and T-gaps < 1
for w in (1.09, 1.095, 1.0957):
    print(w, 'V<2A+3l', V < 2*A(w)+3*l(w), 'int gap', V-2*A(w)-2*l(w), 'end gap', V-A(w)-3*l(w))
