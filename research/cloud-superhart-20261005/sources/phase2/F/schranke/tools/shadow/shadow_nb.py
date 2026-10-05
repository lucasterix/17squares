"""Schneller Schattentest (numba) für die Schatten-Schranke (F/schranke, 03.10.2026).  NUMERISCH.

shadow_flags(P, X, L, nphi) -> bool je Punkt: X[i] liegt außerhalb von P und kein Einheitsquadrat q (Winkel phi aus
nphi Stützstellen in [0, 90°)) im Behälter [0, L]² enthält X[i] im Inneren, ohne P zu überlappen.
Test je (Punkt, phi): zulässige Mittelpunkte = (X[i] + Q_phi) ∩ Box_phi \\ int(P ⊕ Q_phi); leer genau dann, wenn alle
Ecken des konvexen Schnitts (X[i] + Q_phi) ∩ Box_phi im Minkowski-Achteck P ⊕ Q_phi liegen.  Ecken des Schnitts =
Ecken des Vierecks in der Box, Box-Ecken im Viereck, Kantenschnittpunkte (Kandidatenmenge).  Früher Abbruch, sobald ein
Winkel eine Überdeckung erlaubt.  Gleiche Logik wie shadow_area.coverable (dort vektorisiert über Punkte).
cshadow_sites(P, X, L, nphi, nseg): Strahl-Schatten (innere Normale der nächsten Wand, ganze Strecke bis P im Schatten).
"""
import math
import numpy as np
import numba as nb


@nb.njit(cache=True)
def _hull8(px, py, qx, qy, hx, hy):
    """konvexe Hülle (CCW) der 16 Summen p_i + q_j; Ausgabe in hx, hy, Rückgabe Eckenzahl (Monotone Chain)"""
    n = 16
    ax = np.empty(n); ay = np.empty(n)
    k = 0
    for i in range(4):
        for j in range(4):
            ax[k] = px[i] + qx[j]; ay[k] = py[i] + qy[j]; k += 1
    # sortieren nach (x, y)
    idx = np.argsort(ax * 1e6 + ay)
    sx = ax[idx]; sy = ay[idx]
    # exakte Sortierung (Stabilität bei gleichen x): einfacher Einfügesort nach (x, y)
    for i in range(1, n):
        x0 = sx[i]; y0 = sy[i]; j = i - 1
        while j >= 0 and (sx[j] > x0 or (sx[j] == x0 and sy[j] > y0)):
            sx[j + 1] = sx[j]; sy[j + 1] = sy[j]; j -= 1
        sx[j + 1] = x0; sy[j + 1] = y0
    m = 0
    for i in range(n):
        while m >= 2 and (hx[m - 1] - hx[m - 2]) * (sy[i] - hy[m - 2]) - (hy[m - 1] - hy[m - 2]) * (sx[i] - hx[m - 2]) <= 1e-15:
            m -= 1
        hx[m] = sx[i]; hy[m] = sy[i]; m += 1
    t = m + 1
    for i in range(n - 2, -1, -1):
        while m >= t and (hx[m - 1] - hx[m - 2]) * (sy[i] - hy[m - 2]) - (hy[m - 1] - hy[m - 2]) * (sx[i] - hx[m - 2]) <= 1e-15:
            m -= 1
        hx[m] = sx[i]; hy[m] = sy[i]; m += 1
    return m - 1


@nb.njit(cache=True)
def _inside_strict_any_out(hx, hy, m, cx, cy):
    """True, wenn (cx, cy) streng außerhalb des konvexen CCW-Polygons liegt (Toleranz 1e-9)"""
    for i in range(m):
        ax = hx[i]; ay = hy[i]; bx = hx[(i + 1) % m]; by = hy[(i + 1) % m]
        cr = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if cr <= 1e-12:
            # auf dem Rand oder außerhalb: q berührt p höchstens (Inneres disjunkt) -> q ist zulässig (Befund 08:40:
            # mit der strengen Prüfung galt bei Spalt genau 1 der ganze Streifen fälschlich als Schatten)
            return True
    return False


