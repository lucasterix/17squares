"""HEURISTIC (floats, DISCOVERY ONLY) search over the relaxation R_core+ (definitions: CORE_PLUS.md).

Own code (core-plus-x, run 20260923-01); structure inspired by run-01 search_rcore.py (same team, disclosed).
Nothing printed here is a proof. Candidates must be rationalised and checked by the exact checker.

Objective: minimise the MAXIMUM signed violation over all atoms (negative = every atom has slack), so a negative
optimum is a robust interior point (witness candidate) and a positive optimum is a near-miss of that size.

Usage: python3 search_plus.py OUT.jsonl RESTARTS --r R [--seed S] [--procs P] [--nojb] [--fam central|any]
        [--walls] [--phi0 DEG] [--rho RHO]
  --fam central : Q1 is forced into the near-miss family: unsigned tilt >= 45-phi0 deg, centre within rho (L_inf)
                  of (V/2, V/2);  --fam any : no family restriction (both squares free).
  --walls       : add the elementary wall insets p_1 >= iota, p_3 + s <= V - iota (W1, proved in CORE_PLUS.md).
"""
import json
import math
import random
import sys
import time
from multiprocessing import Pool

V = 11689 / 2500
G = 1689 / 2500
S = 3937 / 4000
d = V - 4 * S
D = S + d
IOTA = (1 - S) / 2
C = [(k * S + d, (k + 1) * S) for k in range(4)]
B = [(i + G, i + 1.0) for i in range(4)]


def sq(x, y, th):
    c, s = math.cos(th), math.sin(th)
    u, v = (c, s), (-s, c)
    P = [(x + a * u[0] / 2 + b * v[0] / 2, y + a * u[1] / 2 + b * v[1] / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return P, [u, v]


def gap_rect(P, ax, xi, yi):
    """SAT gap between polygon P (axes ax) and open rectangle xi x yi; >= 0 iff interiors disjoint."""
    best = -1e9
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    best = max(best, xi[0] - max(xs), min(xs) - xi[1], yi[0] - max(ys), min(ys) - yi[1])
    R = ((xi[0], yi[0]), (xi[1], yi[0]), (xi[1], yi[1]), (xi[0], yi[1]))
    for n in ax:
        p = [t[0] * n[0] + t[1] * n[1] for t in P]
        q = [t[0] * n[0] + t[1] * n[1] for t in R]
        best = max(best, min(q) - max(p), min(p) - max(q))
    return best


def gap_sq(P1, a1, P2, a2):
    best = -1e9
    for n in a1 + a2:
        p = [t[0] * n[0] + t[1] * n[1] for t in P1]
        q = [t[0] * n[0] + t[1] * n[1] for t in P2]
        best = max(best, min(q) - max(p), min(p) - max(q))
    return best


def chord(P, axis, lev):
    o = 1 - axis
    out = []
    for a, b in zip(P, P[1:] + P[:1]):
        if a[o] != b[o]:
            t = (lev - a[o]) / (b[o] - a[o])
            if 0 <= t <= 1:
                out.append(a[axis] + t * (b[axis] - a[axis]))
    return (max(out) - min(out)) if len(out) >= 2 else 0.0


def sup_sum(Ps, axis, lo, hi):
    o = 1 - axis
    ks = sorted(set([lo, hi] + [p[o] for P in Ps for p in P if lo < p[o] < hi]))
    best = -1e9
    for a, b in zip(ks, ks[1:]):
        if b - a < 1e-12:
            continue
        e = 1e-9 * (b - a)
        best = max(best, sum(chord(P, axis, a + e) for P in Ps), sum(chord(P, axis, b - e) for P in Ps))
    return best


def corner_slack(P, ax, flipx, flipy):
    """Float slack of the hypotheses of the corner lemma (Lemma 6) for the lines x = X, y = Y after reflecting so
    that X = 2s, Y = 2s+d.  Positive = the lemma applies (configuration excluded)."""
    Q = [((V - x) if flipx else x, (V - y) if flipy else y) for x, y in P]
    ns = []
    for (a, b) in ax:
        for sgn in (1, -1):
            n = (sgn * a * (-1 if flipx else 1), sgn * b * (-1 if flipy else 1))
            ns.append(n)
    n = max(ns, key=lambda t: min(t[0], t[1]))
    if min(n) <= 0:
        return -1.0
    X, Y = 2 * S, 2 * S + d
    vals = [p[0] * n[0] + p[1] * n[1] for p in Q]
    order = sorted(range(4), key=lambda i: vals[i])
    em = [Q[order[0]], Q[order[1]]]
    ep = [Q[order[2]], Q[order[3]]]
    sa = min(X - min(p[0] for p in em), max(p[0] for p in em) - X)
    sb = min(Y - min(p[1] for p in ep), max(p[1] for p in ep) - Y)
    def ch(axis, lev):
        o = 1 - axis
        out = []
        for a, b in zip(Q, Q[1:] + Q[:1]):
            if a[o] != b[o]:
                t = (lev - a[o]) / (b[o] - a[o])
                if 0 <= t <= 1:
                    out.append(a[axis] + t * (b[axis] - a[axis]))
        return (min(out), max(out)) if len(out) >= 2 else None
    cx, cy = ch(1, X), ch(0, Y)
    if cx is None or cy is None:
        return -1.0
    return min(min(n), sa, sb, cx[1] - 2, 2 + G - cy[0])


SIGMA0 = 1 - d / 64
DELTA0 = SIGMA0 - S


def struct_ranges(r):
    """STRUCT Lemma W3/W5 kernels G_k (columns) and G'_l (full rows l != r).  CONDITIONAL on TEAM-A-R01-STRUCT."""
    Gk = [(k * S + d - IOTA - (3 - k) * DELTA0, k * S + IOTA + k * DELTA0 + S) for k in range(4)]
    Qm, Qp = {}, {}
    for l in range(4):
        if l == r:
            continue
        if l == 0:
            Qm[l] = IOTA
        elif l - 1 == r:
            Qm[l] = l * S
        else:
            Qm[l] = max(l * S, Qm[l - 1] + SIGMA0)
    for l in (3, 2, 1, 0):
        if l == r:
            continue
        if l == 3:
            Qp[l] = V - S - IOTA
        elif l + 1 == r:
            Qp[l] = l * S + d
        else:
            Qp[l] = min(l * S + d, Qp[l + 1] - SIGMA0)
    Gl = {l: (Qp[l], Qm[l] + S) for l in Qm}
    return Gk, Gl


def point_poly_dist(pt, P, ax):
    """signed: positive distance outside, negative depth inside (float)."""
    best = -1e9
    for n in ax:
        for sg in (1, -1):
            nn = (sg * n[0], sg * n[1])
            h = max(p[0] * nn[0] + p[1] * nn[1] for p in P)
            best = max(best, pt[0] * nn[0] + pt[1] * nn[1] - h)
    if best <= 0:
        return best
    # outside: exact Euclidean distance to the polygon
    dm = 1e9
    for a, b in zip(P, P[1:] + P[:1]):
        vx, vy = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((pt[0] - a[0]) * vx + (pt[1] - a[1]) * vy) / (vx * vx + vy * vy)))
        dm = min(dm, math.hypot(pt[0] - a[0] - t * vx, pt[1] - a[1] - t * vy))
    return dm


