"""search.py -- FLOAT DISCOVERY (HEURISTIC, not a certificate): minimise L over ACTUAL packings
of 17 unit squares in [0,L]^2 in the C14 pattern of orbit 20: fourteen A squares with tilt
<= 1/64 rad (enforced by the parametrisation th = TMAX*sin(phi)) placed in the 4x4 grid cells
other than the holes {(1,1),(2,2)}, and three free T squares.

Own code (worker c14-orbit20), written after reading the approach of
run 20260923-01/fifteen-core-sanity/sq.py (penalty + L-BFGS + fixed-L compression); no code
imported from there.

Overlap depth for squares i,j (separating-axis theorem, exact for two squares):
   depth = H(th_i - th_j) - max(|u_i.d|, |v_i.d|, |u_j.d|, |v_j.d|),  H(D) = (1+|cos D|+|sin D|)/2
Containment: half-extent h = (|cos th|+|sin th|)/2 per axis.
Energy E = sum max(depth,0)^2 + sum containment violations^2 (+ optional soft cell penalty that
keeps an A square's centre in its cell box, used only in the first phase of 'cellsoft' runs).

Usage:
  python3 search.py FAMILY NRUNS SEED OUT.jsonl      FAMILY in {witness, grid, random, diag}
Each record: family, seed, start description, final L, max violation, tilts (deg), centres.
"""
import json
import math
import random
import sys
import time

TMAX = 1.0 / 64.0
N = 17
NA = 14
V = 11689 / 2500
HOLES = [(1, 1), (2, 2)]
CELLS = [(k, l) for k in range(4) for l in range(4) if (k, l) not in HOLES]


# optional forced tilt ranges of the T squares: FORCED[k] = (lo, hi, sign), th = sign*(lo + (hi-lo)(1+sin p)/2)
FORCED = {}


def angles(x):
    th = []
    for k in range(N):
        p = x[3 * k + 2]
        if k < NA:
            th.append(TMAX * math.sin(p))
        elif k in FORCED:
            lo, hi, sg = FORCED[k]
            th.append(sg * (lo + (hi - lo) * (1 + math.sin(p)) / 2))
        else:
            th.append(p)
    return th


def dth(k, p):
    if k < NA:
        return TMAX * math.cos(p)
    if k in FORCED:
        lo, hi, sg = FORCED[k]
        return sg * (hi - lo) * math.cos(p) / 2
    return 1.0


def energy(x, L, grad=True, cellw=0.0):
    th = angles(x)
    cs = [math.cos(t) for t in th]
    sn = [math.sin(t) for t in th]
    g = [0.0] * (3 * N)
    gth = [0.0] * N
    gL = 0.0
    E = 0.0
    for k in range(N):
        c, s = cs[k], sn[k]
        h = 0.5 * (abs(c) + abs(s))
        dh = 0.5 * ((-s if c >= 0 else s) + (c if s >= 0 else -c))
        for idx in (0, 1):
            z = x[3 * k + idx]
            v1 = h - z
            if v1 > 0:
                E += v1 * v1
                g[3 * k + idx] -= 2 * v1
                gth[k] += 2 * v1 * dh
            v2 = z + h - L
            if v2 > 0:
                E += v2 * v2
                g[3 * k + idx] += 2 * v2
                gth[k] += 2 * v2 * dh
                gL -= 2 * v2
        if cellw > 0 and k < NA:
            ck, cl = CELLS[k]
            for idx, cc in ((0, ck), (1, cl)):
                lo = (cc + 0.5) * L / 4 - 0.37
                hi = (cc + 0.5) * L / 4 + 0.37
                z = x[3 * k + idx]
                if z < lo:
                    E += cellw * (lo - z) ** 2
                    g[3 * k + idx] -= 2 * cellw * (lo - z)
                    gL += 2 * cellw * (lo - z) * (cc + 0.5) / 4
                elif z > hi:
                    E += cellw * (z - hi) ** 2
                    g[3 * k + idx] += 2 * cellw * (z - hi)
                    gL -= 2 * cellw * (z - hi) * (cc + 0.5) / 4
    for i in range(N):
        xi, yi = x[3 * i], x[3 * i + 1]
        ci, si = cs[i], sn[i]
        for j in range(i + 1, N):
            dx = xi - x[3 * j]
            dy = yi - x[3 * j + 1]
            if dx * dx + dy * dy >= 2.0:
                continue
            cj, sj = cs[j], sn[j]
            D = th[i] - th[j]
            cD, sD = math.cos(D), math.sin(D)
            H = 0.5 * (1.0 + abs(cD) + abs(sD))
            p = (ci * dx + si * dy, -si * dx + ci * dy, cj * dx + sj * dy, -sj * dx + cj * dy)
            a = [abs(q) for q in p]
            m = max(a)
            dep = H - m
            if dep <= 0:
                continue
            E += dep * dep
            if not grad:
                continue
            f = 2 * dep
            dH = 0.5 * ((-sD if cD >= 0 else sD) + (cD if sD >= 0 else -cD))
            gth[i] += f * dH
            gth[j] -= f * dH
            k = a.index(m)
            sg = 1.0 if p[k] >= 0 else -1.0
            if k == 0:
                ax, ay = ci, si
                gth[i] -= f * sg * p[1]
            elif k == 1:
                ax, ay = -si, ci
                gth[i] += f * sg * p[0]
            elif k == 2:
                ax, ay = cj, sj
                gth[j] -= f * sg * p[3]
            else:
                ax, ay = -sj, cj
                gth[j] += f * sg * p[2]
            g[3 * i] -= f * sg * ax
            g[3 * i + 1] -= f * sg * ay
            g[3 * j] += f * sg * ax
            g[3 * j + 1] += f * sg * ay
    for k in range(N):
        g[3 * k + 2] = gth[k] * dth(k, x[3 * k + 2])
    return E, g, gL


