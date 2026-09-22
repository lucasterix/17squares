"""HEURISTIC float search for a pair satisfying the relaxation R(r, kappa).
Nothing here is a proof.  Output: best penalty per restart, structure of near-misses.
Usage: python3 search.py <seed> <n_restarts> <r or -1 for all> [out.json]
"""
import sys, math, random, json, time
import pairgeom as pg

Lf, sf, df, gf = float(pg.L), float(pg.S), float(pg.D), float(pg.G)


def unpack(p):
    x1, y1, t1, x2, y2, t2, a1, a2, a3 = p
    sq1 = ((x1, y1), (math.cos(t1), math.sin(t1)))
    sq2 = ((x2, y2), (math.cos(t2), math.sin(t2)))
    br = sorted(min(sf, max(df, a)) for a in (a1, a2, a3))
    return sq1, sq2, tuple(br)


def penalty(p, r):
    sq1, sq2, br = unpack(p)
    try:
        out = pg.evaluate(sq1, sq2, r, br, s=sf, d=df, gamma=gf, L_=Lf)
    except AssertionError:
        return 10.0
    return sum(v for _, v in out)


def nelder_mead(f, x0, step, iters=3000, tol=1e-12):
    n = len(x0)
    pts = [list(x0)]
    for i in range(n):
        y = list(x0); y[i] += step[i]; pts.append(y)
    vals = [f(x) for x in pts]
    for it in range(iters):
        order = sorted(range(n + 1), key=lambda i: vals[i])
        pts = [pts[i] for i in order]; vals = [vals[i] for i in order]
        if vals[0] < tol:
            break
        cen = [sum(pts[i][j] for i in range(n)) / n for j in range(n)]
        xr = [cen[j] + (cen[j] - pts[-1][j]) for j in range(n)]
        fr = f(xr)
        if fr < vals[0]:
            xe = [cen[j] + 2 * (cen[j] - pts[-1][j]) for j in range(n)]
            fe = f(xe)
            if fe < fr:
                pts[-1], vals[-1] = xe, fe
            else:
                pts[-1], vals[-1] = xr, fr
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = [cen[j] + 0.5 * (pts[-1][j] - cen[j]) for j in range(n)]
            fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                for i in range(1, n + 1):
                    pts[i] = [pts[0][j] + 0.5 * (pts[i][j] - pts[0][j]) for j in range(n)]
                    vals[i] = f(pts[i])
        if it % 500 == 499:
            spread = max(abs(pts[i][j] - pts[0][j]) for i in range(1, n + 1) for j in range(n))
            if spread < 1e-11:
                break
    i = min(range(n + 1), key=lambda i: vals[i])
    return pts[i], vals[i]


def random_start(rng):
    return [rng.uniform(0.75, Lf - 0.75), rng.uniform(0.75, Lf - 0.75), rng.uniform(0, math.pi / 2),
            rng.uniform(0.75, Lf - 0.75), rng.uniform(0.75, Lf - 0.75), rng.uniform(0, math.pi / 2),
            rng.uniform(df, sf), rng.uniform(df, sf), rng.uniform(df, sf)]


def main():
    seed = int(sys.argv[1]); n = int(sys.argv[2]); rsel = int(sys.argv[3])
    outp = sys.argv[4] if len(sys.argv) > 4 else None
    rng = random.Random(seed)
    results = []
    t0 = time.time()
    for it in range(n):
        r = rsel if rsel >= 0 else rng.choice([0, 1, 2, 3])
        x0 = random_start(rng)
        step = [0.3, 0.3, 0.4, 0.3, 0.3, 0.4, 0.08, 0.08, 0.08]
        f = lambda p: penalty(p, r)
        x, v = nelder_mead(f, x0, step, iters=1500)
        # second stage: restart NM from the found point with smaller steps
        for st in (0.05, 0.01, 0.002):
            x, v = nelder_mead(f, x, [st] * 6 + [0.02] * 3, iters=1500)
            if v < 1e-13:
                break
        results.append({"r": r, "pen": v, "p": x})
        print(f"restart {it} r={r} pen={v:.3e} t={time.time()-t0:.0f}s", flush=True)
    results.sort(key=lambda d: d["pen"])
    if outp:
        json.dump(results, open(outp, "w"), indent=1)
    print("BEST", results[0])


if __name__ == "__main__":
    main()
