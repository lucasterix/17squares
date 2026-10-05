"""Schattenboxen aus der Wandtabelle (F/schranke, 03.10.2026).  NUMERISCH (Zertifikat je Box: wall_boxes_cert.py).

Für jede Tabellenkippung θ_i (Block [θ_i − dth/2, θ_i + dth/2]) und jede Höhenklasse [h_lo, h_hi) der Sites: Boxen von
Mittelpunkten im gedrehten Rahmen von θ_i, relativ zur Site (Site bei x = 0, untere Wand y = 0):
u = x cos θ_i + y sin θ_i, v = −x sin θ_i + y cos θ_i für den Mittelpunkt (x, y) = (−ξ, h_θ + g).
Inhalt: alle Mittelpunkte, für die jede Site der Höhenklasse laut Tabelle im Strahl-Schatten liegt (vorsichtige
Tabellenwerte: y* als Nachbarmaximum, y_unten als Nachbarminimum).  Rasterung im (u, v)-Gitter (Schritt res), dann gierige
Überdeckung durch maximale Rechtecke; Rechtecke unter min_area werden verworfen.
Ausgabe: pickle {(i_theta, i_h): [(u0, u1, v0, v1), ...]}, dazu Metadaten.
usage: source env.sh; python3 tools/shadow/wall_boxes.py --table T.npz --out B.pkl [--dh 0.01] [--res 0.01] [--min_area 4e-4]
"""
import os, sys, math, time, pickle, argparse
import numpy as np