def lbfgs(fun, x0, maxit=2000, m=10):
    x = list(x0)
    f, g = fun(x)
    S, Y = [], []
    n = len(x)
    for it in range(maxit):
        gn2 = sum(v * v for v in g)
        if gn2 < 1e-26:
            break
        q = list(g)
        al = []
        for s_, y_ in reversed(list(zip(S, Y))):
            r = 1.0 / sum(a * b for a, b in zip(s_, y_))
            a = r * sum(a1 * b1 for a1, b1 in zip(s_, q))
            al.append((a, r))
            q = [qq - a * yy for qq, yy in zip(q, y_)]
        if S:
            gm = sum(a * b for a, b in zip(S[-1], Y[-1])) / sum(b * b for b in Y[-1])
        else:
            gm = 1e-3 / math.sqrt(gn2)
        z = [gm * v for v in q]
        for (s_, y_), (a, r) in zip(zip(S, Y), reversed(al)):
            b = r * sum(a1 * b1 for a1, b1 in zip(y_, z))
            z = [zz + s1 * (a - b) for zz, s1 in zip(z, s_)]
        dvec = [-v for v in z]
        slope = sum(a * b for a, b in zip(dvec, g))
        if slope >= 0:
            dvec = [-v for v in g]
            slope = -gn2
            S, Y = [], []
        t = 1.0
        ok = False
        for _ in range(40):
            xn = [a + t * b for a, b in zip(x, dvec)]
            fn, gnew = fun(xn)
            if fn <= f + 1e-4 * t * slope:
                ok = True
                break
            t *= 0.5
        if not ok:
            break
        s_ = [a - b for a, b in zip(xn, x)]
        y_ = [a - b for a, b in zip(gnew, g)]
        if sum(a * b for a, b in zip(s_, y_)) > 1e-20:
            S.append(s_)
            Y.append(y_)
            if len(S) > m:
                S.pop(0)
                Y.pop(0)
        df = f - fn
        x, f, g = xn, fn, gnew
        if df < 1e-17 * max(1.0, abs(f)) and it > 30:
            break
    return x, f


def minimize_L(x0, L0, mus=(1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7), cellw=0.0, maxit=1500):
    z = list(x0) + [L0]
    for mu in mus:
        def fun(zz, mu=mu):
            E, g, gL = energy(zz[:-1], zz[-1], cellw=cellw)
            return zz[-1] + mu * E, [mu * v for v in g] + [1.0 + mu * gL]
        z, _ = lbfgs(fun, z, maxit=maxit)
    return z[:-1], z[-1]


def feasibilize(x, L, maxit=3000):
    def fun(z):
        E, g, _ = energy(z, L)
        return E, g
    return lbfgs(fun, x, maxit=maxit)


