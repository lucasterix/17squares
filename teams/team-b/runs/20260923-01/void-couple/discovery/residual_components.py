"""DISCOVERY ONLY (floats, grid sampling): connected components of E1V's void outside every region
charged by VOID2 (walls, clean triangles, corners, pockets).  Prints area, bounding box and the
squares within 0.05 of each component.  Not evidence."""
import os, sys, math
sys.dont_write_bytecode = True   # do not create caches in other workers' directories
RUN1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '20260922-01', 'struct-void2')
sys.path.insert(0, os.path.abspath(RUN1))
from sv2_kernel import *          # noqa
from sv2_regions import *         # noqa
import check_void2 as cv          # noqa


def inpoly(p, P):
    sgn = None
    for k in range(len(P)):
        A = P[k]; B = P[(k + 1) % len(P)]
        c = (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])
        if c != 0:
            if sgn is None: sgn = c > 0
            elif sgn != (c > 0): return False
    return True


def dseg(p, A, B):
    dx, dy = B[0] - A[0], B[1] - A[1]
    t = max(0, min(1, ((p[0] - A[0]) * dx + (p[1] - A[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - A[0] - t * dx, p[1] - A[1] - t * dy)


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    sq = load_e1v(); L = V; R = cv.TAU
    regs = [trapezoid(w, L, cv.HW[w]) for w in cv.HW]
    for q in sq:
        if tan_tilt(q) <= R: continue
        for nm, (O, A, B) in sorted(corner_triangles(q).items()):
            D = shrunk(O, A, B, R)
            others = [o for o in sq if o is not q and inter_area(verts(o), D) > 0]
            if all(tan_tilt(o) <= R for o in others): regs.append(D)
    for (i1, i2, sx, sy) in cv.CORNERS:
        regs.append(ic_region_window(sq, corner_setup(sq, i1, i2, sx, sy))[0])
    for a in cv.POCKETS:
        regs.append(tw_pocket(sq, *a)['poly'])
    fl = lambda P: [(float(x), float(y)) for x, y in P]
    fr = [fl(P) for P in regs]
    fs = [(q['i'], fl(verts(q))) for q in sq]
    Lf = float(L); d = Lf / N
    grid = [[False] * N for _ in range(N)]
    for a in range(N):
        for b in range(N):
            p = ((a + .5) * d, (b + .5) * d)
            if any(inpoly(p, P) for _, P in fs) or any(inpoly(p, P) for P in fr): continue
            grid[a][b] = True
    seen = [[False] * N for _ in range(N)]
    comps = []
    for a in range(N):
        for b in range(N):
            if grid[a][b] and not seen[a][b]:
                st = [(a, b)]; seen[a][b] = True; cells = []
                while st:
                    x, y = st.pop(); cells.append((x, y))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        u, w = x + dx, y + dy
                        if 0 <= u < N and 0 <= w < N and grid[u][w] and not seen[u][w]:
                            seen[u][w] = True; st.append((u, w))
                comps.append(cells)
    comps.sort(key=lambda c: -len(c))
    tot = 0
    for c in comps:
        ar = len(c) * d * d; tot += ar
        if ar < 0.002: continue
        xs = [(x + .5) * d for x, _ in c]; ys = [(y + .5) * d for _, y in c]
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        near = sorted({i for i, P in fs for (x, y) in c[::7]
                       if min(dseg(((x + .5) * d, (y + .5) * d), P[k], P[(k + 1) % 4]) for k in range(4)) < 0.03})
        walls = [w for w, v in (('L', min(xs)), ('R', Lf - max(xs)), ('B', min(ys)), ('T', Lf - max(ys))) if v < 0.03]
        print(f'area {ar:.4f} centroid ({cx:.3f},{cy:.3f}) bbox x[{min(xs):.3f},{max(xs):.3f}] y[{min(ys):.3f},{max(ys):.3f}] near squares {near} walls {walls}')
    print(f'total residual (grid) {tot:.4f}')


if __name__ == '__main__':
    main()