def fval(th):
    w = abs(math.cos(th)) + abs(math.sin(th))
    return w - G * (w * w - 1)


def unpack(z, r):
    th1, x1, y1, th2, x2, y2, a0, a1, a2, a3, c1, c2, c3 = z
    aa = [a0 * a0, a1 * a1, a2 * a2, a3 * a3]
    tot = sum(aa) + 1e-15
    g = [D * t / tot for t in aa]
    p = [g[0], g[0] + S + g[1], g[0] + 2 * S + g[1] + g[2]]
    b = [r * S + d * math.sin(c) ** 2 for c in (c1, c2, c3)]
    return (th1, x1, y1), (th2, x2, y2), p, b


def atoms(z, r, opt):
    q1, q2, p, b = unpack(z, r)
    out = {}
    Ps, axs = [], []
    for j, (th, x, y) in enumerate((q1, q2)):
        P, ax = sq(x, y, th)
        Ps.append(P)
        axs.append(ax)
        out["C0 cont Q%d" % (j + 1)] = max(max(-vx, -vy, vx - V, vy - V) for vx, vy in P)
    out["C0 disj"] = -gap_sq(Ps[0], axs[0], Ps[1], axs[1])
    out["F<=D"] = fval(q1[0]) + fval(q2[0]) - D
    if opt.get("fam") == "central":
        phi0 = math.radians(opt["phi0"])
        t = abs(q1[0]) % (math.pi / 2)
        t = min(t, math.pi / 2 - t)
        out["fam tilt"] = (math.pi / 4 - phi0) - t
        out["fam cx"] = abs(q1[1] - V / 2) - opt["rho"]
        out["fam cy"] = abs(q1[2] - V / 2) - opt["rho"]
    cores = [(pi, pi + S) for pi in p]
    for j in range(2):
        P, ax = Ps[j], axs[j]
        for l in range(4):
            if l != r:
                for i in range(4):
                    out["C4 Q%d B%dxC%d" % (j + 1, i, l)] = -gap_rect(P, ax, B[i], C[l])
        for i in range(3):
            out["C2+ Q%d core%d" % (j + 1, i + 1)] = -gap_rect(P, ax, cores[i], (b[i], b[i] + S))
            for k in range(4):
                lo, hi = max(cores[i][0], C[k][0]), min(cores[i][1], C[k][1])
                if lo < hi:
                    for m in range(4):
                        out["C5 Q%d c%d C%d B%d" % (j + 1, i + 1, k, m)] = -gap_rect(P, ax, (lo, hi), B[m])
    if opt.get("corner"):
        for j in range(2):
            for flipx in (False, True):
                X = 2 * S + (d if flipx else 0)
                if flipx:
                    cov = any(ci[0] <= X < ci[1] for ci in cores)
                else:
                    cov = any(ci[0] < X <= ci[1] for ci in cores)
                if not cov:
                    continue
                for flipy in (False, True):
                    if (not flipy and r == 2) or (flipy and r == 1):
                        continue
                    out["CORNER Q%d %d%d" % (j + 1, flipx, flipy)] = corner_slack(Ps[j], axs[j], flipx, flipy)
    if opt.get("nob"):
        for k in list(out):
            if k.startswith("C2+"):
                del out[k]
        for j in range(2):
            for i in range(3):
                out["C2 Q%d core%d" % (j + 1, i + 1)] = -gap_rect(Ps[j], axs[j], cores[i], C[r])
    if opt.get("disc"):
        for j in range(2):
            for i in range(3):
                cc = (p[i] + S / 2, b[i] + S / 2)
                out["DISC Q%d core%d" % (j + 1, i + 1)] = 0.5 - point_poly_dist(cc, Ps[j], axs[j])
    if opt.get("pp"):
        # CONDITIONAL on TEAM-A-R01-STRUCT (Lemma W): W4(iii) spacing, W3/W5 kernels
        out["W4 spacing 12"] = SIGMA0 - (p[1] - p[0])
        out["W4 spacing 23"] = SIGMA0 - (p[2] - p[1])
        Gk, Gl = struct_ranges(r)
        for j in range(2):
            for k in range(4):
                for l, gl in Gl.items():
                    out["C4++ Q%d G%d x G'%d" % (j + 1, k, l)] = -gap_rect(Ps[j], axs[j], Gk[k], gl)
    if opt.get("walls"):
        out["W1 left"] = IOTA - p[0]
        out["W1 right"] = p[2] + S - (V - IOTA)
    if opt.get("jb", True):
        for l in range(4):
            out["JB row C%d" % l] = sup_sum(Ps, 0, C[l][0], C[l][1]) - (G + (1 if l == r else 0))
        for k in range(4):
            lo, hi = C[k]
            cuts = sorted(set([lo, hi] + [c for ci in cores for c in ci if lo < c < hi]))
            for a, bb in zip(cuts, cuts[1:]):
                mid = (a + bb) / 2
                full = any(ci[0] < mid < ci[1] for ci in cores)
                out["JB col C%d %.3f %s" % (k, a, "full" if full else "miss")] = sup_sum(Ps, 1, a, bb) - (G if full else G + 1)
    return out


