"""Gibt es Punkte im Schatten zweier disjunkter Quadrate?  Zufallssuche (F/schranke, 03.10.2026).  NUMERISCH.
Paare: p nahe einer Wand/Ecke, p' disjunkt, nahe bei p (Kontakt oder kleiner Abstand).  Gitter 0,01 um beide.
usage: .venv_ana/bin/python tools/shadow/double_shadow.py [--n 300] [--seed 1]"""
import math, sys, argparse
import numpy as np
sys.path.insert(0, 'tools/shadow')
import shadow_area as sa
from shadow_area import sq, shadow_mask, L


def overlap(P, Q):
    for poly in (P, Q):
        for i in range(4):
            a, b = poly[i], poly[(i + 1) % 4]
            n = np.array([b[1] - a[1], -(b[0] - a[0])])
            pa = P @ n; qa = Q @ n
            if pa.max() <= qa.min() + 1e-12 or qa.max() <= pa.min() + 1e-12:
                return False
    return True


def inK(P):
    return P.min() >= -1e-12 and P.max() <= L + 1e-12


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--n', type=int, default=300); ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    found = 0; tried = 0
    while tried < a.n:
        th = rng.uniform(0, math.pi / 2); hw = (math.cos(th) + math.sin(th)) / 2
        cx = rng.uniform(hw, 2.5); cy = hw + rng.choice([0.0, rng.uniform(0, 0.4)])
        P = sq(cx, cy, th)
        th2 = rng.uniform(0, math.pi / 2); hw2 = (math.cos(th2) + math.sin(th2)) / 2
        # p' nahe p: Mittelpunktabstand 0,9..1,6, Höhe nahe der Wand
        ang = rng.uniform(0, 2 * math.pi); d = rng.uniform(0.85, 1.6)
        cx2, cy2 = cx + d * math.cos(ang), max(hw2, cy + d * math.sin(ang))
        if rng.random() < 0.5:
            cy2 = hw2 + rng.uniform(0, 0.3)
        Q = sq(cx2, cy2, th2)
        if not inK(P) or not inK(Q) or overlap(P, Q):
            continue
        tried += 1
        lo = np.minimum(P.min(0), Q.min(0)) - 0.2; hi = np.maximum(P.max(0), Q.max(0)) + 0.2
        lo = np.maximum(lo, 0.003); hi = np.minimum(hi, L - 0.003)
        xs = np.arange(lo[0], hi[0], 0.012); ys = np.arange(lo[1], min(hi[1], 1.3), 0.012)
        G = np.array([(x, y) for x in xs for y in ys])
        s1 = shadow_mask(P, G, 72)
        if not s1.any():
            continue
        s2 = shadow_mask(Q, G[s1], 72)
        if s2.any():
            found += 1
            pts = G[s1][s2]
            print('DOPPELT: p=(%.3f,%.3f,%.1f°) q=(%.3f,%.3f,%.1f°) %d Punkte, z. B. %s' % (cx, cy, math.degrees(th), cx2, cy2, math.degrees(th2), len(pts), np.round(pts[:3], 3).tolist()), flush=True)
    print('Paare %d, mit Doppelschatten %d' % (tried, found))


if __name__ == '__main__':
    main()