def compress(x, L, etol=1e-20, delta=2e-3, dmin=1e-9, maxsteps=120):
    """fixed-L feasibility descent; returns the smallest L at which E < etol was reached."""
    x, E = feasibilize(x, L)
    grow = 0
    while E >= etol and grow < 80:
        L *= 1.001
        x = [v * 1.001 if k % 3 != 2 else v for k, v in enumerate(x)]
        x, E = feasibilize(x, L)
        grow += 1
    if E >= etol:
        return x, L, False
    best = (x, L)
    steps = 0
    while delta > dmin and steps < maxsteps:
        steps += 1
        Lt = best[1] - delta
        r = Lt / best[1]
        xt = [v * r if k % 3 != 2 else v for k, v in enumerate(best[0])]
        xt, E = feasibilize(xt, Lt, maxit=2000)
        if E < etol:
            best = (xt, Lt)
            delta *= 1.5
        else:
            delta *= 0.4
    return best[0], best[1], True


def maxviol(x, L):
    th = angles(x)
    mv = 0.0
    for k in range(N):
        h = 0.5 * (abs(math.cos(th[k])) + abs(math.sin(th[k])))
        for idx in (0, 1):
            z = x[3 * k + idx]
            mv = max(mv, h - z, z + h - L)
    for i in range(N):
        for j in range(i + 1, N):
            dx = x[3 * i] - x[3 * j]
            dy = x[3 * i + 1] - x[3 * j + 1]
            ci, si, cj, sj = math.cos(th[i]), math.sin(th[i]), math.cos(th[j]), math.sin(th[j])
            D = th[i] - th[j]
            H = 0.5 * (1 + abs(math.cos(D)) + abs(math.sin(D)))
            m = max(abs(ci * dx + si * dy), abs(-si * dx + ci * dy), abs(cj * dx + sj * dy), abs(-sj * dx + cj * dy))
            mv = max(mv, H - m)
    return mv


def unsigned(t):
    t = math.fmod(t, math.pi / 2)
    if t < 0:
        t += math.pi / 2
    return min(t, math.pi / 2 - t)


