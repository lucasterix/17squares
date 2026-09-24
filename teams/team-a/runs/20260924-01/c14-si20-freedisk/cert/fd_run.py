"""fd_run.py -- DRIVER (discovery side): process p-boxes of the fundamental domain F', producing certificate
records (JSON lines) that fd_verify.py checks exactly.  A record:
  {"pbox": [x0,x1,y0,y1], "rho": "p/q", "certs": [{"job": header, "tree": tree}, ...]}
Strategy per p-box (centre P, rho = 1/2 - (rational upper bound of the half-diagonal)):
  1. A-only cluster (tilt-free);  2. tilt-free T-disk cluster;
  3. T1 cluster tiling of [R, MMAX] (both signs), T2 cluster tiling of [R, MMAX] (both signs);
     with the rank-cut box [MMIN, R]^2 (H16-R3) this covers the tilt domain;  if one side fails on some tilts,
     the other side is also tiled on [MMIN, R].
Unfinished p-boxes are reported as FAIL (the caller splits them)."""
import json, math, sys, time, os
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fd_core as C
import fd_bnb as B

NB_T1 = [(0, 0), (0, 1), (0, 2), (1, 0), (2, 0), (1, 2), (2, 1)]
NB_T2 = [(3, 3), (3, 2), (3, 1), (2, 3), (1, 3), (1, 2), (2, 1)]
FULLBOX, _ = C.centre_box()


def near_cells(P, reach=F(18, 10)):
    out = []
    for c in C.CELLS:
        k = C.key(*c)
        X0, X1 = FULLBOX["X" + k]; Y0, Y1 = FULLBOX["Y" + k]
        dx = max(X0 - P[0], F(0), P[0] - X1); dy = max(Y0 - P[1], F(0), P[1] - Y1)
        if dx * dx + dy * dy <= reach * reach:
            out.append(c)
    return out


def rho_for(x0, x1, y0, y1):
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    h2 = hx * hx + hy * hy
    hd = F(math.ceil(math.sqrt(float(h2)) * 10 ** 6) + 1, 10 ** 6)
    while hd * hd < h2:
        hd += F(1, 10 ** 6)
    return F(1, 2) - hd


DEADLINE = [None]


class BoxTimeout(Exception):
    pass


def run_job(P, rho, cells, ts, tilts, budget):
    if DEADLINE[0] is not None and time.time() > DEADLINE[0]:
        raise BoxTimeout()
    g = B.Gen(P, rho, tilts, {"aa"}, max_nodes=budget, cells=cells, ts=ts)
    try:
        tree = g.run()
    except (ValueError, TimeoutError) as e:
        return None, type(e).__name__, g.nodes
    hdr = {"P": [str(P[0]), str(P[1])], "rho": str(rho), "cells": [list(c) for c in cells], "ts": list(ts),
           "tilts": None if tilts is None else {str(i): [str(T.m0), str(T.m1), T.sg] for i, T in tilts.items()},
           "mode": ["aa"]}
    return {"job": hdr, "tree": tree}, "C", g.nodes


def tile(P, rho, cells, i, sg, a, b, budget, wmin, log):
    """adaptive tiling of [a,b] for T_i cluster with sign sg; returns (certs, failed_intervals)."""
    certs, fails = [], []
    stack = [(a, b)]
    while stack:
        m0, m1 = stack.pop()
        w_ = m1 - m0
        bud = 150 if w_ > 2 * wmin else (budget if w_ > wmin / 2 else 4 * budget)
        cert, st, n = run_job(P, rho, cells, (i,), {i: C.Tilt(m0, m1, sg)}, bud)
        log.append((i, sg, float(m0), float(m1), st, n))
        if cert is not None:
            certs.append(cert)
        elif m1 - m0 > wmin / 4 and not (st == "ValueError" and m1 - m0 <= 2 * wmin):
            mid = (m0 + m1) / 2
            stack += [(mid, m1), (m0, mid)]
        else:
            fails.append((m0, m1))
    return certs, fails


