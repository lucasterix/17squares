"""Zertifizierte Schatten-Zugehörigkeit (Prototyp, F/schranke, 03.10.2026).  Float mit Sicherheitsrändern; die exakte
Fassung (Brüche / gerichtete Rundung) folgt demselben Ablauf.

Aussage, die zertifiziert wird: Kein Einheitsquadrat q ⊂ K = [0, L]², dessen Inneres das Innere des konvexen Polygons C
nicht trifft, trifft die konvexe Menge U.  (Dann liegt jeder Punkt von U in Sch'(C) ⊆ Sch(p) für jedes Quadrat p ⊇ C,
sofern der Punkt außerhalb von p liegt.)

Ablauf:
1. q und int C disjunkt ⇒ q liegt in einer abgeschlossenen Stütz-Halbebene H_ψ = {x : (x − v)·n_ψ ≥ 0} von C
   (v die Ecke von C, in deren Normalenkegel ψ liegt).
2. Für ψ ∈ [ψa, ψb] (innerhalb eines Kegels) und |x − v| ≤ ρ gilt H_ψ ⊆ H̃ = {(x − v)·n_mid ≥ −ε}, ε = 2ρ sin(Δψ/4);
   ρ = max_{u∈U} |u − v| + √2 (q liegt ganz im Abstand √2 von U, wenn q U trifft).
3. Für die Lage φ ∈ [φa, φb] von q (Mittelpunkt c): q ⊂ K ⇒ c ∈ [h_min, L − h_min]²; q ⊂ H̃ ⇒
   (c − v)·n_mid ≥ g_min − ε (g = Stützfunktion des zentrierten Quadrats, Minimum über das Intervall);
   q ∩ U ≠ ∅ ⇒ c ∈ U ⊕ λ Q_φmid mit λ = 1 + Δφ/2 (Q_φ ⊆ λ Q_φmid).
4. Ist der Schnitt dieser drei konvexen Mengen leer (Polygon-Clipping), ist das Paar (ψ-, φ-Intervall) erledigt;
   sonst wird halbiert (bis zur Mindestbreite).  Gelingt es für alle Paare, ist U zertifiziert.
"""
import math
import numpy as np
import numba as nb

TWO_PI = 2 * math.pi


@nb.njit(cache=True)
def _clip(px, py, n, a, b, c, ox, oy):
    """Polygon (px, py)[:n] ∩ {a x + b y <= c}; Ergebnis in ox, oy; Rückgabe Eckenzahl"""
    m = 0
    for i in range(n):
        x0 = px[i]; y0 = py[i]; x1 = px[(i + 1) % n]; y1 = py[(i + 1) % n]
        d0 = a * x0 + b * y0 - c; d1 = a * x1 + b * y1 - c
        if d0 <= 0:
            ox[m] = x0; oy[m] = y0; m += 1
        if (d0 < 0 < d1) or (d1 < 0 < d0):
            t = d0 / (d0 - d1)
            ox[m] = x0 + t * (x1 - x0); oy[m] = y0 + t * (y1 - y0); m += 1
    return m


@nb.njit(cache=True)
def _area(px, py, n):
    s = 0.0
    for i in range(n):
        s += px[i] * py[(i + 1) % n] - px[(i + 1) % n] * py[i]
    return 0.5 * s


@nb.njit(cache=True)
def _hull(xs, ys, n, hx, hy):
    # Monotone Chain (CCW), Eingabe unsortiert
    idx = np.argsort(xs[:n] + 1e-7 * ys[:n])
    sx = xs[:n][idx]; sy = ys[:n][idx]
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
def _gmin(phia, phib, psi):
    """min über phi in [phia, phib] von h_{Q_phi}(n_psi) = (|cos(phi-psi)| + |sin(phi-psi)|)/2 (Untergrenze, sicher)"""
    # Funktion f(t) = (|cos t| + |sin t|)/2 mit t = phi - psi; Minimum 1/2 bei t = k·90°; sonst an den Rändern
    ta = phia - psi; tb = phib - psi
    k0 = math.ceil(ta / (math.pi / 2) - 1e-12); k1 = math.floor(tb / (math.pi / 2) + 1e-12)
    if k1 >= k0:
        return 0.5
    fa = (abs(math.cos(ta)) + abs(math.sin(ta))) / 2; fb = (abs(math.cos(tb)) + abs(math.sin(tb))) / 2
    return min(fa, fb) - 1e-12


