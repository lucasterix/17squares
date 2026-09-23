"""DISCOVERY ONLY (floats): render E1V with VOID2's charged regions to a PNG for visual inspection.
Not evidence.  Colours: tilted-50.195 squares blue, square 7 purple, axis squares grey,
VOID2 charged regions green (wall trapezoids light green), remaining void red.
Usage: python render_e1v.py [N] [out.png]"""
import os, sys, math, zlib, struct
sys.dont_write_bytecode = True   # do not create caches in other workers' directories
RUN1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '20260922-01', 'struct-void2')
sys.path.insert(0, os.path.abspath(RUN1))
from sv2_kernel import *          # noqa
from sv2_regions import *         # noqa
import check_void2 as cv          # noqa


def png(path, W, H, rows):
    raw = b''.join(b'\x00' + bytes(r) for r in rows)
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def inpoly(p, P):
    sgn = None
    for k in range(len(P)):
        A = P[k]; B = P[(k + 1) % len(P)]
        c = (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])
        if c != 0:
            if sgn is None: sgn = c > 0
            elif sgn != (c > 0): return False
    return True


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 700
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'e1v.png')
    sq = load_e1v(); L = V; R = cv.TAU
    walls = [trapezoid(w, L, cv.HW[w]) for w in cv.HW]
    regs = []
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
    fw = [fl(P) for P in walls]; fr = [fl(P) for P in regs]
    fs = [(q['i'], fl(verts(q)), float(tan_tilt(q))) for q in sq]
    Lf = float(L); rows = []
    for b in range(N):
        row = []
        y = (N - 1 - b + .5) * Lf / N
        for a in range(N):
            x = (a + .5) * Lf / N; p = (x, y); col = None
            for i, P, tt in fs:
                if inpoly(p, P):
                    col = (170, 170, 170) if tt < 0.01 else ((150, 110, 200) if i == 7 else (110, 150, 220)); break
            if col is None:
                if any(inpoly(p, P) for P in fr): col = (60, 170, 60)
                elif any(inpoly(p, P) for P in fw): col = (170, 230, 170)
                else: col = (230, 40, 40)
            row += col
        rows.append(row)
    png(out, N, N, rows)
    print('wrote', out)


if __name__ == '__main__':
    main()
