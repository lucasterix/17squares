"""Schattenboxen im LP-System (F/schranke, 03.10.2026).  NUMERISCH bis zur Zertifizierung der Bibliothek.

install(S, L, lib_path): ergänzt ein kopt.OrbitSystem S um Strahl-Schatten (Feld A, nächste Wand) aus der Box-Bibliothek
(tools/shadow/wall_boxes.py).  Danach liefern
  - S.fs.boxes(th, b, W)   zusätzlich zu den Kernboxen je Wand-Site s (Gewicht der Punkt-Bahn von s) die Schattenboxen;
  - S.row_sparse(p, b)     zusätzlich die Schatten-Treffer (dieselben Boxen, also dieselbe Funktion wie der Sweep).
Damit laufen LP, Separation (Sweep) und Float-Prüfung (true_check, Klassenminima) unverändert mit a' = a + Schatten.

Boxen: Bibliothek je (Tabellenkippung θ_i, Höhenklasse) im gedrehten Rahmen von θ_i, relativ zur Site an der unteren Wand
(x = 0).  Für einen Sweep-Winkel th und eine Site an Wand W: Wand-Abbildung (unten (x, y); oben (x, L − y); links (y, x);
rechts (y, L − x)), Wandkippung t = (±th bzw. 90° − th) mod 90°, über 45° gespiegelt (x ↦ −x).  Box-Ecken zurück in
globale Mittelpunkt-Koordinaten und in den Sweep-Rahmen von th; das achsenparallele Innenrechteck (mittlere Ecken-
koordinaten) wird verwendet.  Gültigkeit je Box: Strahl-Schatten für alle Kippungen im Block θ_i ± dth/2, Abweichung
|t − θ_i| <= dth/2 (sonst keine Boxen).
"""
import math, pickle
import numpy as np


class ShadowLib:
    def __init__(self, path, L):
        d = pickle.load(open(path, 'rb'))
        self.lib = d['lib']; self.th = np.asarray(d['thetas']); self.dth = float(d['dth']); self.dh = float(d['dh'])
        self.nh = len(d['hbins']); self.L = L
        # je (i_theta, i_h): Array (k, 4)
        self.arr = {k: np.asarray(v, float).reshape(-1, 4) for k, v in self.lib.items() if len(v)}

    def wall_frame(self, X):
        """nächste Wand je Site, Höhe, Lage entlang der Wand (Wandrahmen), gültig (kein Gleichstand)"""
        L = self.L
        d = np.stack([X[:, 1], L - X[:, 1], X[:, 0], L - X[:, 0]], axis=1)
        k = np.argmin(d, axis=1); ds = np.sort(d, axis=1)
        ok = (ds[:, 1] - ds[:, 0]) > 1e-9
        xw = np.where(k == 0, X[:, 0], np.where(k == 1, X[:, 0], X[:, 1]))
        h = ds[:, 0]
        return k, xw, h, ok


def to_wall(w, x, y, L):
    if w == 0:
        return x, y
    if w == 1:
        return x, L - y
    if w == 2:
        return y, x
    return y, L - x


def from_wall(w, xw, yw, L):
    if w == 0:
        return xw, yw
    if w == 1:
        return xw, L - yw
    if w == 2:
        return yw, xw
    return L - yw, xw


def wall_tilt(w, thd):
    if w == 0 or w == 3:
        return thd % 90.0
    if w == 1:
        return (-thd) % 90.0
    return (90.0 - thd) % 90.0


