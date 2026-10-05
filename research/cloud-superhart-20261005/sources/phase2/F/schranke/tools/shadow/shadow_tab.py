"""Strahl-Schatten aus der Wandtabelle (F/schranke, 03.10.2026).  NUMERISCH, schnell.

Tabelle (tools/shadow/wall_table.py): untere Wand, Strahl nach oben, Behälter = Halbebene y >= 0 (vorsichtig nahe Ecken).
Für eine Lage p = (cx, cy, θ) und Sites s, deren nächste Wand W ist (Feld A), wird die Konfiguration so abgebildet, dass W
unten liegt: unten (x, y); oben (x, L − y), Kippung −θ; links (y, x), Kippung 90° − θ; rechts (y, L − x), Kippung θ.
Kippung mod 90°; über 45° gespiegelt (θ' = 90° − θ, ξ' = −ξ).  Beansprucht, wenn y*(θ, g, ξ) <= s_y < y_unten(θ, g, ξ)
(nächster Tabellenpunkt in θ und g, lineare Interpolation in ξ; vorsichtig: y* aus dem Maximum der Nachbarn).
"""
import math
import numpy as np


class WallTable:
    def __init__(self, path, L):
        z = np.load(path)
        n = int(z['done']) if 'done' in z else len(z['thetas'])
        self.th = np.asarray(z['thetas'])[:n]; self.g = np.asarray(z['gaps']); self.xs = np.asarray(z['xs'])
        ys = np.asarray(z['ystar'])[:n].astype(float); yl = np.asarray(z['ylow'])[:n].astype(float)
        # vorsichtig: y* = Maximum über die Nachbarn in g und ξ (NaN = keine Spalte -> +inf)
        ys = np.where(np.isnan(ys), np.inf, ys)
        m = ys.copy()
        m[:, 1:, :] = np.maximum(m[:, 1:, :], ys[:, :-1, :]); m[:, :-1, :] = np.maximum(m[:, :-1, :], ys[:, 1:, :])
        m2 = m.copy()
        m2[:, :, 1:] = np.maximum(m2[:, :, 1:], m[:, :, :-1]); m2[:, :, :-1] = np.maximum(m2[:, :, :-1], m[:, :, 1:])
        if len(self.th) > 1:
            m3 = m2.copy()
            m3[1:] = np.maximum(m3[1:], m2[:-1]); m3[:-1] = np.maximum(m3[:-1], m2[1:])
            m2 = m3
        m2[:, -1, :] = np.inf; m2[:, :, 0] = np.inf; m2[:, :, -1] = np.inf     # Ränder ohne Nachbarn: kein Schatten
        self.ys = m2; self.yl = np.where(np.isnan(yl), -np.inf, yl)
        self.L = L
        self.dth = self.th[1] - self.th[0] if len(self.th) > 1 else 1.0
        self.dg = self.g[1] - self.g[0]; self.dx = self.xs[1] - self.xs[0]
        self.thmax = self.th[-1]

    def claim(self, p, S):
        """bool je Site (S: (n,2)), Feld A (nächste Wand)"""
        L = self.L
        cx, cy, th = p
        X = S[:, 0]; Y = S[:, 1]
        d = np.stack([Y, L - Y, X, L - X], axis=1)
        k = np.argmin(d, axis=1)
        ds = np.sort(d, axis=1)
        ok = (ds[:, 1] - ds[:, 0]) > 1e-9
        res = np.zeros(len(S), bool)
        thd = math.degrees(th)
        for w in range(4):
            idx = np.where(ok & (k == w))[0]
            if len(idx) == 0:
                continue
            if w == 0:
                sx, sy = X[idx], Y[idx]; px, py = cx, cy; t = thd
            elif w == 1:
                sx, sy = X[idx], L - Y[idx]; px, py = cx, L - cy; t = -thd
            elif w == 2:
                sx, sy = Y[idx], X[idx]; px, py = cy, cx; t = 90.0 - thd
            else:
                sx, sy = Y[idx], L - X[idx]; px, py = cy, L - cx; t = thd
            t = t % 90.0
            sgn = 1.0
            if t > 45.0:
                t = 90.0 - t; sgn = -1.0
            hw = (math.cos(math.radians(t)) + math.sin(math.radians(t))) / 2
            g = py - hw
            if g < 0 or g >= 1.0 or t > self.thmax + 1e-9:
                continue
            it = int(round((t - self.th[0]) / self.dth)); it = min(max(it, 0), len(self.th) - 1)
            ig = int(math.floor(g / self.dg)); ig = min(max(ig, 0), len(self.g) - 1)
            xi = sgn * (sx - px)
            j = np.floor((xi - self.xs[0]) / self.dx).astype(int)
            inr = (j >= 0) & (j < len(self.xs) - 1)
            if not inr.any():
                continue
            jj = np.clip(j, 0, len(self.xs) - 2)
            ystar = np.maximum(self.ys[it, ig, jj], self.ys[it, ig, jj + 1])
            ylow = np.minimum(self.yl[it, ig, jj], self.yl[it, ig, jj + 1])
            res[idx] = inr & (ystar <= sy) & (sy < ylow - 1e-9)
        return res