@nb.njit(cache=True)
def _hmin(phia, phib):
    return _gmin(phia, phib, 0.0)


@nb.njit(cache=True)
def _box_empty(ux, uy, nu, vx, vy, psia, psib, phia, phib, rho, L, margin):
    """True, wenn für alle psi in [psia, psib] (ein Kegel der Ecke v) und phi in [phia, phib] kein q möglich ist"""
    dpsi = psib - psia; pm = 0.5 * (psia + psib)
    nx = math.cos(pm); ny = math.sin(pm)
    eps = 2 * rho * math.sin(dpsi / 4) + margin
    dphi = phib - phia; fm = 0.5 * (phia + phib)
    lam = 1 + dphi / 2 + 1e-12
    hmin = _hmin(phia, phib) - margin
    gmin = _gmin(phia, phib, pm) - margin
    # Polygon 1: U ⊕ lam Q_fm
    c = math.cos(fm) * lam / 2; s = math.sin(fm) * lam / 2
    qx = np.array([c - s, -c - s, -c + s, c + s]); qy = np.array([s + c, -s + c, -s - c, s - c])
    xs = np.empty(4 * nu); ys = np.empty(4 * nu)
    k = 0
    for i in range(nu):
        for j in range(4):
            xs[k] = ux[i] + qx[j]; ys[k] = uy[i] + qy[j]; k += 1
    hx = np.empty(4 * nu + 2); hy = np.empty(4 * nu + 2)
    m = _hull(xs, ys, k, hx, hy)
    # um margin vergrößern ist hier nicht nötig: Ränder stecken in eps, hmin, gmin
    ax = np.empty(64); ay = np.empty(64); bx = np.empty(64); by = np.empty(64)
    for i in range(m):
        ax[i] = hx[i]; ay[i] = hy[i]
    n = m
    # Box der Mittelpunkte
    for (a_, b_, c_) in ((-1.0, 0.0, -hmin), (1.0, 0.0, L - hmin), (0.0, -1.0, -hmin), (0.0, 1.0, L - hmin)):
        n = _clip(ax, ay, n, a_, b_, c_, bx, by)
        if n == 0:
            return True
        for i in range(n):
            ax[i] = bx[i]; ay[i] = by[i]
    # Halbebene (c - v)·n >= gmin - eps  <=>  -n·c <= -(v·n + gmin - eps)
    n = _clip(ax, ay, n, -nx, -ny, -(vx * nx + vy * ny + gmin - eps), bx, by)
    if n < 3:
        return True
    return abs(_area(bx, by, n)) < 1e-14


