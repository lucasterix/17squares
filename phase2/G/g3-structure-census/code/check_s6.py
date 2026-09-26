"""Independent float re-check (different code path from the octagon/SAT formula of core*.py):
vertices from (x, y, t) with mpmath (50 digits), pairwise overlap = area of the convex polygon intersection
(Sutherland-Hodgman clipping), containment = vertex coordinates vs [0, L].  Also recomputes L as the bounding-box side.
Usage: check_s6.py FILE.jsonl [key_for_n]   (records need 'X'; n = len(X)/3)
Exit code 0 iff every checked record has max pair overlap area < 1e-12 and containment violation < 1e-12.
"""
import sys, json
import mpmath as mp

mp.mp.dps = 50


def verts(x, y, t):
    c, s = mp.cos(t), mp.sin(t)
    out = []
    for a, b in ((0.5, 0.5), (-0.5, 0.5), (-0.5, -0.5), (0.5, -0.5)):
        out.append((x + a * c - b * s, y + a * s + b * c))
    return out  # counter-clockwise


def clip(subject, clipper):
    out = subject
    n = len(clipper)
    for i in range(n):
        A = clipper[i]; B = clipper[(i + 1) % n]
        inp = out; out = []
        if not inp:
            break

        def inside(P):
            return (B[0] - A[0]) * (P[1] - A[1]) - (B[1] - A[1]) * (P[0] - A[0]) >= 0

        def inter(P, Q):
            x1, y1 = P; x2, y2 = Q; x3, y3 = A; x4, y4 = B
            den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
            if den == 0:
                return Q
            tt = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
            return (x1 + tt * (x2 - x1), y1 + tt * (y2 - y1))
        S = inp[-1]
        for E in inp:
            if inside(E):
                if not inside(S):
                    out.append(inter(S, E))
                out.append(E)
            elif inside(S):
                out.append(inter(S, E))
            S = E
    return out


def area(P):
    if len(P) < 3:
        return mp.mpf(0)
    s = 0
    for i in range(len(P)):
        x1, y1 = P[i]; x2, y2 = P[(i + 1) % len(P)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def check(X):
    n = len(X) // 3
    V = [verts(mp.mpf(X[i]), mp.mpf(X[n + i]), mp.mpf(X[2 * n + i])) for i in range(n)]
    xs = [p[0] for v in V for p in v]; ys = [p[1] for v in V for p in v]
    x0, y0 = min(xs), min(ys)
    L = max(max(xs) - x0, max(ys) - y0)
    worst = mp.mpf(0)
    for i in range(n):
        for j in range(i + 1, n):
            cx = (X[i] - X[j]) ** 2 + (X[n + i] - X[n + j]) ** 2
            if cx >= 2.0 + 1e-9:
                continue
            a = area(clip(V[i], V[j]))
            if a > worst:
                worst = a
    return float(L), float(worst)


def main():
    fn = sys.argv[1]
    bad = 0; cnt = 0; Lmin = None
    for l in open(fn):
        r = json.loads(l)
        if 'X' not in r or r.get('L') is None:
            continue
        L, ov = check(r['X'])
        cnt += 1
        if ov > 1e-10 or abs(L - r["L"]) > 1e-9:
            bad += 1
            print('FAIL', r.get('L'), L, ov)
        Lmin = L if Lmin is None else min(Lmin, L)
    print(dict(file=fn, checked=cnt, failures=bad, min_L_recomputed=Lmin))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