def greedy(G):
    G = G.copy(); out = []
    while True:
        idx = np.argwhere(G)
        if len(idx) == 0:
            break
        # größtes Rechteck ab der ersten Zelle (Zeile für Zeile erweitern), dann die beste von wenigen Startzellen
        best = None
        for (i, j) in idx[:: max(1, len(idx) // 40)][:40]:
            j1 = j
            while j1 + 1 < G.shape[1] and G[i, j1 + 1]:
                j1 += 1
            j0 = j
            while j0 - 1 >= 0 and G[i, j0 - 1]:
                j0 -= 1
            i1 = i
            while i1 + 1 < G.shape[0] and G[i1 + 1, j0:j1 + 1].all():
                i1 += 1
            i0 = i
            while i0 - 1 >= 0 and G[i0 - 1, j0:j1 + 1].all():
                i0 -= 1
            ar = (i1 - i0 + 1) * (j1 - j0 + 1)
            if best is None or ar > best[0]:
                best = (ar, i0, i1, j0, j1)
        ar, i0, i1, j0, j1 = best
        out.append((i0, i1, j0, j1))
        G[i0:i1 + 1, j0:j1 + 1] = False
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--table', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--dh', type=float, default=0.01); ap.add_argument('--hmax', type=float, default=1.0)
    ap.add_argument('--res', type=float, default=0.01); ap.add_argument('--min_area', type=float, default=4e-4)
    ap.add_argument('--max_boxes', type=int, default=40)
    ap.add_argument('--edge', default='', help='Randtabelle g -> 1 (wall_table.py --gaps 0.9999) als oberer Nachbar der letzten Zeile')
    a = ap.parse_args()
    z = np.load(a.table)
    n = int(z['done']) if 'done' in z else len(z['thetas'])
    th = np.asarray(z['thetas'])[:n]; gaps = np.asarray(z['gaps']); xs = np.asarray(z['xs'])
    ys = np.asarray(z['ystar'])[:n].astype(float); yl = np.asarray(z['ylow'])[:n].astype(float)
    ys = np.where(np.isnan(ys), np.inf, ys); yl = np.where(np.isnan(yl), -np.inf, yl)
    ng = len(gaps)
    if a.edge:
        ze = np.load(a.edge)
        assert np.allclose(ze['thetas'][:n], th) and np.allclose(ze['xs'], xs)
        ye = np.asarray(ze['ystar'])[:n].astype(float); le = np.asarray(ze['ylow'])[:n].astype(float)
        ys = np.concatenate([ys, np.where(np.isnan(ye), np.inf, ye)], axis=1)
        yl = np.concatenate([yl, np.where(np.isnan(le), -np.inf, le)], axis=1)
    # vorsichtig: Nachbarn in g und ξ
    m = ys.copy(); m[:, 1:] = np.maximum(m[:, 1:], ys[:, :-1]); m[:, :-1] = np.maximum(m[:, :-1], ys[:, 1:])
    ys2 = m.copy(); ys2[:, :, 1:] = np.maximum(ys2[:, :, 1:], m[:, :, :-1]); ys2[:, :, :-1] = np.maximum(ys2[:, :, :-1], m[:, :, 1:])
    l = yl.copy(); l[:, 1:] = np.minimum(l[:, 1:], yl[:, :-1]); l[:, :-1] = np.minimum(l[:, :-1], yl[:, 1:])
    yl2 = l.copy(); yl2[:, :, 1:] = np.minimum(yl2[:, :, 1:], l[:, :, :-1]); yl2[:, :, :-1] = np.minimum(yl2[:, :, :-1], l[:, :, 1:])
    if len(th) > 1:
        t3 = ys2.copy(); t3[1:] = np.maximum(t3[1:], ys2[:-1]); t3[:-1] = np.maximum(t3[:-1], ys2[1:]); ys2 = t3
        t4 = yl2.copy(); t4[1:] = np.minimum(t4[1:], yl2[:-1]); t4[:-1] = np.minimum(t4[:-1], yl2[1:]); yl2 = t4
    # Ränder vorsichtig: ohne Randtabelle hat die letzte Spaltzeile (g -> 1) keinen oberen Nachbarn -> keine Boxen; mit
    # Randtabelle ist deren Zeile der obere Nachbar und wird danach entfernt.  Äußere ξ-Spalten: keine Boxen.
    if a.edge:
        ys2 = ys2[:, :ng]; yl2 = yl2[:, :ng]
    else:
        ys2[:, -1, :] = np.inf
    ys2[:, :, 0] = np.inf; ys2[:, :, -1] = np.inf
    hbins = np.arange(0.0, a.hmax, a.dh)
    lib = {}; t0 = time.time(); nb = 0; area_tab = 0.0; area_box = 0.0
    dg = gaps[1] - gaps[0]; dx = xs[1] - xs[0]
    for it, thd in enumerate(th):
        tr = math.radians(thd); c, s = math.cos(tr), math.sin(tr)
        hw = (c + s) / 2
        # (u, v)-Gitter, das alle Mittelpunkte (x, y) = (−ξ, hw + g) mit |ξ| <= 0,72, g in [0, 1) überdeckt
        X = np.array([-0.75, 0.75, -0.75, 0.75]); Y = np.array([hw, hw, hw + 1, hw + 1])
        U = X * c + Y * s; V = -X * s + Y * c
        us = np.arange(U.min() - a.res, U.max() + a.res, a.res); vs = np.arange(V.min() - a.res, V.max() + a.res, a.res)
        UU, VV = np.meshgrid(us, vs, indexing='ij')
        XX = UU * c - VV * s; YY = UU * s + VV * c          # zurück nach (x, y) des Mittelpunkts
        xi = -XX; g = YY - hw
        gi = np.floor(g / dg).astype(int); xj = np.round((xi - xs[0]) / dx).astype(int)
        valid = (gi >= 0) & (gi < len(gaps)) & (xj >= 0) & (xj < len(xs))
        gi_c = np.clip(gi, 0, len(gaps) - 1); xj_c = np.clip(xj, 0, len(xs) - 1)
        YS = np.where(valid, ys2[it, gi_c, xj_c], np.inf); YL = np.where(valid, yl2[it, gi_c, xj_c], -np.inf)
        for ih, h0 in enumerate(hbins):
            h1 = h0 + a.dh
            G = (YS <= h0) & (h1 < YL - 1e-9)
            if not G.any():
                continue
            boxes = []
            for (i0, i1, j0, j1) in greedy(G):
                ar = (i1 - i0 + 1) * (j1 - j0 + 1) * a.res * a.res
                if ar < a.min_area:
                    continue
                boxes.append((us[i0] - a.res / 2, us[i1] + a.res / 2, vs[j0] - a.res / 2, vs[j1] + a.res / 2, ar))
            boxes.sort(key=lambda b: -b[4]); boxes = boxes[:a.max_boxes]
            area_tab += G.sum() * a.res * a.res; area_box += sum(b[4] for b in boxes)
            lib[(it, ih)] = [b[:4] for b in boxes]; nb += len(boxes)
        print('θ %.1f°: %d Klassen, bisher %d Boxen, Abdeckung %.3f (%.0f s)' % (thd, len(hbins), nb, area_box / max(area_tab, 1e-12), time.time() - t0), flush=True)
    pickle.dump(dict(lib=lib, thetas=th, dth=float(th[1] - th[0]) if len(th) > 1 else 0.5, hbins=hbins, dh=a.dh, res=a.res,
                     table=os.path.basename(a.table)), open(a.out, 'wb'))
    print('fertig: %d Boxen, Abdeckung %.3f' % (nb, area_box / max(area_tab, 1e-12)))


if __name__ == '__main__':
    main()


def greedy_fast(G):
    """schnelle Überdeckung: Läufe je Zeile, gleiche Läufe in Folgezeilen zu Rechtecken zusammengefasst (nicht flächen-
    maximal, aber disjunkt und vollständig); Rückgabe wie greedy: (i0, i1, j0, j1)"""
    G = np.asarray(G, bool)
    out = []
    open_runs = {}                      # (j0, j1) -> i0
    for i in range(G.shape[0] + 1):
        runs = set()
        if i < G.shape[0]:
            row = G[i]
            if row.any():
                d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
                st = np.where(d == 1)[0]; en = np.where(d == -1)[0] - 1
                runs = set(zip(st.tolist(), en.tolist()))
        for r in list(open_runs):
            if r not in runs:
                out.append((open_runs.pop(r), i - 1, r[0], r[1]))
        for r in runs:
            if r not in open_runs:
                open_runs[r] = i
    return out
