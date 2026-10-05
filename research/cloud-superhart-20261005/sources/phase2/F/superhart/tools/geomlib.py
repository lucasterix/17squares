"""Geometrie der Dualpackung (F/schranke, 01.10.2026).  Nur Float, NUMERISCH.

Konventionen (wie tbnb/kopt): T-Einheiten, Container [0, T]^2; eine LP-Zeile ist eine kanonische Platzierung
p = (x, y, theta) mit theta in [0, pi/4] und Kern-Halbseite b (geschlossenes Quadrat, Mittelwinkel des Intervalls).
Eine Site s liegt im Kern, wenn |u| <= b und |v| <= b mit (u, v) = Drehung um -theta von s - (x, y) (kopt.row).
D4-Symmetrisierung: jede Zeile verteilt ihre Duale mu gleichmäßig auf ihre verschiedenen D4-Bilder; Spiegelungen
bilden theta auf -theta ab.  Dann gilt für jede Bahn O und jedes Bild i: mu_sym(feuert i) = Summe_p mu_p a_O(p) / |O|,
also verletzt eine Bahn genau dann ihre Budgetzeile, wenn mu_sym(feuert i) > Budget (1 + lambda).
"""
import math
import numpy as np
from scipy.spatial import cKDTree

T = 4675530093604551 / 10 ** 15
D4 = [(lambda x, y: (x, y), 1), (lambda x, y: (T - x, y), -1), (lambda x, y: (x, T - y), -1), (lambda x, y: (T - x, T - y), 1),
      (lambda x, y: (y, x), -1), (lambda x, y: (T - y, x), 1), (lambda x, y: (y, T - x), 1), (lambda x, y: (T - y, T - x), -1)]


def symmetrize(placements, mu, thr=1e-9):
    """Q: (n, 6) Array [x, y, theta, b, masse, zeile] aller verschiedenen D4-Bilder der Stützzeilen."""
    out = []
    for r, ((ci, p, b), m) in enumerate(zip(placements, mu)):
        if m <= thr:
            continue
        x, y, th = p
        seen = set(); ims = []
        for f, sg in D4:
            X, Y = f(x, y)
            k = (round(X, 10), round(Y, 10), round(sg * th, 10))
            if k not in seen:
                seen.add(k); ims.append((X, Y, sg * th))
        for X, Y, th2 in ims:
            out.append((X, Y, th2, b, m / len(ims), r))
    return np.array(out, float)


def contains(Q, pts, shrink=0.0):
    """bool-Matrix [len(Q), len(pts)]: Site im (um shrink verkleinerten) geschlossenen Kern."""
    c = np.cos(Q[:, 2])[:, None]; s = np.sin(Q[:, 2])[:, None]
    dx = pts[None, :, 0] - Q[:, 0:1]; dy = pts[None, :, 1] - Q[:, 1:2]
    u = c * dx + s * dy; v = -s * dx + c * dy; b = Q[:, 3:4] - shrink
    return (np.abs(u) <= b) & (np.abs(v) <= b)


def corners(Q, half=None):
    x, y, th = Q[..., 0], Q[..., 1], Q[..., 2]
    b = Q[..., 3] if half is None else np.full_like(x, half)
    c, s = np.cos(th), np.sin(th)
    return np.stack([np.stack([x + c * a * b - s * e * b, y + s * a * b + c * e * b], -1)
                     for a, e in [(1, 1), (1, -1), (-1, -1), (-1, 1)]], -2)


def penetration(QA, QB, half=None, shrink=0.0):
    """Trennachsen-Überlappung (> 0 = Inneres überlappt) zweier Quadrate; half=None: Kerne (b - shrink)."""
    if half is None:
        A = QA.copy(); B = QB.copy(); A[..., 3] -= shrink; B[..., 3] -= shrink
        CA = corners(A); CB = corners(B)
    else:
        CA = corners(QA, half); CB = corners(QB, half)
    p = np.full(QA.shape[:-1], np.inf)
    for th in (QA[..., 2], QA[..., 2] + np.pi / 2, QB[..., 2], QB[..., 2] + np.pi / 2):
        ax = np.stack([np.cos(th), np.sin(th)], -1)
        pa = (CA * ax[..., None, :]).sum(-1); pb = (CB * ax[..., None, :]).sum(-1)
        p = np.minimum(p, np.minimum(pa.max(-1), pb.max(-1)) - np.maximum(pa.min(-1), pb.min(-1)))
    return p


def coverage_grid(placements, mu, N, thr=1e-9, shrink=0.0):
    """D4-symmetrisierte Überdeckung auf dem Gitter ((i + 1/2) T/N), wie tbnb_cg.coverage_grid."""
    h = T / N; C = np.zeros((N, N)); g = (np.arange(N) + 0.5) * h
    for (ci, p, b), m in zip(placements, mu):
        if m <= thr:
            continue
        x, y, th = p; c, s = math.cos(th), math.sin(th); bb = b - shrink
        R = bb * math.sqrt(2) + h
        i0 = max(0, int((x - R) / h)); i1 = min(N, int((x + R) / h) + 2)
        j0 = max(0, int((y - R) / h)); j1 = min(N, int((y + R) / h) + 2)
        X = g[i0:i1][:, None] - x; Y = g[j0:j1][None, :] - y
        u = c * X + s * Y; v = -s * X + c * Y
        C[i0:i1, j0:j1] += m * ((np.abs(u) <= bb) & (np.abs(v) <= bb))
    S = np.zeros_like(C)
    for Qm in (C, C.T):
        S += Qm + Qm[::-1, :] + Qm[:, ::-1] + Qm[::-1, ::-1]
    return S / 8.0, g