def install(S, L, lib_path, hmax=1.0):
    if getattr(S, '_shadow', None) is not None:          # idempotent: nie doppelt einbauen (Doppelzählung)
        return S
    lib = ShadowLib(lib_path, L)
    X = S.xy
    kw, xw, h, ok = lib.wall_frame(X)
    # Punkt-Bahn je Site (Feld A)
    pt_orb = np.full(len(X), -1, np.int64)
    for o, ob in enumerate(S.orbits):
        if ob['kind'] == 'pt':
            for im in ob['images']:
                if len(im) == 1:
                    pt_orb[im[0]] = o
    wall_sites = np.where(ok & (h < hmax) & (pt_orb >= 0))[0]
    ih_all = np.minimum((h / lib.dh).astype(int), lib.nh - 1)
    S._shadow = dict(lib=lib, kw=kw, xw=xw, h=h, ih=ih_all, pt_orb=pt_orb, sites=wall_sites, cache={})

    def boxes_for(th):
        """alle Schattenboxen für den Sweep-Winkel th: (u0, u1, v0, v1, site)"""
        key = round(float(th), 12)
        c = S._shadow['cache'].get(key)
        if c is not None:
            return c
        thd = math.degrees(th); ct, st_ = math.cos(th), math.sin(th)
        U0 = []; U1 = []; V0 = []; V1 = []; SI = []
        for w in range(4):
            t = wall_tilt(w, thd)
            mirror = t > 45.0
            if mirror:
                t = 90.0 - t
            it = int(round((t - lib.th[0]) / lib.dth))
            if it < 0 or it >= len(lib.th) or abs(t - lib.th[it]) > lib.dth / 2 + 1e-9:
                continue
            ti = math.radians(lib.th[it]); ci, si = math.cos(ti), math.sin(ti)
            sel = wall_sites[kw[wall_sites] == w]
            if len(sel) == 0:
                continue
            for ih in np.unique(ih_all[sel]):
                B = lib.arr.get((it, int(ih)))
                if B is None:
                    continue
                ss = sel[ih_all[sel] == ih]
                # Box-Ecken (u, v) im θ_i-Rahmen -> Wandrahmen (relativ): x = u ci − v si, y = u si + v ci; Spiegelung x ↦ −x
                cu = np.stack([B[:, 0], B[:, 1], B[:, 1], B[:, 0]], 1); cv = np.stack([B[:, 2], B[:, 2], B[:, 3], B[:, 3]], 1)
                rx = cu * ci - cv * si; ry = cu * si + cv * ci
                if mirror:
                    rx = -rx
                # für jede Site: Wandrahmen absolut (xw_s + rx, ry) -> global -> Sweep-Rahmen
                XW = xw[ss][:, None, None] + rx[None, :, :]; YW = np.broadcast_to(ry[None, :, :], XW.shape)
                gx, gy = from_wall(w, XW, YW, L)
                gu = ct * gx + st_ * gy; gv = -st_ * gx + ct * gy
                su = np.sort(gu, axis=2); sv = np.sort(gv, axis=2)
                u0 = su[:, :, 1]; u1 = su[:, :, 2]; v0 = sv[:, :, 1]; v1 = sv[:, :, 2]
                good = (u0 < u1) & (v0 < v1)
                U0.append(u0[good]); U1.append(u1[good]); V0.append(v0[good]); V1.append(v1[good])
                SI.append(np.broadcast_to(ss[:, None], u0.shape)[good])
        if U0:
            res = (np.concatenate(U0), np.concatenate(U1), np.concatenate(V0), np.concatenate(V1), np.concatenate(SI))
        else:
            res = (np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0, np.int64))
        if len(S._shadow['cache']) > 64:
            S._shadow['cache'].clear()
        S._shadow['cache'][key] = res
        return res

    S._shadow['boxes_for'] = boxes_for
    base_boxes = S.fs.boxes

    def boxes(th, b, weights):
        u0, u1, v0, v1, w = base_boxes(th, b, weights)
        su0, su1, sv0, sv1, si = boxes_for(th)
        if len(si) == 0:
            return u0, u1, v0, v1, w
        ws = np.array([weights.get(int(pt_orb[s]), 0.0) for s in si], float)
        m = ws != 0
        return (np.concatenate([u0, su0[m]]), np.concatenate([u1, su1[m]]), np.concatenate([v0, sv0[m]]),
                np.concatenate([v1, sv1[m]]), np.concatenate([w, ws[m]]))

    S.fs.boxes = boxes
    base_rs = S.row_sparse

    def row_sparse(p, b):
        nz, v = base_rs(p, b)
        cx, cy, th = p
        su0, su1, sv0, sv1, si = boxes_for(th)
        if len(si) == 0:
            return nz, v
        ct, st_ = math.cos(th), math.sin(th)
        u = ct * cx + st_ * cy; vv = -st_ * cx + ct * cy
        hit = (su0 <= u) & (u <= su1) & (sv0 <= vv) & (vv <= sv1)
        if not hit.any():
            return nz, v
        hs = np.unique(si[hit])                    # eine Site zählt höchstens einmal
        orbs = pt_orb[hs]
        d = dict(zip(nz.tolist(), v.tolist()))
        for o in orbs.tolist():
            d[o] = d.get(o, 0) + 1
        k = np.array(sorted(d), dtype=np.int64)
        return k, np.array([float(d[i]) for i in k])

    S.row_sparse = row_sparse
    return S
