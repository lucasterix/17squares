#!/usr/bin/env python3
"""wp_indep.py -- independent exact continuum checker for weighted-point certificates.

Team A, run 20260923-02, worker wp147-kernel (NON-AUTHOR of the WP147 certificate).
Python 3 standard library only.  Every decision is an exact comparison of Python
integers (or fractions.Fraction in the witness evaluator).  No floating point is
used in any decision; floats appear only in timing and in printed summaries.

This file does NOT import, copy or call anything from the producer verifier.  Its
parametrisation (slope m = tan(theta) in [0,1] instead of a half-angle), its
membership primitive (a sqrt-free test of a + m b <= sqrt(1+m^2)/2 over an
m-interval), its wall clip, its top-task grid, its traversal and its accounting
are derived independently; the proofs are in KERNEL.txt.

Certificate format (the input format of the frozen certificate):
    first line  "K Lint W0 n"   then n lines "X Y w"
    L' = Lint / 2^K,  p_i = (X_i, Y_i) / 2^K,  integer weights w_i > 0.

What a complete run over ALL top tasks establishes (see KERNEL.txt):
  (A) exact integer checks: syntax, L' >= 1, 0 <= X,Y <= Lint, w > 0, distinct
      points, invariance of the weighted set under all 8 symmetries of the
      container, and total weight < 17 W0;
  (B) every closed unit square contained in [0,L']^2 contains points of total
      weight >= W0.  By the proved reduction it suffices to cover all placements
      (c, m) with c in [1/2, L'/2]^2, m = tan(theta) in [0,1], c_x, c_y >= r(m),
      where r(m) = (1+m) / (2 sqrt(1+m^2)).
A single `run` covers a contiguous INCLUSIVE range of top tasks; `merge` checks
that a set of range results covers every top task exactly once, all CLOSED.

Usage:
  wp_indep.py info  CERT
  wp_indep.py run   CERT --tasks FIRST LAST --out FILE.json --procs P   (P in {1,2})
  wp_indep.py merge CERT FILE1.json [FILE2.json ...] [--out VERDICT.json]
  wp_indep.py weight CERT CX CY M      (exact weight of one placement; rationals "p/q")
Exit codes: 0 verified / ok, 1 not verified, 2 invalid input or usage.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
from fractions import Fraction

SCHEMA_RANGE = "wp_indep-range/1"
SCHEMA_MERGE = "wp_indep-merge/1"
NSQ = 17                      # number of squares in the weight argument (fixed)

# Default parameters.  They define the top-task list; all range results that are
# merged must carry identical parameters.  None of them affects soundness except
# through the proved lemmas; they only affect speed and the give-up point.
DEFAULT_PARAMS = {
    "grid": [20, 20, 8],      # top grid over [1/2, L'/2] x [1/2, L'/2] x [0, 1] (slope)
    "extra_s": 36,            # position scale 2^S with S = K + extra_s
    "t_bits": 48,             # slope scale 2^T
    "split_kappa": [3, 4],    # slope width is weighted by 3/4 when choosing the split axis
    "min_log2": 32,           # give-up widths: 2^-32 in position and in slope
    "node_budget": 2000000,   # give-up: nodes per top task
}

_INT_RE = re.compile(r"^[+-]?[0-9]+$")


class InputError(Exception):
    """Invalid certificate or invalid parameters (never a verification result)."""


# ---------------------------------------------------------------------------
# certificate parsing and exact checks (A)
# ---------------------------------------------------------------------------

def parse_certificate(text):
    toks = text.split()
    if len(toks) < 4:
        raise InputError("certificate too short: need 'K Lint W0 n'")
    for t in toks:
        if not _INT_RE.match(t):
            raise InputError("non-integer token in certificate: %r" % t[:40])
    vals = [int(t) for t in toks]
    K, Lint, W0, n = vals[0], vals[1], vals[2], vals[3]
    if not (0 <= K <= 64):
        raise InputError("K must satisfy 0 <= K <= 64")
    if Lint <= 0:
        raise InputError("Lint must be positive")
    if W0 <= 0:
        raise InputError("W0 must be positive")
    if n < 0:
        raise InputError("n must be nonnegative")
    if len(vals) != 4 + 3 * n:
        raise InputError("token count %d != 4 + 3n = %d" % (len(vals), 4 + 3 * n))
    pts = [(vals[4 + 3 * i], vals[5 + 3 * i], vals[6 + 3 * i]) for i in range(n)]
    return K, Lint, W0, pts


def exact_checks(K, Lint, W0, pts):
    """Exact integer checks (A).  Returns (ok, details)."""
    det = {}
    errs = []
    if Lint < (1 << K):
        errs.append("L' < 1: no unit square fits; statement unsupported by this checker")
    wmap = {}
    for (x, y, w) in pts:
        if w <= 0:
            errs.append("nonpositive weight at (%d,%d)" % (x, y))
        if not (0 <= x <= Lint and 0 <= y <= Lint):
            errs.append("point (%d,%d) outside [0,Lint]^2" % (x, y))
        if (x, y) in wmap:
            errs.append("duplicate point (%d,%d)" % (x, y))
        wmap[(x, y)] = w
    # all eight symmetries of [0,Lint]^2 (not only generators)
    maps = [
        lambda x, y: (x, y), lambda x, y: (Lint - x, y),
        lambda x, y: (x, Lint - y), lambda x, y: (Lint - x, Lint - y),
        lambda x, y: (y, x), lambda x, y: (Lint - y, x),
        lambda x, y: (y, Lint - x), lambda x, y: (Lint - y, Lint - x),
    ]
    sym_ok = True
    for gi, g in enumerate(maps):
        for (x, y, w) in pts:
            if wmap.get(g(x, y)) != w:
                sym_ok = False
                errs.append("weighted set not invariant under symmetry #%d at (%d,%d)" % (gi, x, y))
                break
    total = sum(w for (_, _, w) in pts)
    det["total_weight"] = total
    det["nsq_times_W0"] = NSQ * W0
    det["total_lt_17W0"] = total < NSQ * W0
    if not total < NSQ * W0:
        errs.append("total weight %d >= 17*W0 = %d" % (total, NSQ * W0))
    det["d4_invariant"] = sym_ok
    det["errors"] = errs[:20]
    return (len(errs) == 0), det


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def kernel_sha256():
    return file_sha256(os.path.abspath(__file__))


def validate_params(params):
    p = dict(DEFAULT_PARAMS)
    p.update(params or {})
    g = p["grid"]
    if not (isinstance(g, list) and len(g) == 3 and all(isinstance(v, int) and v >= 1 for v in g)):
        raise InputError("grid must be three positive integers")
    for key in ("extra_s", "t_bits", "min_log2", "node_budget"):
        if not (isinstance(p[key], int) and p[key] >= 1):
            raise InputError("%s must be a positive integer" % key)
    if p["t_bits"] < p["min_log2"] + 2 or p["extra_s"] < p["min_log2"] + 2:
        raise InputError("scales must exceed the give-up resolution by >= 2 bits")
    kap = p["split_kappa"]
    if not (isinstance(kap, list) and len(kap) == 2 and all(isinstance(v, int) and v >= 1 for v in kap)):
        raise InputError("split_kappa must be two positive integers")
    return p


# ---------------------------------------------------------------------------
# the continuum kernel (B)
# ---------------------------------------------------------------------------

_G = {}


def setup(K, Lint, W0, pts, params):
    """Initialise the per-process constants (also used by tests)."""
    p = validate_params(params)
    S = K + p["extra_s"]
    T = p["t_bits"]
    sh = S - K
    # points at scale 2^S, heaviest first (order is irrelevant for soundness)
    P = sorted(((x << sh, y << sh, w) for (x, y, w) in pts), key=lambda t: (-t[2], t[0], t[1]))
    _G.clear()
    _G.update(dict(
        K=K, Lint=Lint, W0=W0, S=S, T=T, PTS=P, params=p,
        ONE_S=1 << S, TT=1 << T, SS2=1 << (2 * S),
        XLO=1 << (S - 1),                 # 1/2 at scale 2^S
        XHI=Lint << (sh - 1),             # L'/2 at scale 2^S (sh >= 1)
        MINS=1 << (S - p["min_log2"]), MINT=1 << (T - p["min_log2"]),
        KAP_N=p["split_kappa"][0], KAP_D=p["split_kappa"][1],
        BUDGET=p["node_budget"], GRID=tuple(p["grid"]),
        _RAW=list(pts),
    ))
    return _G


def n_top_tasks(params):
    g = validate_params(params)["grid"]
    return g[0] * g[1] * g[2]


def top_box(idx):
    """Top task idx -> closed box [x0,x1] x [y0,y1] x [m0,m1] (integers at scales S, S, T).
    Breakpoints lo + floor(i*(hi-lo)/g), i = 0..g, are nondecreasing from lo to hi,
    so the g^3 closed boxes cover [1/2, L'/2]^2 x [0,1]."""
    gx, gy, gm = _G["GRID"]
    if not (0 <= idx < gx * gy * gm):
        raise InputError("task index out of range")
    ix, rem = divmod(idx, gy * gm)
    iy, im = divmod(rem, gm)
    lo, hi = _G["XLO"], _G["XHI"]
    wdt = hi - lo
    x0 = lo + (wdt * ix) // gx
    x1 = lo + (wdt * (ix + 1)) // gx
    y0 = lo + (wdt * iy) // gy
    y1 = lo + (wdt * (iy + 1)) // gy
    TT = _G["TT"]
    m0 = (TT * im) // gm
    m1 = (TT * (im + 1)) // gm
    return x0, x1, y0, y1, m0, m1


def r_floor(M):
    """Integer R with R <= 2^S r(m), m = M/2^T, r(m) = (1+m)/(2 sqrt(1+m^2)).
    R = isqrt(floor(x)) = floor(sqrt(x)) for x = 2^(2S)(2^T+M)^2 / (4(2^(2T)+M^2))."""
    TT = _G["TT"]
    num = _G["SS2"] * (TT + M) * (TT + M)
    den = 4 * (TT * TT + M * M)
    return math.isqrt(num // den)


def scan(x0, x1, y0, y1, m0, m1, cand):
    """Classify the candidate points for the box [x0,x1]x[y0,y1]x[m0,m1] (0<=m0<=m1<=2^T).
    Returns (sure, und, und_weight): sure = total weight of points that lie in EVERY
    placement S(c, arctan m) of the box; und = the remaining candidates that are not
    surely outside every placement.  Proof of each branch: KERNEL.txt section 3."""
    TT = _G["TT"]
    SS2 = _G["SS2"]
    HALF = SS2 >> 1           # (sqrt2/2)^2 = 1/2 at scale 2^(2S)
    QUART = SS2 >> 2          # (1/2)^2 = 1/4 at scale 2^(2S)
    P0 = TT * TT + m0 * m0
    P1 = TT * TT + m1 * m1
    Q0 = SS2 * P0
    Q1 = SS2 * P1
    I0 = m0 * m0 * SS2
    I1 = m1 * m1 * SS2

    def ok(A, B):
        # True  ==>  a + m b <= sqrt(1+m^2)/2 for every m in [m0, m1]
        # (a = A/2^S, b = B/2^S, m = M/2^T); exact, see KERNEL.txt Lemma 3.2.
        L = A * TT + B * m0
        if L > 0 and 4 * L * L > Q0:
            return False
        L = A * TT + B * m1
        if L > 0 and 4 * L * L > Q1:
            return False
        if A > 0 and B > 0:
            B4 = 4 * B * B
            if B4 * P0 > I0 and B4 * P1 < I1 and 4 * (A * A + B * B) > SS2:
                return False
        return True

    sure = 0
    und = []
    uw = 0
    for pt in cand:
        px, py, w = pt
        if px < x0:
            ex = x0 - px
        elif px > x1:
            ex = px - x1
        else:
            ex = 0
        if py < y0:
            ey = y0 - py
        elif py > y1:
            ey = py - y1
        else:
            ey = 0
        if ex * ex + ey * ey > HALF:
            continue                      # outside every placement: dropped
        fx = px - x0 if px - x0 > x1 - px else x1 - px
        fy = py - y0 if py - y0 > y1 - py else y1 - py
        if fx * fx + fy * fy <= QUART:
            sure += w                     # inside the inscribed disc of every placement
            continue
        if (ok(px - x0, py - y0) and ok(x1 - px, y1 - py)
                and ok(py - y0, x1 - px) and ok(y1 - py, px - x0)):
            sure += w
        else:
            und.append(pt)
            uw += w
    return sure, und, uw


# --- exact evaluation of one placement (independent simple formula) ---------

def placement_admissible(cx, cy, m, L):
    """Exact: is the closed unit square with centre (cx,cy) and slope m = tan(theta),
    0 <= m <= 1, contained in [0,L]^2?  Uses r(m) = (1+m)/(2 sqrt(1+m^2))."""
    if not (0 <= m <= 1):
        return False
    lhs = (1 + m) * (1 + m)
    for v in (cx, cy, L - cx, L - cy):
        if v < 0 or 4 * v * v * (1 + m * m) < lhs:
            return False
    return True


def placement_weight(cx, cy, m, pts_frac):
    """Exact weight of the closed unit square with centre (cx,cy), slope m (Fractions)."""
    n2 = 1 + m * m
    tot = 0
    for (px, py, w) in pts_frac:
        dx = px - cx
        dy = py - cy
        s = dx + m * dy
        t = dy - m * dx
        if 4 * s * s <= n2 and 4 * t * t <= n2:
            tot += w
    return tot


def _frac_points():
    K = _G["K"]
    den = 1 << K
    return [(Fraction(x, den), Fraction(y, den), w) for (x, y, w) in _G["_RAW"]]


def witness_search(x0, x1, y0, y1, m0, m1):
    """Try exact admissible placements in the (clipped) box; return the lightest one
    with weight < W0 as a certified counterexample to (B), or None."""
    S, T, W0 = _G["S"], _G["T"], _G["W0"]
    L = Fraction(_G["Lint"], 1 << _G["K"])
    pts = _frac_points()
    best = None
    ms = sorted({m0, m1, (m0 + m1) // 2})
    xs = sorted({x0, x1, (x0 + x1) // 2})
    ys = sorted({y0, y1, (y0 + y1) // 2})
    for M in ms:
        m = Fraction(M, 1 << T)
        rc = r_floor(M) + 1           # >= 2^S r(m)
        for X in xs + [max(x0, min(x1, rc))]:
            for Y in ys + [max(y0, min(y1, rc))]:
                cx, cy = Fraction(X, 1 << S), Fraction(Y, 1 << S)
                if not placement_admissible(cx, cy, m, L):
                    continue
                wgt = placement_weight(cx, cy, m, pts)
                if wgt < W0 and (best is None or wgt < best[0]):
                    best = (wgt, cx, cy, m)
    if best is None:
        return None
    wgt, cx, cy, m = best
    return {"weight": wgt, "W0": W0, "cx": str(cx), "cy": str(cy), "m": str(m),
            "meaning": "closed unit square, centre (cx,cy), angle arctan(m), inside [0,L']^2, weight < W0"}


# --- traversal of one top task ----------------------------------------------

def run_task(idx):
    """Depth-first bisection of top task idx.  Returns a result dict.
    Status CLOSED only if the stack empties, every processed node is closed, empty
    or split into two processed children, and both accounting identities hold."""
    W0 = _G["W0"]
    S, T = _G["S"], _G["T"]
    MINS, MINT = _G["MINS"], _G["MINT"]
    KN, KD = _G["KAP_N"], _G["KAP_D"]
    SHIFT = S - T
    budget = _G["BUDGET"]
    X0, X1, Y0, Y1, M0, M1 = top_box(idx)
    vol_top = (X1 - X0) * (Y1 - Y0) * (M1 - M0)
    vol_closed = 0
    vol_cut = 0
    nodes = closed = empty = internal = 0
    maxdepth = 0
    min_slack = None
    stack = [(X0, X1, Y0, Y1, M0, M1, _G["PTS"], 0, 0)]
    status = "CLOSED"
    detail = None
    while stack:
        x0, x1, y0, y1, m0, m1, cand, inh, depth = stack.pop()
        nodes += 1
        if nodes > budget:
            status = "GAVE_UP"
            detail = {"reason": "node budget %d exceeded" % budget}
            break
        if depth > maxdepth:
            maxdepth = depth
        v_in = (x1 - x0) * (y1 - y0) * (m1 - m0)
        R = r_floor(m0) + (1 << (S - 12))
        if x0 < R:
            x0 = R
        if y0 < R:
            y0 = R
        if x0 > x1 or y0 > y1:
            empty += 1
            vol_cut += v_in
            continue
        v_cl = (x1 - x0) * (y1 - y0) * (m1 - m0)
        vol_cut += v_in - v_cl
        sure, und, uw = scan(x0, x1, y0, y1, m0, m1, cand)
        tot = inh + sure
        if tot >= W0:
            closed += 1
            vol_closed += v_cl
            if min_slack is None or tot - W0 < min_slack:
                min_slack = tot - W0
            continue
        if tot + uw < W0:
            # every placement of this box has weight < W0; certify with an exact placement
            wit = witness_search(x0, x1, y0, y1, m0, m1)
            if wit is not None:
                status = "COUNTEREXAMPLE"
                detail = {"box": [x0, x1, y0, y1, m0, m1], "witness": wit}
                break
        wx, wy, wm = x1 - x0, y1 - y0, m1 - m0
        # candidate axes: those whose width is at least the give-up width
        best = None
        if wx >= MINS:
            best = (wx * KD, 0)
        if wy >= MINS and (best is None or wy * KD > best[0]):
            best = (wy * KD, 1)
        if wm >= MINT:
            sc = (wm * KN) << SHIFT if SHIFT >= 0 else (wm * KN) >> (-SHIFT)
            if best is None or sc > best[0]:
                best = (sc, 2)
        if best is None:
            wit = witness_search(x0, x1, y0, y1, m0, m1)
            status = "COUNTEREXAMPLE" if wit is not None else "FAILED"
            detail = {"box": [x0, x1, y0, y1, m0, m1], "sure_weight": tot,
                      "undecided_weight": uw, "witness": wit,
                      "reason": "box below give-up widths without reaching W0"}
            break
        axis = best[1]
        internal += 1
        d1 = depth + 1
        if axis == 0:
            h = (x0 + x1) >> 1
            stack.append((h, x1, y0, y1, m0, m1, und, tot, d1))
            stack.append((x0, h, y0, y1, m0, m1, und, tot, d1))
        elif axis == 1:
            h = (y0 + y1) >> 1
            stack.append((x0, x1, h, y1, m0, m1, und, tot, d1))
            stack.append((x0, x1, y0, h, m0, m1, und, tot, d1))
        else:
            h = (m0 + m1) >> 1
            stack.append((x0, x1, y0, y1, h, m1, und, tot, d1))
            stack.append((x0, x1, y0, y1, m0, h, und, tot, d1))
    if status == "CLOSED":
        # accounting identities: full binary tree and exact volume partition
        if stack or nodes != 2 * internal + 1 or nodes != closed + empty + internal:
            status = "ACCOUNTING_ERROR"
            detail = {"reason": "node identity violated"}
        elif vol_closed + vol_cut != vol_top:
            status = "ACCOUNTING_ERROR"
            detail = {"reason": "volume identity violated"}
    return {"task": idx, "status": status, "nodes": nodes, "closed": closed,
            "empty": empty, "internal": internal, "max_depth": maxdepth,
            "min_slack": min_slack, "detail": detail}


def _worker_init(K, Lint, W0, pts, params):
    setup(K, Lint, W0, pts, params)


def _worker_task(idx):
    t = time.time()
    try:
        r = run_task(idx)
    except Exception as e:  # any exception is a task failure, never a success
        r = {"task": idx, "status": "ERROR", "nodes": 0, "closed": 0, "empty": 0,
             "internal": 0, "max_depth": 0, "min_slack": None,
             "detail": {"reason": "exception: %r" % (e,)}}
    r["seconds"] = time.time() - t          # timing only; never used in a decision
    return r


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def load(cert_path):
    with open(cert_path, "r") as f:
        text = f.read()
    K, Lint, W0, pts = parse_certificate(text)
    return K, Lint, W0, pts, file_sha256(cert_path)


def cert_block(K, Lint, W0, pts, sha, ok, det):
    L = Fraction(Lint, 1 << K)
    return {"sha256": sha, "K": K, "Lint": Lint, "L": str(L), "W0": W0, "n": len(pts),
            "total_weight": det["total_weight"], "nsq": NSQ,
            "exact_checks": "PASS" if ok else "FAIL", "exact_check_details": det}


def _write_json_atomic(path, obj):
    tmp = path + ".tmp-%d" % os.getpid()
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)


def cmd_info(a):
    K, Lint, W0, pts, sha = load(a.cert)
    params = validate_params(_params_from_args(a))
    ok, det = exact_checks(K, Lint, W0, pts)
    N = n_top_tasks(params)
    print("certificate sha256 %s" % sha)
    print("L' = %s, W0 = %d, n = %d, total = %d (17 W0 = %d)" % (
        Fraction(Lint, 1 << K), W0, len(pts), det["total_weight"], NSQ * W0))
    print("exact checks (A): %s" % ("PASS" if ok else "FAIL " + "; ".join(det["errors"])))
    print("top tasks: %d (grid %s), indices 0..%d" % (N, params["grid"], N - 1))
    print("kernel sha256 %s" % kernel_sha256())
    return 0 if ok else 1


def _params_from_args(a):
    p = {}
    if getattr(a, "grid", None) is not None:
        p["grid"] = list(a.grid)
    if getattr(a, "node_budget", None) is not None:
        p["node_budget"] = a.node_budget
    return p


def cmd_run(a):
    t_start = time.time()
    K, Lint, W0, pts, sha = load(a.cert)
    params = validate_params(_params_from_args(a))
    if a.procs not in (1, 2):
        raise InputError("--procs must be 1 or 2")
    N = n_top_tasks(params)
    first, last = a.tasks
    if not (0 <= first <= last <= N - 1):
        raise InputError("--tasks FIRST LAST must satisfy 0 <= FIRST <= LAST <= %d" % (N - 1))
    odir = os.path.dirname(os.path.abspath(a.out))
    if not os.path.isdir(odir) or not os.access(odir, os.W_OK):
        raise InputError("output directory %s does not exist or is not writable" % odir)
    ok, det = exact_checks(K, Lint, W0, pts)
    idxs = list(range(first, last + 1))
    results = []
    if ok:
        if a.procs == 1:
            _worker_init(K, Lint, W0, pts, params)
            for i in idxs:
                results.append(_worker_task(i))
        else:
            import multiprocessing as mp
            ctx = mp.get_context("spawn")
            with ctx.Pool(a.procs, initializer=_worker_init,
                          initargs=(K, Lint, W0, pts, params)) as pool:
                for r in pool.imap(_worker_task, idxs, chunksize=1):
                    results.append(r)
    # accounting: exactly one result per assigned index, in order
    got = [r["task"] for r in results]
    coverage_ok = ok and got == idxs
    completed = sum(1 for r in results if r["status"] == "CLOSED")
    failures = [r for r in results if r["status"] != "CLOSED"]
    verified = coverage_ok and completed == len(idxs) and not failures
    slacks = [(r["min_slack"], r["task"]) for r in results if r["min_slack"] is not None]
    ms = min(slacks) if slacks else (None, None)
    out = {
        "schema": SCHEMA_RANGE,
        "kernel": {"file": "wp_indep.py", "sha256": kernel_sha256()},
        "certificate": cert_block(K, Lint, W0, pts, sha, ok, det),
        "params": params,
        "n_top_tasks": N,
        "range_inclusive": [first, last],
        "tasks_assigned": len(idxs),
        "tasks_completed": completed,
        "failures": len(failures) + (0 if coverage_ok else 1),
        "status": "RANGE_VERIFIED" if verified else "RANGE_NOT_VERIFIED",
        "nodes": sum(r["nodes"] for r in results),
        "leaves_closed": sum(r["closed"] for r in results),
        "leaves_empty": sum(r["empty"] for r in results),
        "internal_nodes": sum(r["internal"] for r in results),
        "max_depth": max([r["max_depth"] for r in results] or [0]),
        "min_slack": ms[0], "min_slack_task": ms[1],
        "min_slack_over_W0": (str(Fraction(ms[0], W0)) if ms[0] is not None else None),
        "per_task": [[r["task"], r["status"], r["nodes"], r["min_slack"]] for r in results],
        "failure_details": [{"task": r["task"], "status": r["status"], "detail": r["detail"]}
                            for r in failures][:50],
        "timing": {"elapsed_seconds": round(time.time() - t_start, 1), "procs": a.procs,
                   "per_task_seconds": [round(r.get("seconds", 0.0), 3) for r in results]},
    }
    _write_json_atomic(a.out, out)
    print("range [%d,%d] of %d: %s; completed %d/%d, failures %d, nodes %d, min slack %s, %.1fs" % (
        first, last, N, out["status"], completed, len(idxs), out["failures"], out["nodes"],
        out["min_slack_over_W0"], time.time() - t_start))
    if not ok:
        print("exact checks (A) FAILED: " + "; ".join(det["errors"]))
    return 0 if verified else 1


def merge_results(cert_path, files, expect_kernel=None):
    """Return (verified, report dict).  Pure accounting over range files."""
    K, Lint, W0, pts, sha = load(cert_path)
    ok, det = exact_checks(K, Lint, W0, pts)
    problems = []
    if not ok:
        problems.append("exact checks (A) fail on the certificate")
    kern = expect_kernel or kernel_sha256()
    seen = {}
    params = None
    N = None
    nodes = 0
    slack = None
    for fpath in files:
        with open(fpath) as f:
            r = json.load(f)
        tag = os.path.basename(fpath)
        if r.get("schema") != SCHEMA_RANGE:
            problems.append("%s: wrong schema" % tag)
            continue
        if r["kernel"]["sha256"] != kern:
            problems.append("%s: kernel hash %s != %s" % (tag, r["kernel"]["sha256"], kern))
        if r["certificate"]["sha256"] != sha:
            problems.append("%s: certificate hash differs" % tag)
        if r["certificate"]["exact_checks"] != "PASS":
            problems.append("%s: exact checks not PASS" % tag)
        if params is None:
            params, N = r["params"], r["n_top_tasks"]
        elif r["params"] != params or r["n_top_tasks"] != N:
            problems.append("%s: parameters differ between range files" % tag)
        if validate_params(r["params"]) != r["params"] or n_top_tasks(r["params"]) != r["n_top_tasks"]:
            problems.append("%s: inconsistent parameter block" % tag)
        first, last = r["range_inclusive"]
        idx_listed = [t[0] for t in r["per_task"]]
        if idx_listed != list(range(first, last + 1)):
            problems.append("%s: per-task list does not match its range" % tag)
        if r["tasks_assigned"] != last - first + 1 or r["tasks_completed"] != last - first + 1:
            problems.append("%s: range not completed (%d/%d)" % (tag, r["tasks_completed"],
                                                                 last - first + 1))
        if r["status"] != "RANGE_VERIFIED" or r["failures"] != 0:
            problems.append("%s: status %s, failures %s" % (tag, r["status"], r["failures"]))
        for (ti, st, nd, sl) in r["per_task"]:
            if st != "CLOSED":
                problems.append("%s: task %d status %s" % (tag, ti, st))
            if ti in seen:
                problems.append("task %d appears in %s and %s" % (ti, seen[ti], tag))
            seen[ti] = tag
            nodes += nd
            if sl is not None and (slack is None or sl < slack):
                slack = sl
    if N is None:
        problems.append("no range files")
    else:
        missing = [i for i in range(N) if i not in seen]
        if missing:
            problems.append("%d top tasks missing, first %s" % (len(missing), missing[:10]))
        extra = [i for i in seen if not (0 <= i < N)]
        if extra:
            problems.append("task indices outside 0..N-1: %s" % extra[:10])
    verified = not problems
    rep = {"schema": SCHEMA_MERGE, "verified": verified, "certificate_sha256": sha,
           "L": str(Fraction(Lint, 1 << K)), "W0": W0, "total_weight": det["total_weight"],
           "kernel_sha256": kern, "n_top_tasks": N, "tasks_seen": len(seen), "nodes": nodes,
           "min_slack": slack, "problems": problems[:50], "files": [os.path.basename(f) for f in files]}
    return verified, rep


def cmd_merge(a):
    verified, rep = merge_results(a.cert, a.files, a.expect_kernel)
    if a.out:
        _write_json_atomic(a.out, rep)
    if verified:
        print("MERGE VERIFIED: all %d top tasks CLOSED exactly once; exact checks PASS; "
              "(A) and (B) hold, hence s_17 >= %s." % (rep["n_top_tasks"], rep["L"]))
        return 0
    print("MERGE NOT VERIFIED: " + "; ".join(rep["problems"][:5]))
    return 1


def cmd_weight(a):
    K, Lint, W0, pts, sha = load(a.cert)
    cx, cy, m = Fraction(a.cx), Fraction(a.cy), Fraction(a.m)
    L = Fraction(Lint, 1 << K)
    pf = [(Fraction(x, 1 << K), Fraction(y, 1 << K), w) for (x, y, w) in pts]
    adm = placement_admissible(cx, cy, m, L)
    wgt = placement_weight(cx, cy, m, pf)
    print("admissible %s, weight %d, W0 %d, weight>=W0 %s" % (adm, wgt, W0, wgt >= W0))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="independent exact weighted-point checker")
    sub = ap.add_subparsers(dest="cmd")
    pi = sub.add_parser("info")
    pi.add_argument("cert")
    pi.add_argument("--grid", type=int, nargs=3, default=None)
    pr = sub.add_parser("run")
    pr.add_argument("cert")
    pr.add_argument("--tasks", type=int, nargs=2, required=True, metavar=("FIRST", "LAST"))
    pr.add_argument("--out", required=True)
    pr.add_argument("--procs", type=int, required=True)
    pr.add_argument("--grid", type=int, nargs=3, default=None)
    pr.add_argument("--node-budget", type=int, default=None)
    pm = sub.add_parser("merge")
    pm.add_argument("cert")
    pm.add_argument("files", nargs="+")
    pm.add_argument("--out", default=None)
    pm.add_argument("--expect-kernel", default=None)
    pw = sub.add_parser("weight")
    pw.add_argument("cert")
    pw.add_argument("cx")
    pw.add_argument("cy")
    pw.add_argument("m")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "info":
            return cmd_info(a)
        if a.cmd == "run":
            return cmd_run(a)
        if a.cmd == "merge":
            return cmd_merge(a)
        if a.cmd == "weight":
            return cmd_weight(a)
        ap.print_help()
        return 2
    except InputError as e:
        print("INVALID INPUT: %s" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