@nb.njit(cache=True)
def shadow_flags(P, X, L, nphi):
    """Winkel: nphi gleichverteilte Mittelpunkte in [0, 90°) plus die kritischen Lagen 0° (wandparallel) und die Lage der
    Kanten von P (bündig an P); ohne diese verfehlt die Abtastung schmale Fenster (Spalt knapp unter 1)."""
    n = X.shape[0]
    out = np.ones(n, np.bool_)
    px = P[:, 0].copy(); py = P[:, 1].copy()
    # P als CCW sicherstellen
    a = 0.0
    for i in range(4):
        a += px[i] * py[(i + 1) % 4] - px[(i + 1) % 4] * py[i]
    if a < 0:
        px = px[::-1].copy(); py = py[::-1].copy()
    # Punkte in P (abgeschlossen) sind keine Schattenpunkte
    for k in range(n):
        ins = True
        for i in range(4):
            ax = px[i]; ay = py[i]; bx = px[(i + 1) % 4]; by = py[(i + 1) % 4]
            if (bx - ax) * (X[k, 1] - ay) - (by - ay) * (X[k, 0] - ax) < -1e-12:
                ins = False
                break
        if ins:
            out[k] = False
    hx = np.empty(20); hy = np.empty(20)
    qx = np.empty(4); qy = np.empty(4)
    cand_x = np.empty(32); cand_y = np.empty(32)
    thp = math.atan2(py[1] - py[0], px[1] - px[0]) % (math.pi / 2)
    for j in range(nphi + 2):
        if j < nphi:
            phi = (math.pi / 2) * (j + 0.5) / nphi
        elif j == nphi:
            phi = 0.0
        else:
            phi = thp
        c = math.cos(phi) / 2; s = math.sin(phi) / 2
        qx[0] = c - s; qy[0] = s + c
        qx[1] = -c - s; qy[1] = -s + c
        qx[2] = -c + s; qy[2] = -s - c
        qx[3] = c + s; qy[3] = s - c
        h = abs(c) + abs(s)
        m = _hull8(px, py, qx, qy, hx, hy)
        x0 = h; x1 = L - h; y0 = h; y1 = L - h
        for k in range(n):
            if not out[k]:
                continue
            sx = X[k, 0]; sy = X[k, 1]
            nc = 0
            # Ecken des Vierecks s + Q in der Box
            for i in range(4):
                vx = sx + qx[i]; vy = sy + qy[i]
                if vx >= x0 - 1e-12 and vx <= x1 + 1e-12 and vy >= y0 - 1e-12 and vy <= y1 + 1e-12:
                    cand_x[nc] = vx; cand_y[nc] = vy; nc += 1
            # Box-Ecken im Viereck (Viereck CCW: q-Ecken in Reihenfolge 0..3 sind CCW)
            for bi in range(4):
                bx_ = x0 if (bi == 0 or bi == 3) else x1
                by_ = y0 if bi < 2 else y1
                ins = True
                for i in range(4):
                    ax = sx + qx[i]; ay = sy + qy[i]; ex = sx + qx[(i + 1) % 4]; ey = sy + qy[(i + 1) % 4]
                    if (ex - ax) * (by_ - ay) - (ey - ay) * (bx_ - ax) < -1e-12:
                        ins = False
                        break
                if ins:
                    cand_x[nc] = bx_; cand_y[nc] = by_; nc += 1
            # Kantenschnittpunkte mit den Boxgeraden
            for i in range(4):
                ax = sx + qx[i]; ay = sy + qy[i]; ex = sx + qx[(i + 1) % 4]; ey = sy + qy[(i + 1) % 4]
                dx = ex - ax; dy = ey - ay
                for side in range(4):
                    if side < 2:
                        v = x0 if side == 0 else x1
                        if abs(dx) < 1e-15:
                            continue
                        t = (v - ax) / dx
                        if t < -1e-12 or t > 1 + 1e-12:
                            continue
                        yy = ay + t * dy
                        if yy < y0 - 1e-9 or yy > y1 + 1e-9:
                            continue
                        cand_x[nc] = v; cand_y[nc] = yy; nc += 1
                    else:
                        v = y0 if side == 2 else y1
                        if abs(dy) < 1e-15:
                            continue
                        t = (v - ay) / dy
                        if t < -1e-12 or t > 1 + 1e-12:
                            continue
                        xx = ax + t * dx
                        if xx < x0 - 1e-9 or xx > x1 + 1e-9:
                            continue
                        cand_x[nc] = xx; cand_y[nc] = v; nc += 1
            for i in range(nc):
                if _inside_strict_any_out(hx, hy, m, cand_x[i], cand_y[i]):
                    out[k] = False
                    break
    return out


def ray_dir(X, L):
    d = np.stack([X[:, 1], L - X[:, 1], X[:, 0], L - X[:, 0]], axis=1)
    k = np.argmin(d, axis=1)
    D = np.array([(0.0, 1.0), (0.0, -1.0), (1.0, 0.0), (-1.0, 0.0)])
    return D[k]


