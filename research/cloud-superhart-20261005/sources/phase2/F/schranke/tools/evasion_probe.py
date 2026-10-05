"""Ausweichgeometrie einer Runde (F/schranke, 03.10.2026).  NUMERISCH, nur lesend.

Vergleicht die Dualpackung vor (STATE_A) und nach einer Runde (STATE_B) an den in der Runde neu gesetzten Punkt-Sites:
Tiefe am Site vorher/nachher und größte Tiefe nachher in Kreisen vom Radius r um den Site (Gitter).  Liegt die Tiefe
nachher dicht neben dem Site wieder über 1, weicht das LP nur lokal aus; dann wären Punktbündel robuster als
Einzelpunkte.  usage: python3 tools/evasion_probe.py STATE_A STATE_B [--n 60]
"""
import os, sys, math, pickle, argparse
import numpy as np
from scipy.spatial import cKDTree
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'tools'))
import geomlib as gl
import rule_orbits as ro


def depth(Q, tree, pts):
    out = np.zeros(len(pts))
    for k in range(0, len(pts), 2000):
        P = pts[k:k + 2000]
        c = P.mean(0); r = 0.5 * math.sqrt(2) + float(np.max(np.hypot(*(P - c).T))) + 1e-9
        J = np.array(tree.query_ball_point(c, r))
        if len(J):
            out[k:k + 2000] = (Q[J, 4][:, None] * gl.contains(Q[J], P)).sum(0)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('a'); ap.add_argument('b'); ap.add_argument('--n', type=int, default=60)
    a = ap.parse_args()
    A = pickle.load(open(a.a, 'rb')); B = pickle.load(open(a.b, 'rb'))
    QA = gl.symmetrize(A['placements'], np.asarray(A['vertex']['mu'])); QB = gl.symmetrize(B['placements'], np.asarray(B['vertex']['mu']))
    tA = cKDTree(QA[:, :2]); tB = cKDTree(QB[:, :2])
    nA = len(A.get('new_points', [])); newp = B.get('new_points', [])[nA:]
    wB = np.asarray(B['vertex']['w']); nb = B['nbase']; npts_tot = len(B['cg_orbits']) + len(B.get('new_points', []))
    print('neue Punkt-Bahnen in B: %d; M A %.5f, M B %.5f' % (len(newp), A['vertex']['M'], B['vertex']['M']))
    rows = []
    for j, orb in enumerate(newp[:a.n]):
        X, Y = orb[0]
        x, y = ro.t_units(X, Y)
        p = np.array([[x, y]])
        dA = depth(QA, tA, p)[0]; dB = depth(QB, tB, p)[0]
        idx = len(B['cg_orbits']) + nA + j
        wj = wB[nb + idx] if nb + idx < len(wB) else float('nan')
        rec = [dA, dB, wj]
        for r in (0.002, 0.005, 0.01, 0.02, 0.04):
            g = np.arange(-r, r + 1e-12, r / 6)
            G = np.stack(np.meshgrid(g, g, indexing='ij'), -1).reshape(-1, 2)
            G = G[np.hypot(G[:, 0], G[:, 1]) <= r + 1e-12] + p
            rec.append(float(depth(QB, tB, G).max()))
        rows.append(rec)
    R = np.array(rows)
    print('je neuem Site: Tiefe vorher, nachher, Gewicht nachher, max. Tiefe nachher im Radius 0,002/0,005/0,01/0,02/0,04')
    for r in rows[:20]:
        print('  ' + '  '.join('%.4f' % v for v in r))
    print('Mediane: vorher %.4f, nachher %.4f, w>0 Anteil %.2f | Radius: ' % (np.median(R[:, 0]), np.median(R[:, 1]), float((R[:, 2] > 0).mean()))
          + ', '.join('%.3f: %.4f (Anteil >1: %.2f)' % (r, np.median(R[:, 3 + k]), float((R[:, 3 + k] > 1 + 1e-6).mean()))
                      for k, r in enumerate((0.002, 0.005, 0.01, 0.02, 0.04))))


if __name__ == '__main__':
    main()
