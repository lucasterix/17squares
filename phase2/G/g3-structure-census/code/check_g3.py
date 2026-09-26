"""Independent re-check of G3 violation-class witnesses (FLOAT, 50 digits; different code path from core_g3):
vertices from (x,y,t) with mpmath; pair overlap = area of the convex polygon intersection (Sutherland-Hodgman
clipping, copied from check_s6.py); containment = all vertices in [0,L] for the CONTAINER side L recorded;
class membership recomputed from vertex coordinates (wall gaps = min/max vertex coordinate, tilt = fold of t).
Usage: check_g3.py FILE.jsonl [maxrecords] -> exit 0 iff every record with L != None passes.
"""
import sys, json
import mpmath as mp
from check_s6 import verts, clip, area

mp.mp.dps = 50
N = 17


def tilt_deg(t):
    d = mp.degrees(t) % 90
    if d > 45:
        d = d - 90
    return abs(d)


def check_rec(r, tolov=mp.mpf('1e-12'), tolc=mp.mpf('1e-12'), tolcls=mp.mpf('1e-7')):
    X = [mp.mpf(v) for v in r['X']]
    L = mp.mpf(r['L'])
    V = [verts(X[i], X[N + i], X[2 * N + i]) for i in range(N)]
    worst = mp.mpf(0)
    for i in range(N):
        for j in range(i + 1, N):
            if (X[i] - X[j]) ** 2 + (X[N + i] - X[N + j]) ** 2 >= 2.0 + 1e-9:
                continue
            a = area(clip(V[i], V[j]))
            worst = max(worst, a)
    cont = mp.mpf(0)
    gW, gE, gS, gN = [], [], [], []
    for v in V:
        xs = [p[0] for p in v]; ys = [p[1] for p in v]
        cont = max(cont, -min(xs), -min(ys), max(xs) - L, max(ys) - L)
        gW.append(min(xs)); gE.append(L - max(xs)); gS.append(min(ys)); gN.append(L - max(ys))
    tau = [tilt_deg(X[2 * N + i]) for i in range(N)]
    cls, P = r['cls'], r['P']
    if cls == 'band':
        ok = sum(1 for t in tau if P[0] - tolcls <= t <= P[1] + tolcls) >= int(P[2])
    elif cls == 'tge':
        ok = sum(1 for t in tau if t >= P[1] - tolcls) >= int(P[0])
    elif cls == 'corner':
        ok = not any(tau[i] < P[0] - tolcls and gW[i] < P[1] - tolcls and gS[i] < P[1] - tolcls for i in range(N))
    elif cls == 'wall':
        ok = sum(1 for i in range(N) if tau[i] < P[1] - tolcls and gW[i] < P[2] - tolcls) <= int(P[0]) - 1
    elif cls == 'frame':
        ok = sum(1 for i in range(N) if tau[i] < P[1] - tolcls and min(gW[i], gE[i], gS[i], gN[i]) < P[2] - tolcls) <= int(P[0]) - 1
    elif cls == 'cpoint':
        def sdist(i):
            x, y, t = X[i], X[N + i], X[2 * N + i]
            c, s_ = mp.cos(t), mp.sin(t)
            dx, dy = L / 2 - x, L / 2 - y
            u, w = abs(c * dx + s_ * dy), abs(-s_ * dx + c * dy)
            if u <= 0.5 and w <= 0.5:
                return max(u, w) - 0.5
            return mp.sqrt(max(u - 0.5, 0) ** 2 + max(w - 0.5, 0) ** 2)
        ok = all(tau[i] <= P[0] + tolcls or sdist(i) >= P[1] - tolcls for i in range(N))
    elif cls == 'afar':
        ok = any(tau[i] <= P[0] + tolcls and min(gW[i], gE[i], gS[i], gN[i]) >= P[1] - tolcls for i in range(N))
    elif cls == 'csteep':
        ok = any(tau[i] >= P[0] - tolcls and gW[i] <= P[1] + tolcls and gS[i] <= P[1] + tolcls for i in range(N))
    elif cls == 'central':
        ok = any(tau[i] <= P[0] + tolcls and mp.sqrt((X[i] - L / 2) ** 2 + (X[N + i] - L / 2) ** 2) <= P[1] + tolcls
                 for i in range(N))
    else:
        raise ValueError(cls)
    return worst, cont, ok


def main():
    fn = sys.argv[1]
    maxr = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 9
    bad = cnt = 0
    for l in open(fn):
        r = json.loads(l)
        if r.get('L') is None or 'X' not in r or 'cls' not in r:
            continue
        cnt += 1
        if cnt > maxr:
            break
        ov, co, ok = check_rec(r)
        good = ov < 1e-12 and co < 1e-12 and ok
        if not good:
            bad += 1
            print('FAIL', r['cls'], r['P'], r['L'], 'overlap %.3e' % float(ov), 'contain %.3e' % float(co), 'class', ok)
    print(dict(file=fn, checked=min(cnt, maxr), failures=bad))
    sys.exit(1 if bad or cnt == 0 else 0)


if __name__ == '__main__':
    main()