def ray_entry(P, X, D):
    a = 0.0
    for i in range(4):
        a += P[i, 0] * P[(i + 1) % 4, 1] - P[(i + 1) % 4, 0] * P[i, 1]
    Pc = P if a > 0 else P[::-1]
    t0 = np.zeros(len(X)); t1 = np.full(len(X), np.inf)
    for i in range(4):
        a_, c_ = Pc[i], Pc[(i + 1) % 4]
        nx, ny = c_[1] - a_[1], -(c_[0] - a_[0])
        num = (nx * a_[0] + ny * a_[1]) - (X[:, 0] * nx + X[:, 1] * ny)
        den = D[:, 0] * nx + D[:, 1] * ny
        with np.errstate(divide='ignore', invalid='ignore'):
            t = num / den
        ent = den < -1e-15; ext = den > 1e-15; par = ~(ent | ext)
        t0 = np.where(ent, np.maximum(t0, t), t0)
        t1 = np.where(ext, np.minimum(t1, t), t1)
        t1 = np.where(par & (num < 0), -np.inf, t1)
    return np.where(t0 < t1 - 1e-12, t0, np.inf)


def cshadow_mask(P, X, L, nphi, nseg=6):
    """Strahl-Schatten: bool je Punkt"""
    D = ray_dir(X, L)
    t = ray_entry(P, X, D)
    hit = np.isfinite(t) & (t > 1e-12)
    res = np.zeros(len(X), bool)
    idx = np.where(hit)[0]
    if len(idx) == 0:
        return res
    sh = shadow_flags(P, np.ascontiguousarray(X[idx]), L, nphi)
    idx = idx[sh]
    if len(idx) == 0:
        return res
    fr = (np.arange(1, nseg + 1) / (nseg + 1))[None, :, None]
    Y = (X[idx][:, None, :] + fr * (t[idx][:, None, None] * D[idx][:, None, :])).reshape(-1, 2)
    ok = shadow_flags(P, np.ascontiguousarray(Y), L, nphi).reshape(len(idx), nseg).all(axis=1)
    res[idx[ok]] = True
    return res


def ray_entry_dir(P, X, D):
    return ray_entry(P, X, D)


def cshadow_mask_dir(P, X, D, L, nphi, nseg=6):
    """Strahl-Schatten mit vorgegebener Richtung je Punkt (D: (n,2) Einheitsvektoren)"""
    t = ray_entry(P, X, D)
    hit = np.isfinite(t) & (t > 1e-12)
    res = np.zeros(len(X), bool)
    idx = np.where(hit)[0]
    if len(idx) == 0:
        return res
    sh = shadow_flags(P, np.ascontiguousarray(X[idx]), L, nphi)
    idx = idx[sh]
    if len(idx) == 0:
        return res
    fr = (np.arange(1, nseg + 1) / (nseg + 1))[None, :, None]
    Y = (X[idx][:, None, :] + fr * (t[idx][:, None, None] * D[idx][:, None, :])).reshape(-1, 2)
    ok = shadow_flags(P, np.ascontiguousarray(Y), L, nphi).reshape(len(idx), nseg).all(axis=1)
    res[idx[ok]] = True
    return res


def dir_fields(X, L):
    """äquivariante Richtungsfelder je Site: dict Name -> (D (n,2), gültig (n,) bool).
    A: innere Normale der nächsten Wand; B: zur Behältermitte; C: Normale um 45° zur näheren Ecke gedreht;
    E: Normale um 45° von der näheren Ecke weg gedreht.  Gleichstände (Diagonale bzw. Wandmitte) ungültig."""
    d = np.stack([X[:, 1], L - X[:, 1], X[:, 0], L - X[:, 0]], axis=1)
    k = np.argmin(d, axis=1); ds = np.sort(d, axis=1)
    okA = (ds[:, 1] - ds[:, 0]) > 1e-9
    N = np.array([(0.0, 1.0), (0.0, -1.0), (1.0, 0.0), (-1.0, 0.0)])[k]
    # Tangente zur näheren Ecke: unten/oben Wand -> x-Richtung, links/rechts -> y-Richtung
    tx = np.where(X[:, 0] < L / 2, -1.0, 1.0); ty = np.where(X[:, 1] < L / 2, -1.0, 1.0)
    T = np.where((k < 2)[:, None], np.stack([tx, np.zeros(len(X))], 1), np.stack([np.zeros(len(X)), ty], 1))
    mid = np.where(k < 2, np.abs(X[:, 0] - L / 2) < 1e-9, np.abs(X[:, 1] - L / 2) < 1e-9)
    C = (N + T) / math.sqrt(2); E = (N - T) / math.sqrt(2)
    c0 = np.array([L / 2, L / 2]); B = c0[None, :] - X
    nb = np.linalg.norm(B, axis=1); okB = nb > 1e-9
    B = B / np.where(nb > 0, nb, 1)[:, None]
    return dict(A=(N, okA), B=(B, okB), C=(C, okA & ~mid), E=(E, okA & ~mid))
