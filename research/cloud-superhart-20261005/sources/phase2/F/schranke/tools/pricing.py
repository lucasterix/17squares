"""Bepreisung neuer Spalten aus der Dualpackung (F/schranke, 01.10.2026).  NUMERISCH.

price_points_exact: Punkt-Sites an Maxima der D4-symmetrisierten Tiefe; Gitter 1e-3, lokal auf 1e-4 verfeinert,
  robuste Lage (Mittel der fast-maximalen Punkte), Fundamentalbereich x <= y <= T/2, Mindestabstand.
price_triples: 2-aus-3-Schwellen (Budget 1) aus lokalen Überdeckungsmaxima (Gitter 0,004), je Anker das beste Paar,
  danach koordinatenweise lokale Verbesserung der drei Sites und robuste Lage.
Reduzierte Kosten (Bahn O, Bild i): rc = |O| (Budget (1 + lambda) - mu_sym(feuert i)); bepreist wird mit der
D4-symmetrisierten Masse (geomlib).  Die exakte Endprüfung macht rulecg.py mit dem OrbitSystem selbst.
"""
import math
import numpy as np
from scipy.spatial import cKDTree
import geomlib as gl

T = gl.T


def depth_at(Q, tree, pts):
    out = np.zeros(len(pts))
    for k, p in enumerate(pts):
        J = tree.query_ball_point(p, 0.5 * math.sqrt(2) + 1e-9)
        if J:
            J = np.array(J); out[k] = float((Q[J, 4] * gl.contains(Q[J], p[None, :])[:, 0]).sum())
    return out


def robust_point(Q, tree, c, half_window=0.0015, h=1e-4, tol=1e-9):
    """bester Punkt im Fenster; robust = Mittel der Punkte mit Tiefe >= max - tol, falls dort die Tiefe hält."""
    k = int(round(half_window / h)); off = np.arange(-k, k + 1) * h
    pts = np.stack(np.meshgrid(off, off, indexing='ij'), -1).reshape(-1, 2) + c[None, :]
    J = np.array(tree.query_ball_point(c, 0.5 * math.sqrt(2) + half_window + 1e-9))
    if len(J) == 0:
        return 0.0, c
    dep = (Q[J, 4][:, None] * gl.contains(Q[J], pts)).sum(0)
    mx = dep.max(); top = pts[dep >= mx - tol]
    cand = top.mean(0)
    dc = float((Q[J, 4] * gl.contains(Q[J], cand[None, :])[:, 0]).sum())
    if dc >= mx - tol:
        return float(dc), cand
    # sonst: der Top-Punkt mit dem größten Abstand zu Nicht-Top-Punkten
    rest = pts[dep < mx - tol]
    if len(rest) == 0:
        return float(mx), top[0]
    d = cKDTree(rest).query(top)[0]
    return float(mx), top[int(d.argmax())]


def price_points_exact(placements, mu, Q, tree, lam, npts, mindist=0.005, existing=None, N=4675, nref=1500):
    """Kandidaten (x, y, Tiefe) im Fundamentalbereich, absteigend; existing: Menge nativer Sites (für Ausschluss)."""
    C, g = gl.coverage_grid(placements, mu, N)
    covmax = float(C.max())
    fund = (g[:, None] <= g[None, :] + 1e-12) & (g[None, :] <= T / 2 + 1e-9)
    thr = 1.0 + lam + 1e-6
    C[~fund] = 0.0
    sel = np.nonzero(C.ravel() >= thr - 0.05)[0]          # Gitter unterschätzt Splitter: auch knapp darunter verfeinern
    sel = sel[np.argsort(-C.ravel()[sel])]
    cells = []; ctree_pts = []
    for flat in sel:
        i, j = np.unravel_index(flat, C.shape)
        p = np.array([g[i], g[j]])
        if ctree_pts and min(np.hypot(*(p - q)) for q in ctree_pts[-300:]) < 0.003:
            continue
        cells.append(p); ctree_pts.append(p)
        if len(cells) >= nref:
            break
    del C
    cand = []
    for c in cells:
        dep, p = robust_point(Q, tree, c)
        if dep > thr and p[0] <= p[1] + 1e-12 and p[1] <= T / 2:
            cand.append((dep, p))
    cand.sort(key=lambda z: -z[0])
    out = []
    for dep, p in cand:
        if all(np.hypot(*(p - q)) >= mindist for _, q in out):
            out.append((dep, p))
        if len(out) >= npts:
            break
    return [(float(p[0]), float(p[1]), float(d)) for d, p in out], covmax, len(cand)