def certify_region(C, U, L, dpsi0=math.radians(4), dphi0=math.radians(4), min_d=math.radians(0.02), margin=1e-9, max_boxes=200000):
    """C: (m,2) konvexes Polygon (CCW), U: (k,2) konvexes Polygon/Strecke/Punkt.  True, wenn zertifiziert."""
    C = np.asarray(C, float); U = np.asarray(U, float)
    # CCW
    if _area(C[:, 0].copy(), C[:, 1].copy(), len(C)) < 0:
        C = C[::-1].copy()
    m = len(C)
    ux = np.ascontiguousarray(U[:, 0]); uy = np.ascontiguousarray(U[:, 1])
    nboxes = 0
    for j in range(m):
        v = C[j]; vp = C[j - 1]; vn = C[(j + 1) % m]
        # Normalenkegel der Ecke v: zwischen den äußeren Normalen der Kanten (vp, v) und (v, vn)
        e1 = v - vp; e2 = vn - v
        n1 = math.atan2(e1[1], e1[0]) - math.pi / 2     # äußere Normale (e_y, -e_x) der CCW-Kante (vp, v)
        n2 = math.atan2(e2[1], e2[0]) - math.pi / 2
        while n2 < n1:
            n2 += TWO_PI
        rho = float(np.max(np.hypot(U[:, 0] - v[0], U[:, 1] - v[1]))) + math.sqrt(2) + 1e-9
        stack = []
        npsi = max(1, int(math.ceil((n2 - n1) / dpsi0)))
        for i in range(npsi):
            pa = n1 + (n2 - n1) * i / npsi; pb = n1 + (n2 - n1) * (i + 1) / npsi
            nphi = int(math.ceil((math.pi / 2) / dphi0))
            for k in range(nphi):
                stack.append((pa, pb, (math.pi / 2) * k / nphi, (math.pi / 2) * (k + 1) / nphi))
        while stack:
            pa, pb, fa, fb = stack.pop()
            nboxes += 1
            if nboxes > max_boxes:
                return False, nboxes
            if _box_empty(ux, uy, len(U), float(v[0]), float(v[1]), pa, pb, fa, fb, rho, L, margin):
                continue
            if pb - pa < min_d and fb - fa < min_d:
                return False, nboxes
            if pb - pa >= fb - fa:
                pm = 0.5 * (pa + pb); stack.append((pa, pm, fa, fb)); stack.append((pm, pb, fa, fb))
            else:
                fm = 0.5 * (fa + fb); stack.append((pa, pb, fa, fm)); stack.append((pa, pb, fm, fb))
    return True, nboxes


# ---------------------------------------------------------------------------------------------------------------
# Zertifikat für eine ganze Box von Lagen (Mittelpunkte in einer Box im gedrehten Rahmen, Kippung in einem Intervall).
# Für jede Richtung ψ der Stützgeraden: min über die Box der Stützfunktion h_p(ψ) = c·n_ψ + h_Q(θ, ψ) >= m(ψ); damit liegt
# jede Halbebene jenseits einer Stützgeraden eines Quadrats der Box in {x : x·n_ψ >= m(ψ)}.  Gibt es für keine ψ ein
# Einheitsquadrat q ⊂ K in dieser Halbebene, das U trifft, so liegt U in Sch'(p) für jedes p der Box.

@nb.njit(cache=True)
def _box_empty_hp(ux, uy, nu, c0x, c0y, nx, ny, ell, phia, phib, L, margin):
    """leer, wenn kein q (Winkel in [phia, phib]) mit q ⊂ K, (c_q − c0)·n >= ell + h_Q(φ, ψ) und q ∩ U ≠ ∅"""
    dphi = phib - phia; fm = 0.5 * (phia + phib)
    lam = 1 + dphi / 2 + 1e-12
    hmin = _hmin(phia, phib) - margin
    pm = math.atan2(ny, nx)
    gmin = _gmin(phia, phib, pm) - margin
    c = math.cos(fm) * lam / 2; s = math.sin(fm) * lam / 2
    qx = np.array([c - s, -c - s, -c + s, c + s]); qy = np.array([s + c, -s + c, -s - c, s - c])
    xs = np.empty(4 * nu); ys = np.empty(4 * nu)
    k = 0
    for i in range(nu):
        for j in range(4):
            xs[k] = ux[i] + qx[j]; ys[k] = uy[i] + qy[j]; k += 1
    hx = np.empty(4 * nu + 2); hy = np.empty(4 * nu + 2)
    m = _hull(xs, ys, k, hx, hy)
    ax = np.empty(64); ay = np.empty(64); bx = np.empty(64); by = np.empty(64)
    for i in range(m):
        ax[i] = hx[i]; ay[i] = hy[i]
    n = m
    for (a_, b_, c_) in ((-1.0, 0.0, -hmin), (1.0, 0.0, L - hmin), (0.0, -1.0, -hmin), (0.0, 1.0, L - hmin)):
        n = _clip(ax, ay, n, a_, b_, c_, bx, by)
        if n == 0:
            return True
        for i in range(n):
            ax[i] = bx[i]; ay[i] = by[i]
    # (c − c0)·n >= ell + gmin  <=>  −n·c <= −(c0·n + ell + gmin)
    n = _clip(ax, ay, n, -nx, -ny, -(c0x * nx + c0y * ny + ell + gmin - margin), bx, by)
    if n < 3:
        return True
    return abs(_area(bx, by, n)) < 1e-14


