# SUPERSEDED (kept for provenance): vertex-based contact detection over-constrains at vertex-vertex
# contacts; use dlocal3.py (Minkowski-difference contacts) and dlocal4.py (tilts free).  dlocal.py still
# provides simplex_phase1 and dist_poly used by dlocal3/dlocal4.
# DISCOVERY ONLY (floats): which contacts of E1's stress support could be relaxed in R_wall?
# A contact (vertex v of square j on the boundary of square i) can open into an overlap without
# violating R_wall to first order only if v is outside cl(Cert_i) or outside cl(Cert_j)
# (Cert = O u container-aware two-line certified set).  E1 geometry with its own tilts (floats).
import json, math, re, sys, os
import dwall as D
sys.path.insert(0, '..')
import wall_core as W

def dist_poly(p, P):
    # distance from p to convex polygon P (0 if inside)
    inside = True
    best = 1e9
    k = len(P)
    for e in range(k):
        A, B = P[e], P[(e + 1) % k]
        ex, ey = B[0] - A[0], B[1] - A[1]
        ln2 = ex * ex + ey * ey
        if ln2 < 1e-30:
            continue
        cr = ex * (p[1] - A[1]) - ey * (p[0] - A[0])
        if cr < -1e-13:
            inside = False
        t = max(0.0, min(1.0, ((p[0] - A[0]) * ex + (p[1] - A[1]) * ey) / ln2))
        q = (A[0] + t * ex, A[1] + t * ey)
        best = min(best, math.hypot(p[0] - q[0], p[1] - q[1]))
    return 0.0 if inside else best

def main():
    d = json.load(open(os.path.join(D.ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')))
    L = float(d['L'])
    sq = [W.Sq(float(q['x']), float(q['y']), float(q['cos']), float(q['sin'])) for q in d['squares']]
    pcs = []
    for s in sq:
        P = [W.shift(W.piece_O(s), (s.cx, s.cy))] if s.sa > 1e-12 else []
        P += [Pp for (_, Pp) in W.wall_pieces(s, L)]
        pcs.append(P)
    free = []
    for s in sq:
        P = []
        if s.sa > 1e-12:
            for f in (W.piece_O, W.piece_Z, W.piece_D):
                P.append(W.shift(f(s), (s.cx, s.cy)))
        else:
            P.append(s.vertices())
        free.append(P)
    for st in d['stress_support']:
        c = st['constraint']
        m = re.match(r'pair o(\d+) m(\d) <- sq(\d+) v(\d)', c)
        if not m:
            continue
        i, k, j, l = map(int, m.groups())
        # vertex of j nearest to the boundary of i
        best = None
        for v in sq[j].vertices():
            dv = abs(max(abs((v[0] - sq[i].cx) * n[0] + (v[1] - sq[i].cy) * n[1]) for n in (sq[i].n1, sq[i].n2)) - 0.5)
            if best is None or dv < best[0]:
                best = (dv, v)
        v = best[1]
        di = min(dist_poly(v, P) for P in pcs[i])
        dj = min(dist_poly(v, P) for P in pcs[j])
        fi = min(dist_poly(v, P) for P in free[i])
        fj = min(dist_poly(v, P) for P in free[j])
        rw = 'RELAXABLE' if (di > 1e-7 or dj > 1e-7) else 'locked'
        ro = 'relaxable' if (fi > 1e-7 or fj > 1e-7) else 'locked'
        print('%-28s lam %.4f  contact-err %.1e  dist to Cert_i %.4f Cert_j %.4f  R_wall: %-9s | R_off: %s' % (
            c, st['lambda'], best[0], di, dj, rw, ro))

main()