def triple_mass(Q, tree, S3):
    near = tree.query_ball_point(S3.mean(0), 0.5 * math.sqrt(2) + np.max(np.hypot(*(S3 - S3.mean(0)).T)) + 1e-9)
    if not near:
        return 0.0
    near = np.array(near); Cm = gl.contains(Q[near], S3)
    return float(Q[near, 4][Cm.sum(1) >= 2].sum())


def improve_triple(Q, tree, S3, step=0.002, k=8, rounds=2):
    """koordinatenweise: jede Site auf einem (2k+1)^2-Gitter verschieben, beste Masse; danach robuste Lage."""
    S3 = S3.copy(); best = triple_mass(Q, tree, S3)
    off = np.arange(-k, k + 1) * step
    grid = np.stack(np.meshgrid(off, off, indexing='ij'), -1).reshape(-1, 2)
    for _ in range(rounds):
        for a in range(3):
            near = np.array(tree.query_ball_point(S3.mean(0), 0.5 * math.sqrt(2) + 1.0))
            Qn = Q[near]; m = Qn[:, 4]
            others = [b for b in range(3) if b != a]
            Co = gl.contains(Qn, S3[others]).sum(1)          # Zahl der anderen Sites im Kern
            P = S3[a][None, :] + grid
            Ca = gl.contains(Qn, P)                           # near x Gitter
            fired = ((Co[:, None] + Ca) >= 2)
            mass = (m[:, None] * fired).sum(0)
            mx = mass.max()
            if mx > best + 1e-12:
                top = P[mass >= mx - 1e-12]
                cen = top.mean(0)
                S_try = S3.copy(); S_try[a] = cen
                mc = triple_mass(Q, tree, S_try)
                if mc >= mx - 1e-12:
                    S3 = S_try; best = mc
                else:
                    S3[a] = top[len(top) // 2]; best = triple_mass(Q, tree, S3)
    return best, S3


def price_triples(Q, tree, cov4, g4, lam, R, nanchor=2000, improve_top=None, top_pairs=1, dedup=0.01):
    """beste 2-aus-3-Regeln: Liste dict(sites=[(x,y)]*3, kind='thr', k=2, coeffs=(1,1,1), mass=...)."""
    cand = gl.local_max_points(cov4, g4, 0.85, 0.03, nanchor)
    best = gl.triple_search(Q, tree, cand, fund_only=True, top_pairs=top_pairs)
    thr = 1.0 + lam + 1e-6
    out = []
    improve_top = improve_top or 2 * R
    chosen = []
    for v, a, b, c in best:
        if len(chosen) >= improve_top or v <= thr - 0.02:
            break
        cen = cand[[a, b, c]].mean(0)
        if any(np.hypot(*(cen - q)) < dedup for q in chosen):
            continue
        chosen.append(cen)
        S3 = cand[[a, b, c]].copy()
        m2, S3b = improve_triple(Q, tree, S3)
        if m2 > thr:
            out.append(dict(sites=[tuple(map(float, s)) for s in S3b], kind='thr', k=2, coeffs=(1, 1, 1), mass=m2, mass0=v))
    out.sort(key=lambda r: -r['mass'])
    return out, len(cand), (best[0][0] if best else 0.0)


def cluster_points(Q, tree, cands, lam, offsets=(0.002, 0.004), maxper=8, total=None):
    """Bündel (03.10.2026, Befund tools/evasion_probe.py: das LP weicht neuen Punkt-Sites um ~0,002 aus): zu jedem
    Kandidaten (x, y, Tiefe) die Nachbarpunkte im Abstand d in ±x, ±y und diagonal, sofern ihre Tiefe > 1 + lam
    (unter der aktuellen Dualen) ist.  Rückgabe: zusätzliche Kandidaten (x, y, Tiefe), Fundamentalbereich."""
    thr = 1.0 + lam + 1e-6
    out = []
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (0.7071, 0.7071), (-0.7071, 0.7071), (0.7071, -0.7071), (-0.7071, -0.7071)]
    for x, y, dep in cands:
        P = np.array([[x + d * u, y + d * v] for d in offsets for u, v in dirs])
        dd = depth_at(Q, tree, P)
        k = 0
        for (px, py), dv in sorted(zip(P.tolist(), dd.tolist()), key=lambda z: -z[1]):
            if dv <= thr or k >= maxper:
                break
            if px <= py + 1e-12 and py <= T / 2:
                out.append((float(px), float(py), float(dv))); k += 1
        if total and len(out) >= total:
            break
    return out