def refine_max(Q, tree, centers, half_window, h):
    """exakte(re) Tiefe: feines Gitter (Schritt h) im Fenster um jedes Zentrum; gibt (tiefe, punkt) je Zentrum."""
    out = []
    k = int(round(half_window / h))
    off = np.arange(-k, k + 1) * h
    G0 = np.stack(np.meshgrid(off, off, indexing='ij'), -1).reshape(-1, 2)
    for c in centers:
        J = np.array(tree.query_ball_point(c, 0.5 * math.sqrt(2) + half_window + 1e-9))
        if len(J) == 0:
            out.append((0.0, c)); continue
        pts = G0 + c[None, :]
        dep = (Q[J, 4][:, None] * contains(Q[J], pts)).sum(0)
        j = int(dep.argmax()); out.append((float(dep[j]), pts[j]))
    return out


def greedy_clique(Q, seed, nbr, conflicts_of, mass_col=4):
    C = [seed]; cand = set(conflicts_of(seed))
    while cand:
        j = max(cand, key=lambda j: Q[j, mass_col]); C.append(j)
        cand = (cand & set(conflicts_of(j))) - {j}
    return C


def common_depth(Q, idx, shrink=0.0):
    """max t mit einem Punkt, der in allen (um shrink verkleinerten) Kernen mit Rand t liegt; t >= 0: gemeinsamer Punkt."""
    from scipy.optimize import linprog
    A = []; bb = []
    for i in idx:
        x, y, th, b = Q[i, :4]; b = b - shrink; c, s = math.cos(th), math.sin(th)
        for (a1, a2, off) in [(c, s, c * x + s * y), (-s, c, -s * x + c * y)]:
            A.append([a1, a2, 1.0]); bb.append(b + off); A.append([-a1, -a2, 1.0]); bb.append(b - off)
    r = linprog([0, 0, -1], A_ub=A, b_ub=bb, bounds=[(None, None)] * 3, method='highs')
    return -r.fun if r.status == 0 else None


def triple_search(Q, tree, cand_pts, rmax=1.3, rmin=0.0, fund_only=False, top_pairs=1):
    """beste 2-aus-3-Regel je Anker a: max über Paare (b, c) der Masse mit >= 2 von {a, b, c} im Kern.
    Liefert Liste (masse, a, b, c) über alle Anker (Indizes in cand_pts)."""
    ct = cKDTree(cand_pts); best = []
    for a in range(len(cand_pts)):
        if fund_only and not (cand_pts[a][0] <= cand_pts[a][1] + 1e-12 and cand_pts[a][1] <= T / 2 + 1e-9):
            continue
        nb = [j for j in ct.query_ball_point(cand_pts[a], rmax) if j != a and np.hypot(*(cand_pts[j] - cand_pts[a])) >= rmin
              and (fund_only or j > a)]
        if len(nb) < 2:
            continue
        near = np.array(tree.query_ball_point(cand_pts[a], 0.5 * math.sqrt(2) + 1e-9))
        if len(near) == 0:
            continue
        Cm = contains(Q[near], cand_pts[[a] + nb]); m = Q[near, 4]
        A = Cm[:, 0]; R = Cm[:, 1:].astype(float)
        mab = (m[:, None] * (A[:, None] * R)).sum(0)
        mbc = R.T @ (R * m[:, None])
        mabc = (R * A[:, None]).T @ (R * m[:, None])
        tot = mab[:, None] + mab[None, :] + mbc - 2 * mabc
        np.fill_diagonal(tot, -1)
        if top_pairs <= 1:
            i, j = np.unravel_index(tot.argmax(), tot.shape)
            best.append((float(tot[i, j]), a, nb[i], nb[j]))
        else:
            iu = np.triu_indices(len(nb), 1); vals = tot[iu]
            for q in np.argsort(-vals)[:top_pairs]:
                best.append((float(vals[q]), a, nb[iu[0][q]], nb[iu[1][q]]))
    best.sort(reverse=True)
    return best


def local_max_points(cov, g, thr, mindist, nmax):
    """Gitterpunkte absteigender Überdeckung >= thr mit Mindestabstand (alle, nicht nur Fundamentalbereich)."""
    o = np.argsort(-cov, axis=None); pts = []
    tree = None
    for flat in o:
        i, j = np.unravel_index(flat, cov.shape)
        if cov[i, j] < thr:
            break
        p = np.array([g[i], g[j]])
        if pts and min(np.hypot(*(p - q)) for q in pts[-600:]) < mindist:
            continue
        pts.append(p)
        if len(pts) >= nmax:
            break
    return np.array(pts)
