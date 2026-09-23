"""DISCOVERY ONLY (floats): thresholds of the R3 method (structure lemma + tilted bounding boxes).

For width bound w (tilt bound t0 with cos t0 + sin t0 = w), container side L = V:
  A = w - (w^2-1)/2, l = 1 + w - w^2
  T_k  = (L-A-(4-k)l, A+(k-1)l)   tight sets,   A0_k = (L-5+k, k)   loose sets
Structure lemma: square Q_kj contains the octagon O_kj = hull(T_k x A0_j u A0_k x T_j).
If Q_kj has tilt th, it contains R_kj(th) = bounding box of O_kj in the frame (u, u'), u = (cos th, sin th).
Disk centre p lies in a junction G_i x G_j (gaps of A0), and must have dist(p, R_kj(th_kj)) >= 1/2 for all kj.
p is excluded iff for some kj: max_th dist(p, R_kj(th)) < 1/2.
"""
import math
import sys

V = 11689 / 2500


def setup(w, L=V):
    A = w - (w * w - 1) / 2
    l = 1 + w - w * w
    T = [(L - A - (4 - k) * l, A + (k - 1) * l) for k in range(1, 5)]
    A0 = [(L - 5 + k, float(k)) for k in range(1, 5)]
    return A, l, T, A0


def octagon(T, A0, k, j):
    a, b = T[k]
    al, be = A0[k]
    c, d = T[j]
    ga, de = A0[j]
    return [(b, de), (be, d), (a, de), (al, d), (al, c), (a, ga), (b, ga), (be, c)]


def dist_box(p, verts, th):
    c, s = math.cos(th), math.sin(th)
    us = [x * c + y * s for x, y in verts]
    vs = [-x * s + y * c for x, y in verts]
    pu = p[0] * c + p[1] * s
    pv = -p[0] * s + p[1] * c
    dx = max(min(us) - pu, 0.0, pu - max(us))
    dy = max(min(vs) - pv, 0.0, pv - max(vs))
    return math.hypot(dx, dy)


def junction_worst(w, L=V, n=41, nth=41):
    A, l, T, A0 = setup(w, L)
    if any(a >= b for a, b in T):
        return None
    t0 = math.asin(w / math.sqrt(2)) - math.pi / 4
    Tg = [(0.0, T[0][0])] + [(T[i][1], T[i + 1][0]) for i in range(3)] + [(T[3][1], L)]
    if max(b - a for a, b in Tg) >= 1:
        return 'T-gap >= 1'
    G = [(0.0, A0[0][0])] + [(A0[i][1], A0[i + 1][0]) for i in range(3)] + [(A0[3][1], L)]
    octs = {(k, j): octagon(T, A0, k, j) for k in range(4) for j in range(4)}
    ths = [-t0 + 2 * t0 * i / (nth - 1) for i in range(nth)]
    res = {}
    for i in range(5):
        for j in range(i, 5):
            x0, x1 = max(G[i][0], 0.5), min(G[i][1], L - 0.5)
            y0, y1 = max(G[j][0], 0.5), min(G[j][1], L - 0.5)
            if x0 > x1 or y0 > y1:
                continue
            # neighbouring squares: k in {i-1, i}, j' in {j-1, j} (0-based indices 0..3)
            nb = [(k, m) for k in (i - 1, i) for m in (j - 1, j) if 0 <= k < 4 and 0 <= m < 4]
            worst = 0.0
            wp = None
            for a in range(n):
                for b in range(n):
                    p = (x0 + (x1 - x0) * a / (n - 1), y0 + (y1 - y0) * b / (n - 1))
                    best = min(max(dist_box(p, octs[kj], th) for th in ths) for kj in nb)
                    if best > worst:
                        worst, wp = best, p
            res[(i, j)] = (worst, wp)
    return res


if __name__ == '__main__':
    ws = [float(a) for a in sys.argv[1:]] or [1.0, 1.03, 1.05, 1.06, 1.07, 1.08, 1.085, 1.09, 1.095]
    for w in ws:
        r = junction_worst(w)
        t = math.degrees(math.asin(w / math.sqrt(2)) - math.pi / 4)
        if not isinstance(r, dict):
            print('w=%.4f tilt=%.2f %s' % (w, t, r))
            continue
        m = max(v[0] for v in r.values())
        s = ' '.join('%d%d:%.4f' % (k[0], k[1], v[0]) for k, v in sorted(r.items()))
        print('w=%.4f tilt=%.2f max=%.4f %s' % (w, t, m, s))