def pattern(x, L):
    """cells of the 14 A squares by the grid of pitch L/4 (descriptive only) and T summary."""
    cells = [(int(min(3, max(0, x[3 * k] // (L / 4)))), int(min(3, max(0, x[3 * k + 1] // (L / 4))))) for k in range(NA)]
    holes = sorted(set((a, b) for a in range(4) for b in range(4)) - set(cells))
    dup = len(cells) != len(set(cells))
    return holes, dup


# ------------------------------------------------------------------ starts
def base_grid(Ls, jit, rng):
    x = []
    for (k, l) in CELLS:
        x += [(k + 0.5) * Ls / 4 + rng.uniform(-jit, jit), (l + 0.5) * Ls / 4 + rng.uniform(-jit, jit), rng.uniform(-1.5, 1.5)]
    return x


def start_witness(rng, wfile, third):
    """A squares at the witness core centres, T0,T1 at the witness centres/tilts, T3 given."""
    from fractions import Fraction as Q
    w = json.load(open(wfile))
    Z = [float(Q(v)) for v in w["centres_abs"]]
    keys = ["00", "01", "02", "03", "10", "12", "13", "20", "21", "23", "30", "31", "32", "33"]
    cen = {k: (Z[4 + 2 * q], Z[5 + 2 * q]) for q, k in enumerate(keys)}
    x = []
    for (k, l) in CELLS:
        cx, cy = cen[f"{k}{l}"]
        x += [cx, cy, rng.uniform(-1.5, 1.5) * 0.0]
    for i in range(2):
        t = 2 * math.atan(float(Q(w["m"][i]))) * w["signs"][i]
        x += [Z[2 * i], Z[2 * i + 1], t]
    x += list(third)
    return x


def run_one(x0, L0, cellw):
    t0 = time.time()
    x, L = minimize_L(x0, L0, cellw=cellw)
    if cellw > 0:
        x, L = minimize_L(x, L, mus=(1e4, 1e5, 1e6, 1e7), cellw=0.0)
    mv0 = maxviol(x, L)
    xc, Lc, ok = compress(x, L)
    mv = maxviol(xc, Lc)
    th = angles(xc)
    tl = [math.degrees(unsigned(t)) for t in th]
    holes, dup = pattern(xc, Lc)
    return {"L_pen": L, "mv_pen": mv0, "L": Lc, "feasible_float": ok, "maxviol": mv,
            "T_tilts_deg": [round(t, 4) for t in tl[NA:]], "A_maxtilt_deg": round(max(tl[:NA]), 4),
            "n_tilts_gt_1_64": sum(1 for t in th if unsigned(t) > TMAX + 1e-12),
            "grid_holes": holes, "dup_cells": dup, "x": [round(v, 12) for v in xc], "sec": round(time.time() - t0, 1)}


def main():
    fam, nruns, seed, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    rng = random.Random(seed)
    import glob
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    wfiles = sorted(f for f in glob.glob(os.path.join(here, "witness_in", "*_coupled*.json")))
    for r in range(nruns):
        cellw = 0.0
        if fam == "witness":
            wf = wfiles[r % len(wfiles)]
            # third square: in the other hole region or random, random tilt
            third = (rng.uniform(2.5, 3.6), rng.uniform(2.5, 3.6), rng.uniform(0, math.pi / 2))
            if "H2H2" in wf:
                third = (rng.uniform(1.0, 2.2), rng.uniform(1.0, 2.2), rng.uniform(0, math.pi / 2))
            x0 = start_witness(rng, wf, third)
            sc = 1.0 + rng.uniform(0.0, 0.03)
            x0 = [v * sc if k % 3 != 2 else v for k, v in enumerate(x0)]
            L0 = V * sc
            desc = {"wfile": os.path.basename(wf), "third": third, "scale": sc}
        elif fam in ("grid", "diag", "random"):
            Ls = 4.9
            x0 = base_grid(Ls, 0.05 if fam != "random" else 0.25, rng)
            h = Ls / 4
            if fam == "grid":
                # two T in hole (1,1) near the witness tilts, one in hole (2,2)
                t1 = math.radians(rng.uniform(34, 42)) * rng.choice((1, -1))
                t2 = math.radians(rng.uniform(34, 42)) * rng.choice((1, -1))
                x0 += [1.4 * h + rng.uniform(-0.2, 0.2), 1.75 * h + rng.uniform(-0.2, 0.2), t1]
                x0 += [1.75 * h + rng.uniform(-0.2, 0.2), 1.4 * h + rng.uniform(-0.2, 0.2), t2]
                x0 += [2.5 * h + rng.uniform(-0.2, 0.2), 2.5 * h + rng.uniform(-0.2, 0.2), rng.uniform(0, math.pi / 2)]
            elif fam == "diag":
                # three T squares spread along the diagonal corridor
                ts = [math.radians(rng.uniform(5, 45)) * rng.choice((1, -1)) for _ in range(3)]
                for q, tt in enumerate(ts):
                    c = (1.3 + 0.6 * q + rng.uniform(-0.15, 0.15)) * h
                    x0 += [c + rng.uniform(-0.2, 0.2), c + rng.uniform(-0.2, 0.2), tt]
            else:
                for q in range(3):
                    x0 += [rng.uniform(1.0, 3.2) * h, rng.uniform(1.0, 3.2) * h, rng.uniform(0, math.pi / 2)]
                cellw = 10.0
            L0 = Ls
            desc = {"Ls": Ls}
        else:
            raise SystemExit("unknown family")
        # forced tilt ranges (env SEARCH_FORCE="lo01,hi01;lo3,hi3" in degrees; empty = free)
        FORCED.clear()
        fs = os.environ.get("SEARCH_FORCE", "")
        if fs:
            r01, r3 = fs.split(";")
            rngs = {NA: r01, NA + 1: r01, NA + 2: r3}
            for k, rr in rngs.items():
                if not rr:
                    continue
                lo, hi = (math.radians(float(v)) for v in rr.split(","))
                t0 = x0[3 * k + 2]
                sg = 1.0 if math.sin(2 * t0) >= 0 else -1.0      # sign of the start orientation (mod pi/2)
                FORCED[k] = (lo, hi, sg)
                tu = min(max(unsigned(t0), lo), hi)
                x0[3 * k + 2] = math.asin(max(-1.0, min(1.0, 2 * (tu - lo) / (hi - lo) - 1))) if hi > lo else 0.0
            desc["forced"] = {str(k): [math.degrees(v[0]), math.degrees(v[1]), v[2]] for k, v in FORCED.items()}
        rec = run_one(x0, L0, cellw)
        rec["T_signed_deg"] = [round(math.degrees(t), 4) for t in angles(rec["x"])[NA:]]
        rec.update({"family": fam, "seed": seed, "run": r, "start": desc})
        with open(out, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(fam, r, "L=%.7f ok=%s mv=%.1e T=%s holes=%s A_t=%.3f" % (rec["L"], rec["feasible_float"], rec["maxviol"],
              rec["T_tilts_deg"], rec["grid_holes"], rec["A_maxtilt_deg"]), flush=True)


if __name__ == "__main__":
    main()
