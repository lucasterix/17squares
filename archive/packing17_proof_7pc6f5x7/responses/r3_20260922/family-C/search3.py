"""HEURISTIC: structured search restricted to PROPER configurations: each square's fat
interval (chord > gamma) must overlap its assigned missing band part by >= EPS in both axes
(so that no square hides its fat interval inside a gap of the band structure).  Not a proof.
Usage: python3 search3.py <seed> <n_restarts> out.json
"""
import sys, math, random, json, time
import pairgeom as pg
from search import nelder_mead, unpack
from search2 import structured_start, TYPES, f_of, Lf, sf, df, gf, Df

EPS = 0.01

def proper_penalty(p, r, typ, k, cols):
    x1, y1, t1, x2, y2, t2 = p[:6]
    br = sorted(min(sf, max(df, a)) for a in p[6:9])
    a = [df] + br + [sf]
    pen = 0.0
    for (x, y, t, col) in ((x1, y1, t1, cols[0]), (x2, y2, t2, cols[1])):
        f = f_of(t)
        # missing part of the assigned column band
        lo, hi = max(col * sf + df, col * sf + a[col]), min((col + 1) * sf, col * sf + a[col + 1])
        ov = min(x + f / 2, hi) - max(x - f / 2, lo)
        pen += max(0.0, EPS - ov) ** 2
        lo, hi = r * sf + df, (r + 1) * sf
        ov = min(y + f / 2, hi) - max(y - f / 2, lo)
        pen += max(0.0, EPS - ov) ** 2
    return pen

def penalty_sq(p, r, info):
    sq1, sq2, br = unpack(p)
    try:
        out = pg.evaluate(sq1, sq2, r, br, s=sf, d=df, gamma=gf, L_=Lf)
    except AssertionError:
        return 10.0
    return sum(v * v for _, v in out) + 100 * proper_penalty(p, r, *info)

def main():
    seed = int(sys.argv[1]); n = int(sys.argv[2]); outp = sys.argv[3]
    rng = random.Random(seed)
    results = []; t0 = time.time()
    for it in range(n):
        r, x0, info = structured_start(rng)
        f = lambda p: penalty_sq(p, r, info)
        x, v = nelder_mead(f, x0, [0.15, 0.15, 0.2, 0.15, 0.15, 0.2, 0.05, 0.05, 0.05], iters=2000)
        for st in (0.03, 0.006, 0.001):
            x, v = nelder_mead(f, x, [st] * 6 + [0.01] * 3, iters=1500)
            if v < 1e-26: break
        sq1, sq2, br = unpack(x)
        out = pg.evaluate(sq1, sq2, r, br, s=sf, d=df, gamma=gf, L_=Lf)
        lin = sum(vv for _, vv in out)
        pp = proper_penalty(x, r, *info)
        worst = sorted(out, key=lambda t: -t[1])[:4]
        results.append({"r": r, "type": info, "pen": lin, "proper_pen": pp, "pen_sq": v, "p": x,
                        "worst": [(nm, val) for nm, val in worst]})
        print(f"restart {it} r={r} {info} pen={lin:.3e} proper={pp:.1e} t={time.time()-t0:.0f}s", flush=True)
    results.sort(key=lambda d: d["pen"] + d["proper_pen"])
    json.dump(results, open(outp, "w"), indent=1)
    print("BEST", json.dumps(results[0]))

if __name__ == "__main__":
    main()