def process(x0, x1, y0, y1, budget=2500, wmin=None, verbose=False):
    P = ((x0 + x1) / 2, (y0 + y1) / 2)
    rho = rho_for(x0, x1, y0, y1)
    rec = {"pbox": [str(x0), str(x1), str(y0), str(y1)], "rho": str(rho), "certs": []}
    log = []
    near = near_cells(P)
    cert, st, n = run_job(P, rho, near, (), {}, 800)
    log.append(("A", st, n))
    if cert:
        rec["certs"] = [cert]; return rec, log
    cert, st, n = run_job(P, rho, near, (1, 2), None, 800)
    log.append(("Z", st, n))
    if cert:
        rec["certs"] = [cert]; return rec, log
    R, M = C.R_RANK, C.MMAX
    if wmin is None:
        wmin = (M - R) / 64
    c1 = sorted(set(near) | set(NB_T1)); c2 = sorted(set(near) | set(NB_T2))
    res = {}
    for i, cells in ((1, c1), (2, c2)):
        for sg in (1, -1):
            res[(i, sg, "hi")] = tile(P, rho, cells, i, sg, R, M, budget, wmin, log)
    f1 = any(res[(1, sg, "hi")][1] for sg in (1, -1))
    f2 = any(res[(2, sg, "hi")][1] for sg in (1, -1))
    if f1 and f2:
        return None, log
    if f1:
        for sg in (1, -1):
            res[(2, sg, "lo")] = tile(P, rho, c2, 2, sg, C.MMIN, R, budget, wmin, log)
            if res[(2, sg, "lo")][1]:
                return None, log
    if f2:
        for sg in (1, -1):
            res[(1, sg, "lo")] = tile(P, rho, c1, 1, sg, C.MMIN, R, budget, wmin, log)
            if res[(1, sg, "lo")][1]:
                return None, log
    for k, (certs, fails) in res.items():
        rec["certs"] += certs
    return rec, log


if __name__ == "__main__":
    # usage: fd_run.py OUT.jsonl x0,x1,y0,y1 [x0,x1,y0,y1 ...]
    out = sys.argv[1]
    for spec in sys.argv[2:]:
        x0, x1, y0, y1 = (F(v) for v in spec.split(","))
        t0 = time.time()
        rec, log = process(x0, x1, y0, y1)
        with open(out, "a") as fh:
            if rec is not None:
                fh.write(json.dumps(rec) + "\n")
        print(spec, "OK" if rec else "FAIL", "%.1fs" % (time.time() - t0), log[:6], "... %d jobs" % len(log), flush=True)


_LAST_PART = {}


def tile_from(P, rho, cells, i, sg, a, b, nstart, budget, wmin, log):
    """tile [a,b]; start from the final partition of the previous call with the same (i, sg, a, b) if any
    (neighbouring p-boxes need similar tilt partitions), else from nstart equal pieces."""
    certs, fails = [], []
    key_ = (i, sg, a, b)
    pieces = _LAST_PART.get(key_) or [(a + (b - a) * j / nstart, a + (b - a) * (j + 1) / nstart) for j in range(nstart)]
    used = []
    for (m0, m1) in pieces:
        c, f = tile(P, rho, cells, i, sg, m0, m1, budget, wmin, log)
        certs += c; fails += f
        used += [(F(cc["job"]["tilts"][str(i)][0]), F(cc["job"]["tilts"][str(i)][1])) for cc in c] + list(f)
    used.sort()
    # coarsen: merge pairs of consecutive pieces so the next box can also try wider boxes
    merged = []
    k = 0
    while k < len(used):
        if k + 1 < len(used) and used[k][1] == used[k + 1][0]:
            merged.append((used[k][0], used[k + 1][1])); k += 2
        else:
            merged.append(used[k]); k += 1
    _LAST_PART[key_] = merged
    return certs, fails


def viable(P, rho, cells, i, log, budget=1500):
    """quick probe at three point tilts (sign +); True if all three certify."""
    for m in (C.MMIN, F(1, 8), C.MMAX):
        cert, st, n = run_job(P, rho, cells, (i,), {i: C.Tilt(m, m, 1)}, budget)
        log.append(("probe", i, float(m), st, n))
        if cert is None:
            return False
    return True


