"""HEURISTIC (floats, discovery only) search for feasible points of the relaxation R_core.

Nothing here is a proof. Any configuration with penalty ~ 0 must be rationalised and certified by rcore_check.py.

Usage: /opt/homebrew/bin/python3 search_rcore.py OUT.jsonl RESTARTS [--noJB] [--noRegime] [--plus] [--caseI] [--r R] [--seed S] [--procs P]\n--plus: R_core+ (adds b_1..b_3 in [rs,rs+d] and the full-core avoidance C2+); --caseI: forces shadow(Q1) in gap 1, shadow(Q2) in gap 2.

Parameters per restart: r (missing row), for j=1,2 signed tilt theta_j in [-pi/4,pi/4], centre (x_j,y_j);
core gaps g_0..g_3 >= 0 with sum D (p_1=g_0, p_2=g_0+s+g_1, p_3=g_0+2s+g_1+g_2).
Penalty = sum of squared violations of: containment, disjoint interiors (SAT depth), C4 (12 pinned row rectangles per
square), C2 (3 core x C_r rectangles per square), C5 (pinned column rectangles over core cap C_k), and, unless --noJB,
the joint chord budgets (rows: gamma / gamma+1; column pieces: gamma if inside a core else gamma+1).
"""
import json
import math
import random
import sys
import time
from multiprocessing import Pool

V = 11689 / 2500
GAMMA = 1689 / 2500
S = 3937 / 4000
if "--s" in sys.argv:          # alternate core side, e.g. --s 12303/12500 (control for the relaxation only)
    _n, _d = sys.argv[sys.argv.index("--s") + 1].split("/")
    S = float(_n) / float(_d)
D_ = V - 4 * S
D = S + D_
C = [(k * S + D_, (k + 1) * S) for k in range(4)]
B = [(i + GAMMA, i + 1.0) for i in range(4)]
REGIME = True   # set False via --noRegime to reproduce the F>D near-misses


def verts(x, y, th):
    c, s = math.cos(th), math.sin(th)
    u = (c, s)
    v = (-s, c)
    return [(x + a * u[0] / 2 + b * v[0] / 2, y + a * u[1] / 2 + b * v[1] / 2)
            for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]], [(1.0, 0.0), (0.0, 1.0), u, v]


def rect(xi, yi):
    (a, b), (c, d) = xi, yi
    return [(a, c), (b, c), (b, d), (a, d)]


def sat_gap(P, Q, axes):
    best = -1e9
    for n in axes:
        p = [t[0] * n[0] + t[1] * n[1] for t in P]
        q = [t[0] * n[0] + t[1] * n[1] for t in Q]
        g = max(min(q) - max(p), min(p) - max(q))
        if g > best:
            best = g
    return best


def chord_len(P, axis, level):
    other = 1 - axis
    out = []
    for a, b in zip(P, P[1:] + P[:1]):
        if a[other] == b[other]:
            if a[other] == level:
                out.extend((a[axis], b[axis]))
        else:
            t = (level - a[other]) / (b[other] - a[other])
            if 0 <= t <= 1:
                out.append(a[axis] + t * (b[axis] - a[axis]))
    return (max(out) - min(out)) if out else 0.0


def sup_sum(Ps, axis, lo, hi, knots):
    ks = sorted(set([lo, hi] + [k for k in knots if lo < k < hi]))
    best = -1e9
    for a, b in zip(ks, ks[1:]):
        if b - a < 1e-9:
            continue
        m1 = a + (b - a) / 3
        m2 = a + 2 * (b - a) / 3
        v1 = sum(chord_len(P, axis, m1) for P in Ps)
        v2 = sum(chord_len(P, axis, m2) for P in Ps)
        sl = (v2 - v1) / (m2 - m1)
        best = max(best, v1 + sl * (a - m1), v1 + sl * (b - m1))
    return best


def unpack(params, r=0):
    th1, x1, y1, th2, x2, y2, a0, a1, a2, a3 = params[:10]
    aa = [a0 * a0, a1 * a1, a2 * a2, a3 * a3]
    tot = sum(aa) + 1e-12
    g = [D * t / tot for t in aa]
    p = [g[0], g[0] + S + g[1], g[0] + 2 * S + g[1] + g[2]]
    b = None
    if len(params) > 10:
        b = [r * S + D_ * math.sin(c) ** 2 for c in params[10:13]]   # b_i in [rs, rs+d]
    return (th1, x1, y1), (th2, x2, y2), p, b


