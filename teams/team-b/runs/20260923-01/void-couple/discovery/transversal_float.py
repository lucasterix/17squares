"""DISCOVERY ONLY (floats): transversal-integrality void on E1V.
Family F = squares of the common orientation of square 0 (0,3,4,5,8,13).  For lines parallel to an
edge direction d of F (d = u or v), cut the line inside [0,L]^2 by all NON-F squares (closed) and the
container boundary; on each component sigma, only F-squares can cross, each with a chord of length
exactly 1, so void(sigma) >= |sigma| - floor(|sigma|).  Integrate over the line offset.
Prints the certified total, the exact line void total (= area of the swept complement minus F cover),
and per-component-type diagnostics.  Not evidence."""
import os, sys, math
sys.dont_write_bytecode = True   # do not create caches in other workers' directories
RUN1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '20260922-01', 'struct-void2')
sys.path.insert(0, os.path.abspath(RUN1))
from sv2_kernel import *          # noqa


def chord(P, o, d):
    """parameter interval of line o + t d inside convex polygon P (closed), or None."""
    t0, t1 = -1e18, 1e18
    n = len(P)
    # ccw
    A = sum(P[k][0] * P[(k + 1) % n][1] - P[(k + 1) % n][0] * P[k][1] for k in range(n))
    if A < 0: P = P[::-1]
    for k in range(n):
        a, b = P[k], P[(k + 1) % n]
        # inside: cross(b-a, z-a) >= 0
        ex, ey = b[0] - a[0], b[1] - a[1]
        f0 = ex * (o[1] - a[1]) - ey * (o[0] - a[0])
        fd = ex * d[1] - ey * d[0]
        if abs(fd) < 1e-15:
            if f0 < 0: return None
        elif fd > 0: t0 = max(t0, -f0 / fd)
        else: t1 = min(t1, -f0 / fd)
    return (t0, t1) if t1 > t0 else None


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    sq = load_e1v(); Lf = float(V)
    c0, s0 = float(sq[0]['c']), float(sq[0]['s'])
    Fset = {q['i'] for q in sq if abs(float(q['c']) - c0) < 1e-12 and abs(float(q['s']) - s0) < 1e-12}
    print('F =', sorted(Fset))
    Ps = {q['i']: [(float(x), float(y)) for x, y in verts(q)] for q in sq}
    box = [(0, 0), (Lf, 0), (Lf, Lf), (0, Lf)]
    for name, d, nrm in (('u-lines', (c0, s0), (-s0, c0)), ('v-lines', (-s0, c0), (c0, s0))):
        # offsets: w = nrm . z ranges over the projection of the box
        ws = [nrm[0] * x + nrm[1] * y for x, y in box]
        w0, w1 = min(ws), max(ws); dw = (w1 - w0) / N
        cert = 0.0; voidtot = 0.0; ncomp = 0
        hist = {}
        for k in range(N):
            w = w0 + (k + .5) * dw
            o = (w * nrm[0], w * nrm[1])
            cb = chord(box, o, d)
            if cb is None: continue
            obst = []
            for i, P in Ps.items():
                if i in Fset: continue
                c = chord(P, o, d)
                if c is not None: obst.append(c)
            obst.sort()
            # components of [cb0, cb1] minus union of obstacle intervals
            comps = []; cur = cb[0]
            for a, b in obst:
                if a > cur: comps.append((cur, min(a, cb[1])))
                cur = max(cur, b)
            if cur < cb[1]: comps.append((cur, cb[1]))
            for a, b in comps:
                if b <= a: continue
                ln = b - a
                fcov = 0.0
                for i in Fset:
                    c = chord(Ps[i], o, d)
                    if c is not None:
                        fcov += max(0.0, min(b, c[1]) - max(a, c[0]))
                cert += (ln - math.floor(ln + 1e-12)) * dw
                voidtot += (ln - fcov) * dw
                nF = round(fcov)
                key = (math.floor(ln + 1e-12), nF)
                hist[key] = hist.get(key, 0.0) + (ln - fcov) * dw
                ncomp += 1
        print(f'{name}: certified sum frac = {cert:.4f}; actual void on components = {voidtot:.4f}')
        for key in sorted(hist): print('   floor|sigma|, #F chords', key, f'void {hist[key]:.4f}')


if __name__ == '__main__':
    main()
