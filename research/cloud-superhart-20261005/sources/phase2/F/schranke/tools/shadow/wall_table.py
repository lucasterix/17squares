"""Tabelle der Strahl-Schatten an EINER Wand (F/schranke, 03.10.2026).  NUMERISCH (Grundlage der Schattenbox-Bibliothek).

Behälter für die Tabelle: Halbebene y >= 0 (alle übrigen Wände weit weg: Konfiguration in der Mitte eines Quadrats der
Seite 100).  Für die Halbebene ist der Schatten verschiebungsinvariant in x, und Sch_{y>=0}(p) ⊆ Sch_K(p) für jeden
Behälter K ⊂ {y >= 0} (weniger Platz für Ausweichquadrate) — die Tabelle ist also überall gültig (vorsichtig nahe Ecken).
Strahl: senkrecht nach oben (Sites, deren nächste Wand diese Wand ist).
Für jede Kippung θ (Raster dth über [0°, 45°]) und jede Mittelpunkthöhe η = h_θ + g (Spalt g im Raster dg über [0, 1)):
y*(ξ) je Spalte ξ (Abstand der Site vom Mittelpunkt in x, Raster dx): die tiefste Höhe, ab der die ganze senkrechte
Strecke bis zum unteren Rand von p im Schatten liegt (CSh-Spalte [y*, y_p)); NaN, wenn die Spalte leer ist.
Ausgabe: npz mit thetas, gaps, xs, ystar[θ, g, ξ], ylow[θ, g, ξ].
usage: source env.sh; python3 tools/shadow/wall_table.py --out tmp/shadow/wall_table.npz [--dth 0.5] [--dg 0.01] [--dx 0.01] [--dy 0.005]
"""
import os, sys, math, time, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shadow_nb

BIG = 100.0
X0 = 50.0


def lower_boundary(P, xs):
    lo = np.full(len(xs), np.nan)
    for k in range(4):
        a, b = P[k], P[(k + 1) % 4]
        if abs(b[0] - a[0]) < 1e-14:
            continue
        t = (xs - a[0]) / (b[0] - a[0])
        yy = a[1] + t * (b[1] - a[1])
        m = (t >= -1e-12) & (t <= 1 + 1e-12)
        lo = np.where(m, np.where(np.isnan(lo), yy, np.minimum(lo, yy)), lo)
    return lo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--dth', type=float, default=0.5); ap.add_argument('--dg', type=float, default=0.01)
    ap.add_argument('--dx', type=float, default=0.01); ap.add_argument('--dy', type=float, default=0.005); ap.add_argument('--nphi', type=int, default=72)
    ap.add_argument('--th_lo', type=float, default=0.0); ap.add_argument('--th_hi', type=float, default=45.0)
    ap.add_argument('--gaps', default='', help='eigene Spaltliste (Komma), z. B. 0.9999 für die Randzeile g -> 1')
    a = ap.parse_args()
    thetas = np.arange(a.th_lo, a.th_hi + 1e-9, a.dth)
    gaps = np.array([float(x) for x in a.gaps.split(',')]) if a.gaps else np.arange(0.0, 1.0, a.dg)
    xs = np.arange(-0.72, 0.72 + 1e-9, a.dx)            # ξ = x_site − x_center (|ξ| < halbe Breite <= 0,7072)
    ystar = np.full((len(thetas), len(gaps), len(xs)), np.nan, np.float32)
    ylow = np.full((len(thetas), len(gaps), len(xs)), np.nan, np.float32)
    t0 = time.time()
    for it, thd in enumerate(thetas):
        th = math.radians(thd); c, s = math.cos(th) / 2, math.sin(th) / 2
        hw = abs(c) + abs(s)
        for ig, g in enumerate(gaps):
            cy = hw + g
            P = np.array([(X0 + c - s, cy + s + c), (X0 - c - s, cy - s + c), (X0 - c + s, cy - s - c), (X0 + c + s, cy + s - c)])
            yl = lower_boundary(P, X0 + xs)
            ylow[it, ig] = yl
            # Punkte unter p: je Spalte y in (0, y_low)
            cols = np.where(~np.isnan(yl) & (yl > a.dy))[0]
            if len(cols) == 0:
                continue
            ys_list = []; ci = []
            for k in cols:
                ys = np.arange(a.dy / 2, yl[k] - 1e-9, a.dy)
                ys_list.append(ys); ci.append(np.full(len(ys), k))
            Y = np.concatenate(ys_list); C = np.concatenate(ci)
            Xp = np.stack([X0 + xs[C], Y], axis=1)
            sh = shadow_nb.shadow_flags(P, np.ascontiguousarray(Xp), BIG, a.nphi)
            # je Spalte: tiefster Punkt, ab dem alle Punkte bis oben im Schatten liegen
            pos = 0
            for j, k in enumerate(cols):
                n = len(ys_list[j]); seg = sh[pos:pos + n]; pos += n
                if n == 0 or not seg[-1]:
                    continue
                # von oben nach unten: längstes Schatten-Endstück
                bad = np.where(~seg)[0]
                first = 0 if len(bad) == 0 else bad[-1] + 1
                ystar[it, ig, k] = ys_list[j][first] - a.dy / 2 if first > 0 else 0.0
        print('θ %.1f° fertig (%.0f s)' % (thd, time.time() - t0), flush=True)
        np.savez_compressed(a.out, thetas=thetas, gaps=gaps, xs=xs, ystar=ystar, ylow=ylow, done=it + 1)
    print('fertig', a.out)


if __name__ == '__main__':
    main()