def penalty(params, r, use_jb=True, detail=False, mode=""):
    q1, q2, p, b = unpack(params, r)
    pen = 0.0
    det = {}
    Ps, axs = [], []
    for (th, x, y) in (q1, q2):
        P, ax = verts(x, y, th)
        Ps.append(P)
        axs.append(ax)
        for vx, vy in P:
            for t in (-vx, -vy, vx - V, vy - V):
                if t > 0:
                    pen += t * t
    g = sat_gap(Ps[0], Ps[1], axs[0] + axs[1])
    if g < 0:
        pen += g * g
        det["disjoint"] = g
    # surviving regime F = f_1 + f_2 <= D (SC1 excludes F > D; inherited-audited)
    if REGIME:
        F = fval(q1[0])[0] + fval(q2[0])[0]
        if F > D:
            pen += (F - D) ** 2
            det["regime F<=D"] = F - D
    cores = [(pi, pi + S) for pi in p]
    for j in range(2):
        for l in range(4):
            if l == r:
                continue
            for i in range(4):
                g = sat_gap(Ps[j], rect(B[i], C[l]), axs[j])
                if g < 0:
                    pen += g * g
                    det["C4 Q%d B%dxC%d" % (j + 1, i, l)] = g
        for i in range(3):
            g = sat_gap(Ps[j], rect(cores[i], C[r]), axs[j])
            if g < 0:
                pen += g * g
                det["C2 Q%d core%d" % (j + 1, i + 1)] = g
            for k in range(4):
                lo, hi = max(cores[i][0], C[k][0]), min(cores[i][1], C[k][1])
                if lo >= hi:
                    continue
                for m in range(4):
                    g = sat_gap(Ps[j], rect((lo, hi), B[m]), axs[j])
                    if g < 0:
                        pen += g * g
                        det["C5 Q%d core%d C%d B%d" % (j + 1, i + 1, k, m)] = g
    if b is not None:
        # R_core+: int Q_j avoids the full open row-r cores (p_i,p_i+s) x (b_i,b_i+s)
        for j in range(2):
            for i in range(3):
                g = sat_gap(Ps[j], rect(cores[i], (b[i], b[i] + S)), axs[j])
                if g < 0:
                    pen += g * g
                    det["C2+ Q%d core%d" % (j + 1, i + 1)] = g
    if "caseI" in mode:
        # force different columns: shadow of Q1 inside gap 1 = [p1+s, p2], shadow of Q2 inside gap 2 = [p2+s, p3]
        for j, (glo, ghi) in enumerate([(p[0] + S, p[1]), (p[1] + S, p[2])]):
            P = Ps[j]
            lo, hi = C[r]
            pts = [v for v in P if lo <= v[1] <= hi]
            for a_, b_ in zip(P, P[1:] + P[:1]):
                if a_[1] != b_[1]:
                    for lev in (lo, hi):
                        t = (lev - a_[1]) / (b_[1] - a_[1])
                        if 0 <= t <= 1:
                            pts.append((a_[0] + t * (b_[0] - a_[0]), lev))
            if pts:
                sh_lo, sh_hi = min(q[0] for q in pts), max(q[0] for q in pts)
                for e in (glo - sh_lo, sh_hi - ghi):
                    if e > 0:
                        pen += e * e
                        det["caseI shadow Q%d in gap %d" % (j + 1, j + 1)] = e
    if use_jb:
        ky = [v[1] for P in Ps for v in P]
        kx = [v[0] for P in Ps for v in P] + [c for pi in p for c in (pi, pi + S)]
        for l in range(4):
            bud = GAMMA + (1 if l == r else 0)
            e = sup_sum(Ps, 0, C[l][0], C[l][1], ky) - bud
            if e > 0:
                pen += e * e
                det["JB row C%d" % l] = e
        for k in range(4):
            lo, hi = C[k]
            cuts = sorted(set([lo, hi] + [c for pi in p for c in (pi, pi + S) if lo < c < hi]))
            for a, b in zip(cuts, cuts[1:]):
                mid = (a + b) / 2
                full = any(ci[0] < mid < ci[1] for ci in cores)
                bud = GAMMA if full else GAMMA + 1
                e = sup_sum(Ps, 1, a, b, kx) - bud
                if e > 0:
                    pen += e * e
                    det["JB col C%d (%.3f,%.3f) %s" % (k, a, b, "full" if full else "miss")] = e
    return (pen, det) if detail else pen