def _maxabs_cos(alpha_lo, alpha_hi):
    """max |cos t| über t in [alpha_lo, alpha_hi]"""
    k0 = math.ceil(alpha_lo / math.pi - 1e-12); k1 = math.floor(alpha_hi / math.pi + 1e-12)
    if k1 >= k0:
        return 1.0
    return max(abs(math.cos(alpha_lo)), abs(math.cos(alpha_hi)))


def certify_box(U, c0, thm, du, dv, dth, L, dpsi0=math.radians(5), dphi0=math.radians(5), min_d=math.radians(0.05),
                margin=1e-9, max_boxes=400000):
    """U: (k,2) konvexe Menge (Strecke).  Lagen: Mittelpunkt c0 + a·e_u + b·e_v (|a| <= du/2, |b| <= dv/2, e_u = (cos thm,
    sin thm), e_v = (−sin thm, cos thm)), Kippung θ ∈ [thm − dth, thm + dth].  True: kein Einheitsquadrat q ⊂ K trifft U,
    ohne jedes Quadrat der Box zu überlappen (d. h. U ⊂ Sch'(p) für alle p der Box)."""
    U = np.asarray(U, float); ux = np.ascontiguousarray(U[:, 0]); uy = np.ascontiguousarray(U[:, 1])
    c0x, c0y = float(c0[0]), float(c0[1])
    rho = float(np.max(np.hypot(U[:, 0] - c0x, U[:, 1] - c0y))) + math.sqrt(2) + 1e-9
    npsi = int(math.ceil(2 * math.pi / dpsi0)); nphi = int(math.ceil((math.pi / 2) / dphi0))
    stack = [(2 * math.pi * i / npsi, 2 * math.pi * (i + 1) / npsi, (math.pi / 2) * k / nphi, (math.pi / 2) * (k + 1) / nphi)
             for i in range(npsi) for k in range(nphi)]
    nb_ = 0
    while stack:
        pa, pb, fa, fb = stack.pop()
        nb_ += 1
        if nb_ > max_boxes:
            return False, nb_
        pm = 0.5 * (pa + pb); hd = 0.5 * (pb - pa)
        nx, ny = math.cos(pm), math.sin(pm)
        # μ_low: Box-Ausdehnung in Richtung n (über das ψ-Intervall maximiert) und Stützfunktion der gekippten Quadrate
        au = _maxabs_cos(pm - thm - hd, pm - thm + hd)                  # |e_u·n_ψ| = |cos(ψ − thm)|
        av = _maxabs_cos(pm - thm - math.pi / 2 - hd, pm - thm - math.pi / 2 + hd)
        gq = _gmin(thm - dth, thm + dth, pm) if hd == 0 else _gmin(thm - dth - hd, thm + dth + hd, pm)
        mu_low = -(du / 2) * au - (dv / 2) * av + gq
        ell = mu_low - rho * 2 * math.sin(hd / 2) - margin
        if _box_empty_hp(ux, uy, len(U), c0x, c0y, nx, ny, ell, fa, fb, L, margin):
            continue
        if pb - pa < min_d and fb - fa < min_d:
            return False, nb_
        if pb - pa >= fb - fa:
            stack.append((pa, pm, fa, fb)); stack.append((pm, pb, fa, fb))
        else:
            fm = 0.5 * (fa + fb); stack.append((pa, pb, fa, fm)); stack.append((pa, pb, fm, fb))
    return True, nb_
