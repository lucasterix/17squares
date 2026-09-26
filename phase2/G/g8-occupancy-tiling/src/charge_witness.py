# charge_witness.py -- g8: UPPER bounds on the frozen per-tile minimum charge by explicit witness poses.
# For every tile orbit representative (6x6 tiling at target T) and a few intervals, a float grid search
# picks a centre with small charge; the charge at that centre is then evaluated EXACTLY with fmpq
# (independent evaluator in the style of S8's e1_control: capture test on every site, rule tables from
# S8 path-B parser).  If F_exact(witness) < M/17 for every tile, then for EVERY valid lower bound mu(T)
# we have sum over any 17 tiles of mu(T) < M: the frozen-weight sum test cannot kill any pattern.
import sys, os, json, math
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 's8copy', 'src'))
from flint import fmpq
from pathb import parse, Q, trig

def main():
    Tstr = sys.argv[1]; out = sys.argv[2]
    ivs = [int(v) for v in (sys.argv[3] if len(sys.argv) > 3 else '0,1,2,3,4,5,64,300,700,1207,1600,2047').split(',')]
    cert = json.load(open(os.path.join(HERE, 's8copy', 'data', 'certificate.json')))
    P = parse(cert)
    L = Q(cert['L']); D = P['D']; M = P['budget']
    T = fmpq(*map(int, Tstr.split('/')))
    A = L / T
    eps = fmpq(1, 10 ** 11)
    ent = [[Q(v) for v in e] for e in cert['entries']]
    rules = [r for r in P['rules'] if r[2] > 0]
    sites_q = [(fmpq(pt[0], D), fmpq(pt[1], D)) for (pt, w) in P['sites']]
    sx = np.array([float(x) for x, y in sites_q]); sy = np.array([float(y) for x, y in sites_q])
    # rule arrays (float search)
    maxn = max(len(r[0]) for r in rules)
    img = np.full((len(rules), maxn), -1, np.int64)
    for i, r in enumerate(rules):
        img[i, :len(r[0])] = r[0]
    tabarr = np.zeros((len(rules), 1 << maxn), np.int64)
    for i, r in enumerate(rules):
        tabarr[i, :len(r[1])] = r[1]
    w = np.array([r[2] for r in rules], np.int64)
    ridx = np.arange(len(rules))
    Lf = float(L); Af = float(A)
    lo, hi = Af / 2, Lf - Af / 2
    E = [lo + (hi - lo) * k / 6 for k in range(7)]
    Eq = [A / 2 + (L - A) * fmpq(k, 6) for k in range(7)]

    def geom(k):
        a, b, t, Bc = ent[k]
        ct, st = trig(t)
        gmax = None
        for uu in (a, b):
            cu, su = trig(uu)
            g = ct * cu + st * su + abs(ct * su - st * cu)
            gmax = g if gmax is None or g > gmax else gmax
        B = (A - eps) / gmax
        r = A * min(sum(trig(a)), sum(trig(b))) / 2
        return ct, st, B, r

    def F_float(cx, cy, ct, st, hb):
        dx = sx - cx; dy = sy - cy
        u = ct * dx + st * dy; v = -st * dx + ct * dy
        cap = (np.abs(u) <= hb) & (np.abs(v) <= hb)
        # margin: distance of sites to the capture boundary (to avoid float ambiguity)
        marg = np.min(np.abs(np.maximum(np.abs(u), np.abs(v)) - hb))
        capi = np.concatenate([cap.astype(np.int64), [0]])
        state = np.zeros(len(rules), np.int64)
        for j in range(maxn):
            state |= capi[img[:, j]] << j
        val = int((tabarr[ridx, state] * w).sum())
        return val, marg

    def F_exact(cx, cy, ct, st, B):
        hb = B / 2
        cap = set()
        for i, (x, y) in enumerate(sites_q):
            ddx, ddy = x - cx, y - cy
            u = ct * ddx + st * ddy
            v = -st * ddx + ct * ddy
            if -hb <= u <= hb and -hb <= v <= hb:
                cap.add(i)
        F = 0
        for (im, tab, ww, bud, oi) in rules:
            s = 0
            for j, sidx in enumerate(im):
                if sidx in cap:
                    s |= 1 << j
            F += ww * tab[s]
        return F

    reps = [(0, 0), (0, 1), (1, 0), (0, 2), (2, 0), (1, 1), (1, 2), (2, 1), (2, 2)]
    res = []
    G = 14
    for (i, j) in reps:
        best = None
        for k in ivs:
            ct, st, B, r = geom(k)
            ctf, stf, hbf, rf = float(ct), float(st), float(B) / 2, float(r)
            x0, x1 = max(E[i], rf), min(E[i + 1], Lf - rf)
            y0, y1 = max(E[j], rf), min(E[j + 1], Lf - rf)
            if not (x0 < x1 and y0 < y1):
                continue
            for gx in range(G):
                for gy in range(G):
                    fx = min(max(gx / (G - 1), 1e-7), 1 - 1e-7); fy = min(max(gy / (G - 1), 1e-7), 1 - 1e-7)
                    cx = x0 + (x1 - x0) * fx; cy = y0 + (y1 - y0) * fy
                    val, marg = F_float(cx, cy, ctf, stf, hbf)
                    if marg < 1e-9:
                        continue
                    if best is None or val < best[0]:
                        best = (val, k, cx, cy)
        val, k, cx, cy = best
        ct, st, B, r = geom(k)
        cxq = fmpq(*float(cx).as_integer_ratio()); cyq = fmpq(*float(cy).as_integer_ratio())
        in_tile = (Eq[i] <= cxq <= Eq[i + 1]) and (Eq[j] <= cyq <= Eq[j + 1])
        in_env = (r <= cxq <= L - r) and (r <= cyq <= L - r)
        Fe = F_exact(cxq, cyq, ct, st, B)
        rec = dict(tile=[i, j], interval=k, cx=str(cxq), cy=str(cyq), F_float=val, F_exact=int(Fe),
                   ratio=float(Fe) * 17 / M, below_M17=bool(17 * Fe < M), in_tile=bool(in_tile), in_env=bool(in_env))
        res.append(rec)
        print(json.dumps(rec), flush=True)
    ok = all(r['below_M17'] and r['in_tile'] and r['in_env'] for r in res)
    top = sorted((r['F_exact'] for r in res), reverse=True)
    json.dump(dict(T=Tstr, M=M, reps=res, all_below=ok, max_witness=max(top),
                   seventeen_times_max_minus_M=17 * max(top) - M), open(out, 'w'), indent=1)
    print('ALL_BELOW', ok, '17*max - M =', 17 * max(top) - M)
    sys.exit(0 if ok else 3)

if __name__ == '__main__':
    main()
