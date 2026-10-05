"""Schatten eines Einheitsquadrats an der Wand (F/schranke, 03.10.2026).  NUMERISCH, Erkundung.

Schatten(p) = Punkte s des Behälters außerhalb von p, die von keinem Einheitsquadrat q im Behälter überdeckt werden
können, das p nicht überlappt.  Test je Site s und Winkel phi von q: zulässige Mittelpunkte von q sind
(s + int Q_phi) ∩ Box_phi \\ int(p ⊕ Q_phi); diese Menge ist genau dann leer, wenn alle Ecken von (s + Q_phi) ∩ Box_phi in
p ⊕ Q_phi liegen (beide konvex).  Ecken des Schnitts zweier konvexer Vierecke: Ecken des einen im anderen und
Kantenschnittpunkte (Kandidatenmenge, alle 24 vektorisiert).  phi wird abgetastet (Näherung: der Schatten wird eher
überschätzt, wenn ein enges phi-Fenster verfehlt wird).
usage: .venv_ana/bin/python tools/shadow/shadow_area.py [--h 0.01] [--nphi 360]
"""
import math, argparse
import numpy as np

L = 4.675530093604551


def sq(cx, cy, th):
    c, s = math.cos(th) / 2, math.sin(th) / 2
    return np.array([(cx + c - s, cy + s + c), (cx - c - s, cy - s + c), (cx - c + s, cy - s - c), (cx + c + s, cy + s - c)])


def hull(pts):
    pts = sorted(set(map(tuple, np.round(np.asarray(pts), 12))))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return np.array(lo[:-1] + up[:-1])


def halfplanes(poly):
    """CCW-Polygon -> (A, b) mit innen: A x <= b"""
    n = len(poly); A = []; b = []
    for i in range(n):
        a, c = poly[i], poly[(i + 1) % n]
        nx, ny = c[1] - a[1], -(c[0] - a[0])           # äußere Normale für CCW
        A.append((nx, ny)); b.append(nx * a[0] + ny * a[1])
    return np.array(A), np.array(b)


def ccw(poly):
    a = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % len(poly)]
        a += x0 * y1 - x1 * y0
    return poly if a > 0 else poly[::-1]


def coverable(P, sites, phi):
    """bool je Site: es gibt q (Winkel phi) im Behälter, q enthält s, q überlappt P nicht"""
    Q = ccw(sq(0, 0, phi)); h = (abs(math.cos(phi)) + abs(math.sin(phi))) / 2
    M = ccw(hull(np.array([a + b for a in P for b in Q])))
    MA, Mb = halfplanes(M)
    # Box der zulässigen Mittelpunkte
    x0, x1, y0, y1 = h, L - h, h, L - h
    if x0 > x1:
        return np.zeros(len(sites), bool)
    B = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    BA, Bb = halfplanes(B)
    QA, Qb = halfplanes(Q)
    n = len(sites)
    S = sites[:, None, :] + Q[None, :, :]                       # (n,4,2) Ecken von s+Q
    cand = []; ok = []
    # (a) Ecken von s+Q in der Box
    inB = np.all(np.einsum('ij,nkj->nki', BA, S) <= Bb[None, None, :] + 1e-12, axis=2)
    cand.append(S); ok.append(inB)
    # (b) Box-Ecken in s+Q: B - s in Q
    D = B[None, :, :] - sites[:, None, :]
    inQ = np.all(np.einsum('ij,nkj->nki', QA, D) <= Qb[None, None, :] + 1e-12, axis=2)
    cand.append(np.broadcast_to(B[None], (n, 4, 2))); ok.append(inQ)
    # (c) Kanten von s+Q mit Boxgeraden
    for k in range(4):
        a = S[:, k, :]; c = S[:, (k + 1) % 4, :]; d = c - a
        for j in range(4):
            nj = BA[j]; bj = Bb[j]
            den = d @ nj
            with np.errstate(divide='ignore', invalid='ignore'):
                t = (bj - a @ nj) / den
            pt = a + t[:, None] * d
            v = (np.abs(den) > 1e-14) & (t >= -1e-12) & (t <= 1 + 1e-12)
            v &= np.all(pt @ BA.T <= Bb[None, :] + 1e-9, axis=1)
            cand.append(pt[:, None, :]); ok.append(v[:, None])
    C = np.concatenate(cand, axis=1); V = np.concatenate(ok, axis=1)
    # Kandidat außerhalb von M (streng)?
    out = np.any(np.einsum('ij,nkj->nki', MA, C) > Mb[None, None, :] + 1e-9, axis=2)
    return np.any(out & V, axis=1)


def shadow_mask(P, sites, nphi):
    Pc = ccw(P); PA, Pb = halfplanes(Pc)
    inP = np.all(sites @ PA.T <= Pb[None, :] + 1e-12, axis=1)
    sh = ~inP
    for j in range(nphi):
        idx = np.where(sh)[0]
        if len(idx) == 0:
            break
        phi = (math.pi / 2) * (j + 0.5) / nphi
        cov = coverable(Pc, sites[idx], phi)
        sh[idx[cov]] = False
    return sh


def under_mask(P, G):
    """Punkte unterhalb des unteren Randes von P (gleiche x-Spanne)"""
    lo = np.full(len(G), np.inf)
    for k in range(4):
        a, b = P[k], P[(k + 1) % 4]
        if abs(b[0] - a[0]) < 1e-14:
            continue
        t = (G[:, 0] - a[0]) / (b[0] - a[0])
        yy = a[1] + t * (b[1] - a[1])
        m = (t >= 0) & (t <= 1)
        lo = np.where(m, np.minimum(lo, yy), lo)
    return G[:, 1] < lo


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--h', type=float, default=0.01); ap.add_argument('--nphi', type=int, default=360)
    a = ap.parse_args()
    h = a.h
    print('Wandquadrat (Mitte der Wand), Schatten = unerreichbare Punkte unter p', flush=True)
    for th_deg in (2, 5, 10, 15, 20, 25, 30, 35, 40, 45):
        th = math.radians(th_deg)
        row = []
        for lift in (0.0, 0.01, 0.03, 0.06, 0.1):
            hw = (math.cos(th) + math.sin(th)) / 2
            cx, cy = 2.3, hw + lift
            P = sq(cx, cy, th)
            xs = np.arange(cx - hw, cx + hw, h) + h / 2
            ys = np.arange(0, 1.2, h) + h / 2
            G = np.array([(x, y) for x in xs for y in ys])
            G = G[under_mask(P, G)]
            sh = shadow_mask(P, G, a.nphi)
            row.append('%.2f: %.3f/%.3f' % (lift, sh.sum() * h * h, len(G) * h * h))
        print('theta %2d°  (Abstand: Schatten/Fläche unter p)  ' % th_deg + '  '.join(row), flush=True)


if __name__ == '__main__':
    main()