def nelder_mead(f, x0, step, iters, tol=1e-16):
    n = len(x0)
    pts = [list(x0)]
    for i in range(n):
        y = list(x0)
        y[i] += step[i]
        pts.append(y)
    vals = [f(p) for p in pts]
    for it in range(iters):
        order = sorted(range(n + 1), key=lambda i: vals[i])
        pts = [pts[i] for i in order]
        vals = [vals[i] for i in order]
        if vals[0] < tol:
            break
        cen = [sum(p[i] for p in pts[:-1]) / n for i in range(n)]
        xr = [cen[i] + (cen[i] - pts[-1][i]) for i in range(n)]
        fr = f(xr)
        if fr < vals[0]:
            xe = [cen[i] + 2 * (cen[i] - pts[-1][i]) for i in range(n)]
            fe = f(xe)
            if fe < fr:
                pts[-1], vals[-1] = xe, fe
            else:
                pts[-1], vals[-1] = xr, fr
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = [cen[i] + 0.5 * (pts[-1][i] - cen[i]) for i in range(n)]
            fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                best = pts[0]
                pts = [best] + [[best[i] + 0.5 * (p[i] - best[i]) for i in range(n)] for p in pts[1:]]
                vals = [vals[0]] + [f(p) for p in pts[1:]]
    i = min(range(n + 1), key=lambda i: vals[i])
    return pts[i], vals[i]


def rand_tilt(rng):
    u = rng.random()
    if u < 0.25:
        return rng.uniform(-0.05, 0.05)
    if u < 0.55:
        return rng.choice([-1, 1]) * rng.uniform(math.pi / 4 - 0.08, math.pi / 4)
    return rng.uniform(-math.pi / 4, math.pi / 4)


def fval(th):
    w = abs(math.cos(th)) + abs(math.sin(th))
    return w - GAMMA * (w * w - 1), w


def one_restart(args):
    seed, r, use_jb, regime, mode = args
    global REGIME
    REGIME = regime
    rng = random.Random(seed)
    x0 = []
    for j in range(2):
        th = rand_tilt(rng)
        f, w = fval(th)
        y = rng.uniform(r * S + f / 2, r * S + D - f / 2)
        x = rng.uniform(w / 2, V - w / 2)
        x0 += [th, x, y]
    x0 += [rng.uniform(0.05, 1.0) for _ in range(4)]
    step = [0.1, 0.2, 0.1, 0.1, 0.2, 0.1, 0.3, 0.3, 0.3, 0.3]
    if "plus" in mode:
        x0 += [rng.uniform(0, math.pi / 2) for _ in range(3)]
        step += [0.4, 0.4, 0.4]
    f = lambda pr: penalty(pr, r, use_jb, mode=mode)
    best, val = x0, f(x0)
    for stage in range(3):
        best, val = nelder_mead(f, best, step, 700)
        step = [t * 0.25 for t in step]
        if val < 1e-18:
            break
    pen, det = penalty(best, r, use_jb, detail=True, mode=mode)
    q1, q2, p, b = unpack(best, r)
    return {"seed": seed, "r": r, "JB": use_jb, "regime": regime, "mode": mode, "penalty": pen, "params": best, "b": b,
            "F": fval(q1[0])[0] + fval(q2[0])[0], "D": D,
            "Q1": {"theta_deg": math.degrees(q1[0]), "x": q1[1], "y": q1[2]},
            "Q2": {"theta_deg": math.degrees(q2[0]), "x": q2[1], "y": q2[2]}, "p": p,
            "violations": {k: v for k, v in sorted(det.items(), key=lambda kv: -abs(kv[1]))[:6]}}


def main():
    out = sys.argv[1]
    n = int(sys.argv[2])
    use_jb = "--noJB" not in sys.argv
    global REGIME
    REGIME = "--noRegime" not in sys.argv
    rs = [int(sys.argv[sys.argv.index("--r") + 1])] if "--r" in sys.argv else [0, 1, 2, 3]
    seed0 = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 1
    procs = int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 8
    mode = ("plus" if "--plus" in sys.argv else "") + ("caseI" if "--caseI" in sys.argv else "")
    jobs = [(seed0 + i, rs[i % len(rs)], use_jb, REGIME, mode) for i in range(n)]
    t0 = time.time()
    done = 0
    best = {}
    with Pool(procs) as pool, open(out, "a") as fh:
        for res in pool.imap_unordered(one_restart, jobs):
            fh.write(json.dumps(res) + "\n")
            fh.flush()
            done += 1
            r = res["r"]
            if r not in best or res["penalty"] < best[r]["penalty"]:
                best[r] = res
            if done % 20 == 0 or done == n:
                print("done %d/%d  t=%.0fs  best per r: %s" % (
                    done, n, time.time() - t0,
                    {r: "%.3e" % best[r]["penalty"] for r in sorted(best)}), flush=True)
    for r in sorted(best):
        b = best[r]
        print("r=%d best penalty %.3e  Q1 %s  Q2 %s  p=%s" % (
            r, b["penalty"], {k: round(v, 4) for k, v in b["Q1"].items()},
            {k: round(v, 4) for k, v in b["Q2"].items()}, [round(t, 4) for t in b["p"]]),
              "b=", None if b["b"] is None else [round(t, 4) for t in b["b"]])
        print("   top violations:", {k: "%.2e" % v for k, v in b["violations"].items()})


if __name__ == "__main__":
    main()