def objective(z, r, opt):
    a = atoms(z, r, opt)
    vals = list(a.values())
    mx = max(vals)
    # smooth surrogate: max plus small sum of positive parts
    return mx + 0.1 * sum(v for v in vals if v > 0)


def nelder_mead(f, x0, step, iters):
    n = len(x0)
    pts = [list(x0)] + [[x0[j] + (step[j] if j == i else 0) for j in range(n)] for i in range(n)]
    vals = [f(p) for p in pts]
    for _ in range(iters):
        order = sorted(range(n + 1), key=lambda i: vals[i])
        pts = [pts[i] for i in order]
        vals = [vals[i] for i in order]
        cen = [sum(p[i] for p in pts[:-1]) / n for i in range(n)]
        xr = [2 * cen[i] - pts[-1][i] for i in range(n)]
        fr = f(xr)
        if fr < vals[0]:
            xe = [3 * cen[i] - 2 * pts[-1][i] for i in range(n)]
            fe = f(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = [(cen[i] + pts[-1][i]) / 2 for i in range(n)]
            fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                bst = pts[0]
                pts = [bst] + [[(bst[i] + p[i]) / 2 for i in range(n)] for p in pts[1:]]
                vals = [vals[0]] + [f(p) for p in pts[1:]]
    i = min(range(n + 1), key=lambda i: vals[i])
    return pts[i], vals[i]


def restart(args):
    seed, r, opt = args
    rng = random.Random(seed)
    z = []
    for j in range(2):
        if opt.get("init") == "struct" and ((j == 0 and rng.random() < 0.8) or (j == 1 and rng.random() < 0.5)):
            # structured start: near-diamond at a crossing of a column gap and a row gap adjacent to band C_r
            k = rng.randrange(5)
            yy = r * S + d / 2 + S * rng.randrange(2)
            th = rng.choice([-1, 1]) * (math.pi / 4 - rng.uniform(0, 0.15))
            x = k * S + d / 2 + rng.uniform(-0.03, 0.03)
            y = yy + rng.uniform(-0.03, 0.03)
            x = min(max(x, 0.72), V - 0.72)
        elif j == 0 and opt.get("fam") == "central":
            th = rng.choice([-1, 1]) * (math.pi / 4 - rng.uniform(0, math.radians(opt["phi0"])))
            x = V / 2 + rng.uniform(-opt["rho"], opt["rho"])
            y = V / 2 + rng.uniform(-opt["rho"], opt["rho"])
        else:
            u = rng.random()
            th = rng.uniform(-0.8, 0.8) if u < 0.6 else rng.choice([-1, 1]) * rng.uniform(0.6, math.pi / 4)
            f = fval(th)
            y = rng.uniform(r * S + f / 2, r * S + D - f / 2)
            x = rng.uniform(0.55, V - 0.55)
        z += [th, x, y]
    z += [rng.uniform(0.05, 1.0) for _ in range(4)] + [rng.uniform(0, math.pi / 2) for _ in range(3)]
    step = [0.05, 0.1, 0.1, 0.1, 0.2, 0.1, 0.3, 0.3, 0.3, 0.3, 0.4, 0.4, 0.4]
    f = lambda zz: objective(zz, r, opt)
    val = f(z)
    for stage in range(5):
        z, val = nelder_mead(f, z, step, 900)
        step = [t * 0.3 for t in step]
    a = atoms(z, r, opt)
    q1, q2, p, b = unpack(z, r)
    top = sorted(a.items(), key=lambda kv: -kv[1])[:8]
    return {"seed": seed, "r": r, "opt": opt, "maxviol": max(a.values()), "z": z,
            "Q1": [math.degrees(q1[0]), q1[1], q1[2]], "Q2": [math.degrees(q2[0]), q2[1], q2[2]], "p": p, "b": b,
            "top": top}


def main():
    out, n = sys.argv[1], int(sys.argv[2])
    arg = lambda k, dflt: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else dflt
    r = int(arg("--r", "1"))
    opt = {"jb": "--nojb" not in sys.argv, "fam": arg("--fam", "any"), "walls": "--walls" in sys.argv, "corner": "--corner" in sys.argv, "nob": "--nob" in sys.argv, "init": arg("--init", "rand"), "disc": "--disc" in sys.argv, "pp": "--pp" in sys.argv,
           "phi0": float(arg("--phi0", "3")), "rho": float(arg("--rho", "0.05"))}
    seed0, procs = int(arg("--seed", "1")), int(arg("--procs", "6"))
    t0 = time.time()
    best = None
    with Pool(procs) as pool, open(out, "a") as fh:
        for k, res in enumerate(pool.imap_unordered(restart, [(seed0 + i, r, opt) for i in range(n)])):
            fh.write(json.dumps(res) + "\n")
            fh.flush()
            if best is None or res["maxviol"] < best["maxviol"]:
                best = res
            if (k + 1) % 10 == 0 or k + 1 == n:
                print("done %d/%d t=%.0fs best maxviol %.3e" % (k + 1, n, time.time() - t0, best["maxviol"]), flush=True)
    print("BEST", json.dumps({kk: best[kk] for kk in ("maxviol", "Q1", "Q2", "p", "b")}))
    print("top atoms", [(k, "%.2e" % v) for k, v in best["top"]])


if __name__ == "__main__":
    main()