def process2(x0, x1, y0, y1, budget=1500, verbose=False):
    P = ((x0 + x1) / 2, (y0 + y1) / 2)
    rho = rho_for(x0, x1, y0, y1)
    rec = {"pbox": [str(x0), str(x1), str(y0), str(y1)], "rho": str(rho), "certs": []}
    log = []
    near = near_cells(P)
    cert, st, n = run_job(P, rho, near, (), {}, 800)
    log.append(("A", st, n))
    if cert:
        rec["certs"] = [cert]; return rec, log
    c1 = sorted(set(near) | set(NB_T1)); c2 = sorted(set(near) | set(NB_T2))
    v1 = viable(P, rho, c1, 1, log); v2 = viable(P, rho, c2, 2, log)
    wmin = (C.MMAX - C.MMIN) / 256
    R_, M, m_ = C.R_RANK, C.MMAX, C.MMIN
    if v1 or v2:
        order = [1, 2] if v1 else [2, 1]
        i = order[0]; cells = c1 if i == 1 else c2
        allc, allf = [], []
        for sg in (1, -1):
            c, f = tile_from(P, rho, cells, i, sg, m_, M, 8, budget, wmin, log)
            allc += c; allf += [(sg, a, b) for a, b in f]
        if not allf:
            rec["certs"] = allc; return rec, log
        # failures of T_i must lie in [MMIN, R]; then T_j must cover [R, MMAX] for both signs
        if all(b <= R_ for (_, a, b) in allf) and (v1 and v2):
            j = order[1]; cellsj = c1 if j == 1 else c2
            cj = []
            for sg in (1, -1):
                c, f = tile_from(P, rho, cellsj, j, sg, R_, M, 4, budget, wmin, log)
                if f:
                    return None, log
                cj += c
            rec["certs"] = allc + cj; return rec, log
        return None, log
    cert, st, n = run_job(P, rho, near, (1, 2), None, 3000)
    log.append(("Z", st, n))
    if cert:
        rec["certs"] = [cert]; return rec, log
    return None, log


def probe_pts(P, rho, cells, i, ms, log, budget=4000):
    for m in ms:
        cert, st, n = run_job(P, rho, cells, (i,), {i: C.Tilt(m, m, 1)}, budget)
        log.append(("probe", i, float(m), st, n))
        if cert is None:
            return False
    return True


def process3(x0, x1, y0, y1, budget=1500):
    """A-only; else a single T cluster over the whole tilt range; else the rank-cut combination
    (T1 on [R,MMAX] and T2 on [R,MMAX], both signs); else the tilt-free T-disk cluster."""
    P = ((x0 + x1) / 2, (y0 + y1) / 2)
    rho = rho_for(x0, x1, y0, y1)
    rec = {"pbox": [str(x0), str(x1), str(y0), str(y1)], "rho": str(rho), "certs": []}
    log = []
    near = near_cells(P, F(125, 100))
    cert, st, n = run_job(P, rho, near, (), {}, 800)
    log.append(("A", st, n))
    if cert:
        rec["certs"] = [cert]; return rec, log
    cl = {1: sorted(NB_T1), 2: sorted(NB_T2)}      # minimal clusters (smaller trees; any subset is valid)
    wmin = (C.MMAX - C.MMIN) / 256
    Rr, M, m_ = C.R_RANK, C.MMAX, C.MMIN
    full = {i: probe_pts(P, rho, cl[i], i, (m_, F(1, 8), M), log) for i in (1, 2)}
    hi_ok = {}
    done_hi = {}
    for i in (1, 2):
        if not full[i]:
            continue
        allc, allf = [], []
        for sg in (1, -1):
            c, f = tile_from(P, rho, cl[i], i, sg, m_, M, 8, budget, wmin, log)
            allc += c; allf += [(sg, a, b) for a, b in f]
        if not allf:
            rec["certs"] = allc; return rec, log
        if all(b <= Rr for (_, a, b) in allf):
            done_hi[i] = [c for c in allc if F(c["job"]["tilts"][str(i)][0]) >= Rr]
            hi_ok[i] = True
            done_hi[i] = allc     # all certified boxes are valid certificates; keep them all
    # rank-cut combination
    for i in (1, 2):
        if i in hi_ok:
            continue
        if not probe_pts(P, rho, cl[i], i, (Rr, F(1, 8), M), log):
            break
        allc = []
        ok = True
        for sg in (1, -1):
            c, f = tile_from(P, rho, cl[i], i, sg, Rr, M, 4, budget, wmin, log)
            if f:
                ok = False; break
            allc += c
        if not ok:
            break
        hi_ok[i] = True; done_hi[i] = allc
    if hi_ok.get(1) and hi_ok.get(2):
        rec["certs"] = done_hi[1] + done_hi[2]; return rec, log
    cert, st, n = run_job(P, rho, near, (1, 2), None, 3000)
    log.append(("Z", st, n))
    if cert:
        rec["certs"] = [cert]; return rec, log
    return None, log


