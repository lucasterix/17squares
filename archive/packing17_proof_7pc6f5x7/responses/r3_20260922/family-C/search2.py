"""HEURISTIC structured float search for the relaxation R(r, kappa).  Not a proof.
Types: kappa constant k (both squares forced column k) or switch (k,k+1) at a in (d,s)
with column assignment (k,k), (k,k+1) [only (1,2)], (k+1,k+1).  Row r constant.
Usage: python3 search2.py <seed> <n_restarts> out.json
"""
import sys, math, random, json, time
import pairgeom as pg
from search import nelder_mead, unpack

Lf, sf, df, gf = float(pg.L), float(pg.S), float(pg.D), float(pg.G)
Df = sf + df

def w_of(t): return abs(math.cos(t)) + abs(math.sin(t))
def f_of(t):
    w = w_of(t); return w - gf * (w * w - 1)

def penalty_sq(p, r):
    sq1, sq2, br = unpack(p)
    try:
        out = pg.evaluate(sq1, sq2, r, br, s=sf, d=df, gamma=gf, L_=Lf)
    except AssertionError:
        return 10.0
    return sum(v * v for _, v in out)

def penalty_lin(p, r):
    sq1, sq2, br = unpack(p)
    out = pg.evaluate(sq1, sq2, r, br, s=sf, d=df, gamma=gf, L_=Lf)
    return sum(v for _, v in out), out

TYPES = []
for k in range(4): TYPES.append(("const", k, (k, k)))
TYPES += [("switch", 0, (1, 1)), ("switch", 1, (1, 1)), ("switch", 1, (1, 2)), ("switch", 1, (2, 2)), ("switch", 2, (2, 2))]

def structured_start(rng):
    r = rng.choice([0, 1, 2, 3])
    typ, k, cols = rng.choice(TYPES)
    t1, t2 = rng.uniform(0, math.pi / 2), rng.uniform(0, math.pi / 2)
    if rng.random() < 0.3: t1 = math.pi / 4 + rng.uniform(-0.05, 0.05)
    if rng.random() < 0.3: t2 = math.pi / 4 + rng.uniform(-0.05, 0.05)
    if rng.random() < 0.15: t1 = rng.uniform(0, 0.05)
    if rng.random() < 0.15: t2 = rng.uniform(0, 0.05)
    f1, f2 = f_of(t1), f_of(t2)
    if typ == "const":
        a = None; br = [df, df, df] if k > 0 else [sf, sf, sf]
        br = [df] * k + [sf] * (3 - k)
    else:
        a = rng.uniform(df + 0.01, sf - 0.01)
        br = [df] * k + [a] + [sf] * (2 - k)
    def xbox(col):
        if typ == "const": return col * sf, col * sf + Df
        if col == k: return col * sf, col * sf + a
        return col * sf + a, col * sf + Df
    def sample(col, f):
        lo, hi = xbox(col)
        lo, hi = lo + f / 2, hi - f / 2
        return rng.uniform(min(lo, hi), max(lo, hi))
    ylo, yhi = r * sf, r * sf + Df
    x1 = sample(cols[0], f1); x2 = sample(cols[1], f2)
    y1 = rng.uniform(ylo + f1 / 2, yhi - f1 / 2); y2 = rng.uniform(ylo + f2 / 2, yhi - f2 / 2)
    return r, [x1, y1, t1, x2, y2, t2] + br, (typ, k, cols)

def main():
    seed = int(sys.argv[1]); n = int(sys.argv[2]); outp = sys.argv[3]
    rng = random.Random(seed)
    results = []; t0 = time.time()
    for it in range(n):
        r, x0, info = structured_start(rng)
        f = lambda p: penalty_sq(p, r)
        x, v = nelder_mead(f, x0, [0.15, 0.15, 0.2, 0.15, 0.15, 0.2, 0.05, 0.05, 0.05], iters=2000)
        for st in (0.03, 0.006, 0.001):
            x, v = nelder_mead(f, x, [st] * 6 + [0.01] * 3, iters=1500)
            if v < 1e-26: break
        lin, out = penalty_lin(x, r)
        worst = sorted(out, key=lambda t: -t[1])[:4]
        results.append({"r": r, "type": info, "pen": lin, "pen_sq": v, "p": x,
                        "worst": [(nm, val) for nm, val in worst]})
        print(f"restart {it} r={r} {info} pen={lin:.3e} t={time.time()-t0:.0f}s", flush=True)
    results.sort(key=lambda d: d["pen"])
    json.dump(results, open(outp, "w"), indent=1)
    print("BEST", json.dumps(results[0]))

if __name__ == "__main__":
    main()
