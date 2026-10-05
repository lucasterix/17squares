"""Schattenbox-Bibliothek, Prototyp (F/schranke, 03.10.2026).

Für eine Site s (Strahlrichtung d(s) fest) und einen Kippblock [thm − dth, thm + dth]: Boxen von Mittelpunkten im gedrehten
Rahmen von thm (u = x cos thm + y sin thm, v = −x sin thm + y cos thm), so dass für jede Lage der Box und jede Kippung des
Blocks s im Strahl-Schatten CSh(p) liegt.  Zertifiziert mit shadow_cert.certify_box (U = Strecke von s bis zum Eintritt in den
Kern der Box).  Ablauf: (1) numerisches Gitter der Mittelpunkte (Schritt res) mit shadow_nb; (2) gierige Rechteck-Überdeckung
der Treffer; (3) jede Box zertifizieren, bei Misserfolg halbieren (bis res).
usage (Test): source env.sh; python3 tools/shadow/shadow_lib.py
"""
import math, time, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shadow_nb
from shadow_cert import certify_box


def frame(thm):
    c, s = math.cos(thm), math.sin(thm)
    eu = np.array([c, s]); ev = np.array([-s, c])
    return eu, ev


def core_entry(sxy, d, c0, thm, du, dv, dth):
    """Eintrittsparameter des Strahls in den Kern der Box (Rechteck im Rahmen thm, Halbseiten h − du/2, h − dv/2)"""
    h = 0.5 / (math.cos(dth) + math.sin(dth))
    hu, hv = h - du / 2, h - dv / 2
    if hu <= 0.02 or hv <= 0.02:
        return None
    eu, ev = frame(thm)
    P = np.array([c0 + hu * eu + hv * ev, c0 - hu * eu + hv * ev, c0 - hu * eu - hv * ev, c0 + hu * eu - hv * ev])
    t = shadow_nb.ray_entry(P, sxy[None, :], d[None, :])[0]
    if not np.isfinite(t) or t <= 1e-12:
        return None
    return float(t)


def numeric_grid(sxy, d, thm, L, res, nphi=72, nseg=6, reach=1.75):
    """bool-Gitter: Mittelpunkt (Gitterpunkt im Rahmen thm) mit s ∈ CSh(p(c, thm))"""
    eu, ev = frame(thm)
    su, sv = float(sxy @ eu), float(sxy @ ev)
    us = np.arange(su - reach, su + reach + 1e-9, res); vs = np.arange(sv - reach, sv + reach + 1e-9, res)
    hw = (abs(math.cos(thm)) + abs(math.sin(thm))) / 2
    G = np.zeros((len(us), len(vs)), bool)
    c, s_ = math.cos(thm) / 2, math.sin(thm) / 2
    Q = np.array([(c - s_, s_ + c), (-c - s_, -s_ + c), (-c + s_, -s_ - c), (c + s_, s_ - c)])
    X = np.ascontiguousarray(sxy[None, :])
    D = d[None, :]
    for i, u in enumerate(us):
        for j, v in enumerate(vs):
            cxy = u * eu + v * ev
            if not (hw <= cxy[0] <= L - hw and hw <= cxy[1] <= L - hw):
                continue
            P = Q + cxy
            t = shadow_nb.ray_entry(P, X, D)[0]
            if not np.isfinite(t) or t <= 1e-12:
                continue
            if not shadow_nb.shadow_flags(P, X, L, nphi)[0]:
                continue
            fr = (np.arange(1, nseg + 1) / (nseg + 1))[:, None]
            Y = sxy[None, :] + fr * t * d[None, :]
            if shadow_nb.shadow_flags(P, np.ascontiguousarray(Y), L, nphi).all():
                G[i, j] = True
    return us, vs, G


def greedy_boxes(G):
    """gierige Überdeckung der True-Zellen durch achsenparallele Rechtecke (Indexbereiche)"""
    G = G.copy(); out = []
    while G.any():
        i, j = np.argwhere(G)[0]
        j1 = j
        while j1 + 1 < G.shape[1] and G[i, j1 + 1]:
            j1 += 1
        i1 = i
        while i1 + 1 < G.shape[0] and G[i1 + 1, j:j1 + 1].all():
            i1 += 1
        out.append((i, i1, j, j1))
        G[i:i1 + 1, j:j1 + 1] = False
    return out


def certify_cells(sxy, d, thm, dth, us, vs, res, L, box):
    """Box (Indexbereich) zertifizieren; bei Misserfolg halbieren.  Rückgabe Liste zertifizierter Boxen (u0,u1,v0,v1)."""
    i0, i1, j0, j1 = box
    u0, u1 = us[i0] - res / 2, us[i1] + res / 2; v0, v1 = vs[j0] - res / 2, vs[j1] + res / 2
    eu, ev = frame(thm)
    c0 = ((u0 + u1) / 2) * eu + ((v0 + v1) / 2) * ev
    du, dv = u1 - u0, v1 - v0
    t = core_entry(sxy, d, c0, thm, du, dv, dth)
    ok = False
    if t is not None:
        U = np.array([sxy, sxy + t * d])
        ok, _ = certify_box(U, c0, thm, du, dv, dth, L)
    if ok:
        return [(u0, u1, v0, v1)]
    if i0 == i1 and j0 == j1:
        return []
    if (i1 - i0) >= (j1 - j0):
        im = (i0 + i1) // 2
        return certify_cells(sxy, d, thm, dth, us, vs, res, L, (i0, im, j0, j1)) + certify_cells(sxy, d, thm, dth, us, vs, res, L, (im + 1, i1, j0, j1))
    jm = (j0 + j1) // 2
    return certify_cells(sxy, d, thm, dth, us, vs, res, L, (i0, i1, j0, jm)) + certify_cells(sxy, d, thm, dth, us, vs, res, L, (i0, i1, jm + 1, j1))


def site_library(sxy, d, thm, dth, L, res=0.02):
    us, vs, G = numeric_grid(sxy, d, thm, L, res)
    boxes = []
    for b in greedy_boxes(G):
        boxes += certify_cells(sxy, d, thm, dth, us, vs, res, L, b)
    area_num = G.sum() * res * res
    area_cert = sum((b[1] - b[0]) * (b[3] - b[2]) for b in boxes)
    return boxes, area_num, area_cert


if __name__ == '__main__':
    L = 4.675530093604551
    for (sx, sy) in ((2.3, 0.3), (2.3, 0.6), (1.2, 0.5), (0.6, 0.4)):
        for thd in (0.0, 20.0, 40.0):
            t0 = time.time()
            sxy = np.array([sx, sy]); d = np.array([0.0, 1.0]) if sy <= min(sx, L - sx) else np.array([1.0, 0.0])
            boxes, an, ac = site_library(sxy, d, math.radians(thd), math.radians(0.25), L)
            print('Site (%.1f,%.1f) Kippung %4.1f°: numerisch %.3f, zertifiziert %.3f (%d Boxen), %.1f s' % (sx, sy, thd, an, ac, len(boxes), time.time() - t0), flush=True)