def tile_pair(P, rho, cells, box1, box2, s1, s2, budget, wmin, log, maxjobs=400):
    """adaptive 2D tiling of box1 x box2 (m1, m2) for the pair cluster with signs (s1, s2)."""
    certs, fails = [], []
    stack = [(box1[0], box1[1], box2[0], box2[1])]
    jobs = 0
    while stack:
        a0, a1, b0, b1 = stack.pop()
        jobs += 1
        if jobs > maxjobs:
            fails.append((a0, a1, b0, b1)); fails += stack; break
        wide = max(a1 - a0, b1 - b0) > 2 * wmin
        cert, st, n = run_job(P, rho, cells, (1, 2), {1: C.Tilt(a0, a1, s1), 2: C.Tilt(b0, b1, s2)}, 150 if wide else budget)
        log.append(("pair", s1, s2, float(a0), float(a1), float(b0), float(b1), st, n))
        if cert is not None:
            certs.append(cert); continue
        if not wide and st == "ValueError":
            fails.append((a0, a1, b0, b1)); continue
        if a1 - a0 >= b1 - b0 and a1 - a0 > wmin:
            am = (a0 + a1) / 2
            stack += [(am, a1, b0, b1), (a0, am, b0, b1)]
        elif b1 - b0 > wmin:
            bm = (b0 + b1) / 2
            stack += [(a0, a1, bm, b1), (a0, a1, b0, bm)]
        else:
            fails.append((a0, a1, b0, b1))
    return certs, fails


def process4(x0, x1, y0, y1, budget=1500, tmax=150):
    """process3, then (tip fallback) pair jobs; gives up (FAIL, so the box is split) after tmax seconds."""
    DEADLINE[0] = time.time() + tmax
    try:
        return _process4(x0, x1, y0, y1, budget)
    except BoxTimeout:
        return None, [("timeout",)]
    finally:
        DEADLINE[0] = None


def _process4(x0, x1, y0, y1, budget=1500):
    rec, log = process3(x0, x1, y0, y1, budget)
    if rec is not None:
        return rec, log
    P = ((x0 + x1) / 2, (y0 + y1) / 2)
    if (P[0] - C.V / 2) ** 2 + (P[1] - C.V / 2) ** 2 > F(9, 100):
        return None, log
    rho = rho_for(x0, x1, y0, y1)
    cl = {1: sorted(NB_T1), 2: sorted(NB_T2)}
    Rr, M, m_ = C.R_RANK, C.MMAX, C.MMIN
    wmin = (M - m_) / 256
    certs = []
    # T1 and T2 singles on [R, M] (both signs); record their failures
    single_fail = {}
    for i in (1, 2):
        single_fail[i] = []
        for sg in (1, -1):
            c, f = tile_from(P, rho, cl[i], i, sg, Rr, M, 4, budget, wmin, log)
            certs += c; single_fail[i] += [(sg, a, b) for a, b in f]
    # uncovered (sign pair s1, s2) = (G1 x G2) minus [MMIN,R]^2 with G_i = F_i(s_i) u [MMIN, R]  (F_i in [R, M]):
    # a point with m1 >= R, m1 not in F1 is in a T1 strip; similarly for m2; both < R is the rank-cut box.
    cells = sorted(set(cl[1]) | set(cl[2]))
    for s1 in (1, -1):
        for s2 in (1, -1):
            G1 = [(a, b) for (sg, a, b) in single_fail[1] if sg == s1]
            G2 = [(a, b) for (sg, a, b) in single_fail[2] if sg == s2]
            if not G1 and not G2:
                continue
            G1 = G1 + [(m_, Rr)]; G2 = G2 + [(m_, Rr)]
            for (a0, a1) in G1:
                for (b0, b1) in G2:
                    if a1 <= Rr and b1 <= Rr:
                        continue
                    c, f = tile_pair(P, rho, cells, (a0, a1), (b0, b1), s1, s2, budget, wmin, log)
                    if f:
                        return None, log
                    certs += c
    rec = {"pbox": [str(x0), str(x1), str(y0), str(y1)], "rho": str(rho), "certs": certs}
    return rec, log
