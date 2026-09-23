#!/usr/bin/env python3
"""Validation suite for wp_indep.py (Team A run 20260923-02, worker wp147-kernel).

Every PASS/FAIL below is decided by exact rational/integer arithmetic.  The random
module only GENERATES test data (fixed seed); it never decides anything.

Sections
  V1  membership primitive on degenerate centre boxes vs exact brute force
  V2  scan() on general boxes vs exact brute force (slope form and rotation-matrix form)
  V3  wall clip r_floor vs exact Pythagorean placements
  V4  tiny certificates with known answers (CLI, full task lists, merge)
  V5  negative controls on the real certificate (mathematically forced failures)
  V6  coverage controls and invalid options (never an acceptance)
  V7  random exact placements of the real certificate (sampling sanity, not a proof)
  V8  mutation tests: deliberately broken kernels must be caught
Usage: python3 tests/validate.py [--quick]   (from the wp147-kernel directory)
"""
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.path.dirname(HERE)
sys.path.insert(0, KDIR)
import wp_indep as W  # noqa: E402

PY = sys.executable
KERNEL = os.path.join(KDIR, "wp_indep.py")
REAL = os.path.join(KDIR, "inputs", "WP_L1176_256.txt")
CTRL = os.path.join(KDIR, "controls")
OUT = os.path.join(KDIR, "out")
QUICK = "--quick" in sys.argv

RESULTS = []


def check(name, cond, info=""):
    RESULTS.append((name, bool(cond)))
    print("%s %s %s" % ("PASS" if cond else "FAIL", name, info), flush=True)


def cli(*args, timeout=3000):
    r = subprocess.run([PY, KERNEL] + [str(a) for a in args], capture_output=True, text=True,
                       timeout=timeout)
    return r.returncode, r.stdout + r.stderr


def write_cert(name, K, Lint, W0, pts):
    path = os.path.join(CTRL, name)
    with open(path, "w") as f:
        f.write("%d %d %d %d\n" % (K, Lint, W0, len(pts)))
        for (x, y, w) in pts:
            f.write("%d %d %d\n" % (x, y, w))
    return path


# ----------------------------------------------------------------------------
# independent exact membership formulas (written here, not taken from the kernel)
# ----------------------------------------------------------------------------

def inside_slope(px, py, cx, cy, m):
    """p in closed unit square with centre c, angle arctan(m) (definition, squared)."""
    dx, dy = px - cx, py - cy
    n2 = 1 + m * m
    return 4 * (dx + m * dy) ** 2 <= n2 and 4 * (dy - m * dx) ** 2 <= n2


def inside_rot(px, py, cx, cy, co, si):
    """p in closed unit square with centre c, rotation (co, si) rational, co^2+si^2=1."""
    dx, dy = px - cx, py - cy
    u = dx * co + dy * si
    v = -dx * si + dy * co
    return -F(1, 2) <= u <= F(1, 2) and -F(1, 2) <= v <= F(1, 2)


def pyth_from_k(k):
    """rational rotation with tan(theta/2) = k: returns (cos, sin, slope)."""
    co = (1 - k * k) / (1 + k * k)
    si = 2 * k / (1 + k * k)
    return co, si, si / co


def pyth_in(m0, m1, rng, tries=40):
    """a rational rotation whose slope lies in [m0, m1] (Fractions), or None."""
    import math
    k0 = float(m0) / (1 + math.sqrt(1 + float(m0) ** 2))
    k1 = float(m1) / (1 + math.sqrt(1 + float(m1) ** 2))
    for _ in range(tries):
        kf = k0 + (k1 - k0) * rng.random()
        k = F(round(kf * 2 ** 24), 2 ** 24)
        if k < 0:
            continue
        co, si, m = pyth_from_k(k)
        if m0 <= m <= m1:
            return co, si, m
    return None


def phi_candidates(a, b, m0, m1):
    """rational m in [m0,m1] where a + m b - sqrt(1+m^2)/2 is (nearly) maximal:
    endpoints and rational brackets of the stationary point m* = 2b/sqrt(1-4b^2)."""
    c = [m0, m1]
    if 0 < b < F(1, 2):
        # bracket m* by bisection on the exact sign of g(m) = 4 b^2 (1+m^2) - m^2
        lo, hi = F(0), F(10 ** 6)
        for _ in range(70):
            mid = (lo + hi) / 2
            if 4 * b * b * (1 + mid * mid) - mid * mid > 0:
                lo = mid
            else:
                hi = mid
        for mm in (lo, hi):
            if m0 <= mm <= m1:
                c.append(mm)
    return c


def violates(a, b, m):
    """exact: a + m b > sqrt(1+m^2)/2 ?"""
    s = a + m * b
    return s > 0 and 4 * s * s > 1 + m * m


# ----------------------------------------------------------------------------
# V1 / V2: membership primitive and scan
# ----------------------------------------------------------------------------

def v1_v2(mod, rng, n1, n2, tag="", expect_sound=True):
    """Runs V1 and V2 against module `mod`; returns (unsound_count, stats)."""
    K, Lint, W0 = 14, 75264, 10 ** 9
    mod.setup(K, Lint, W0, [], {})
    S, T = mod._G["S"], mod._G["T"]
    unsound = 0
    sharp_miss = 0
    nsure = 0
    # V1: degenerate centre box, single point; exact max over m of each constraint
    for it in range(n1):
        cx = F(rng.randrange(2 ** 20, 2 ** 22), 2 ** 21)
        cy = F(rng.randrange(2 ** 20, 2 ** 22), 2 ** 21)
        dx = F(rng.randrange(-2 ** 20, 2 ** 20), 2 ** 20) * F(3, 4)
        dy = F(rng.randrange(-2 ** 20, 2 ** 20), 2 ** 20) * F(3, 4)
        e0 = rng.randrange(0, 2 ** 16)
        e1 = rng.randrange(e0, 2 ** 16 + 1)
        m0, m1 = F(e0, 2 ** 16), F(e1, 2 ** 16)
        X = int(cx * 2 ** S)
        Y = int(cy * 2 ** S)
        px, py = cx + dx, cy + dy
        PX, PY = int(px * 2 ** S), int(py * 2 ** S)
        M0, M1 = int(m0 * 2 ** T), int(m1 * 2 ** T)
        sure, und, uw = mod.scan(X, X, Y, Y, M0, M1, [(PX, PY, 1)])
        # constraints (a, b) at the fixed centre, for p - c = (dx, dy)
        cons = [(dx, dy), (-dx, -dy), (dy, -dx), (-dy, dx)]
        worst = False
        for (a, b) in cons:
            for m in phi_candidates(a, b, m0, m1):
                if violates(a, b, m):
                    worst = True
        if sure == 1:
            nsure += 1
            if worst:
                unsound += 1
        else:
            if not worst:
                sharp_miss += 1
    # V2: general boxes, many points; brute force at corner/interior placements
    for it in range(n2):
        wx = F(1, 2 ** rng.randrange(3, 13))
        wy = F(1, 2 ** rng.randrange(3, 13))
        wm = F(1, 2 ** rng.randrange(1, 13))
        x0 = F(rng.randrange(2 ** 12, 2 ** 13), 2 ** 13)
        y0 = F(rng.randrange(2 ** 12, 2 ** 13), 2 ** 13)
        m0 = F(rng.randrange(0, 2 ** 12), 2 ** 12) * (1 - wm)
        x1, y1, m1 = x0 + wx, y0 + wy, m0 + wm
        pts = []
        for _ in range(12):
            px = x0 + wx / 2 + F(rng.randrange(-2 ** 16, 2 ** 16), 2 ** 16) * F(3, 4)
            py = y0 + wy / 2 + F(rng.randrange(-2 ** 16, 2 ** 16), 2 ** 16) * F(3, 4)
            pts.append((px, py))
        box = [int(v * 2 ** S) for v in (x0, x1, y0, y1)] + [int(m0 * 2 ** T), int(m1 * 2 ** T)]
        # placements to test: 8 corners (slope form), 6 Pythagorean placements (rotation form)
        places = []
        for cx in (x0, x1, (x0 + x1) / 2):
            for cy in (y0, y1, (y0 + y1) / 2):
                for m in (m0, m1):
                    places.append(("slope", cx, cy, m))
        for _ in range(6):
            pr = pyth_in(m0, m1, rng)
            if pr:
                cx = x0 + wx * F(rng.randrange(0, 1025), 1024)
                cy = y0 + wy * F(rng.randrange(0, 1025), 1024)
                places.append(("rot", cx, cy, pr))
        for (px, py) in pts:
            PX, PY = int(px * 2 ** S), int(py * 2 ** S)
            sure, und, uw = mod.scan(box[0], box[1], box[2], box[3], box[4], box[5], [(PX, PY, 1)])
            dropped = (sure == 0 and not und)
            for pl in places:
                if pl[0] == "slope":
                    ins = inside_slope(px, py, pl[1], pl[2], pl[3])
                else:
                    co, si, m = pl[3]
                    ins = inside_rot(px, py, pl[1], pl[2], co, si)
                if sure == 1 and not ins:
                    unsound += 1
                if dropped and ins:
                    unsound += 1
            if sure == 1:
                nsure += 1
    return unsound, {"sure": nsure, "sharpness_misses_V1": sharp_miss}


def targeted_interior_case(mod):
    """p - c = (81/200, 3/10): inside at slopes 0 and 1, outside at slope 3/4 (cos 4/5, sin 3/5)."""
    K, Lint, W0 = 14, 75264, 10 ** 9
    mod.setup(K, Lint, W0, [], {})
    S, T = mod._G["S"], mod._G["T"]
    cx, cy = F(1), F(1)
    px, py = cx + F(81, 200), cy + F(3, 10)
    assert not inside_rot(px, py, cx, cy, F(4, 5), F(3, 5))
    assert inside_slope(px, py, cx, cy, F(0)) and inside_slope(px, py, cx, cy, F(1))
    X, Y = 1 << S, 1 << S
    PX, PY = int(px * 2 ** S), int(py * 2 ** S)
    sure, und, uw = mod.scan(X, X, Y, Y, 0, 1 << T, [(PX, PY, 1)])
    return sure  # correct kernel: 0 (not surely inside)


# ----------------------------------------------------------------------------
# V3: clip
# ----------------------------------------------------------------------------

def v3(rng, n):
    K, Lint, W0 = 14, 75264, 10 ** 9
    W.setup(K, Lint, W0, [], {})
    S, T = W._G["S"], W._G["T"]
    bad = 0
    tight = 0
    for _ in range(n):
        k = F(rng.randrange(0, 2 ** 20), 2 ** 20) * F(41421, 100000)
        co, si, m = pyth_from_k(k)
        if m > 1:
            continue
        r = (co + si) / 2                      # exact half-extent of the rotated square
        e0 = rng.randrange(0, 2 ** 16)
        M0 = min(int(m * 2 ** T), (e0 * 2 ** T) // 2 ** 16)   # any M0 <= 2^T m
        R = W.r_floor(M0)
        if F(R, 2 ** S) > r:
            bad += 1
        # sharpness of the floor at M0 = floor(2^T m): within 2^-S + slope resolution
        R2 = W.r_floor(int(m * 2 ** T))
        if r - F(R2, 2 ** S) > F(1, 2 ** (T - 2)):
            tight += 1
    return bad, tight


# ----------------------------------------------------------------------------
# V8 helpers: mutated kernels
# ----------------------------------------------------------------------------

def mutated(tmpdir, name, old, new):
    src = open(KERNEL).read()
    assert src.count(old) >= 1, (name, old)
    path = os.path.join(tmpdir, name + ".py")
    with open(path, "w") as f:
        f.write(src.replace(old, new, 1))
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    t0 = time.time()
    os.makedirs(CTRL, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    rng = random.Random(20260923)
    print("kernel sha256", W.kernel_sha256())

    # ---------------- V1 / V2 ----------------
    n1, n2 = (400, 60) if QUICK else (3000, 400)
    uns, st = v1_v2(W, rng, n1, n2)
    check("V1V2-sure-in-soundness", uns == 0,
          "(%d sure-in decisions checked; unsound=%d; V1 sharpness misses=%d of %d)" % (
              st["sure"], uns, st["sharpness_misses_V1"], n1))
    check("V1-sharpness", st["sharpness_misses_V1"] == 0,
          "(every non-sure point in V1 has an exact violating slope)")
    check("V1-targeted-interior-maximum", targeted_interior_case(W) == 0,
          "(p-c=(81/200,3/10) is outside at slope 3/4; kernel must not call it sure-in)")

    # ---------------- V3 ----------------
    bad, tight = v3(rng, 2000 if not QUICK else 300)
    check("V3-clip-never-exceeds-r(m)", bad == 0, "(bad=%d)" % bad)
    check("V3-clip-sharp", tight == 0, "(loose=%d)" % tight)

    # ---------------- V4 tiny certificates ----------------
    K = 1
    # P1: L'=1, point at the centre
    p1 = write_cert("P1_L1_centre.txt", 1, 2, 1, [(1, 1, 1)])
    rc, out = cli("run", p1, "--tasks", 0, 3199, "--out", os.path.join(OUT, "P1.json"), "--procs", 1)
    check("V4-P1-positive-L1-centre", rc == 0 and "RANGE_VERIFIED" in out, out.strip()[:160])
    rc, out = cli("merge", p1, os.path.join(OUT, "P1.json"))
    check("V4-P1-merge", rc == 0 and "MERGE VERIFIED" in out, out.strip()[:120])
    # P2: L'=2, 3x3 grid {1/2,1,3/2}^2 (covering radius sqrt2/4 < 1/2)
    g = [(x, y, 1) for x in (1, 2, 3) for y in (1, 2, 3)]
    p2 = write_cert("P2_L2_grid3.txt", 1, 4, 1, g)
    rc, out = cli("run", p2, "--tasks", 0, 3199, "--out", os.path.join(OUT, "P2.json"), "--procs", 2)
    check("V4-P2-positive-L2-grid (procs 2)", rc == 0 and "RANGE_VERIFIED" in out, out.strip()[:160])
    # P3: L'=2, centre point (1,1): TRUE statement with a tangency at theta=0; the checker may
    # fail to close it (incomplete) but must never report a counterexample.
    p3 = write_cert("P3_L2_centre_tangent.txt", 1, 4, 1, [(2, 2, 1)])
    rc, out = cli("run", p3, "--tasks", 0, 0, "--out", os.path.join(OUT, "P3.json"), "--procs", 1)
    r3 = json.load(open(os.path.join(OUT, "P3.json")))
    sts = set(t[1] for t in r3["per_task"])
    check("V4-P3-true-but-tangent: no false counterexample", "COUNTEREXAMPLE" not in sts,
          "(statuses %s, rc %d)" % (sorted(sts), rc))
    # N1: L'=2, four points (1/2,1/2)... ; the 45-degree square at (1,1) misses all of them
    n1c = write_cert("N1_L2_four.txt", 1, 4, 1, [(1, 1, 1), (3, 1, 1), (1, 3, 1), (3, 3, 1)])
    rc, out = cli("run", n1c, "--tasks", 0, 3199, "--out", os.path.join(OUT, "N1.json"), "--procs", 2)
    rn = json.load(open(os.path.join(OUT, "N1.json")))
    wits = [d for d in rn["failure_details"] if d["status"] == "COUNTEREXAMPLE"]
    okw = False
    if wits:
        wt = wits[0]["detail"]["witness"]
        cx, cy, m = F(wt["cx"]), F(wt["cy"]), F(wt["m"])
        pts = [(F(1, 2), F(1, 2)), (F(3, 2), F(1, 2)), (F(1, 2), F(3, 2)), (F(3, 2), F(3, 2))]
        wgt = sum(1 for (px, py) in pts if inside_slope(px, py, cx, cy, m))
        L = F(2)
        adm = all(v >= 0 and 4 * v * v * (1 + m * m) >= (1 + m) ** 2 for v in (cx, cy, L - cx, L - cy))
        okw = adm and wgt < 1 and 0 <= m <= 1
    check("V4-N1-negative-four-points", rc == 1 and "RANGE_NOT_VERIFIED" in out and okw,
          "(%s; certified witness re-checked independently: %s)" % (out.strip()[:100], okw))
    rc, out = cli("merge", n1c, os.path.join(OUT, "N1.json"))
    check("V4-N1-merge-rejects", rc == 1 and "NOT VERIFIED" in out)
    # N2: the WP-1 certificate "1 10 1 0" (L'=5, no points) with the default options
    n2c = os.path.join(CTRL, "N2_wp1_empty.txt")
    open(n2c, "w").write("1 10 1 0\n")
    rc, out = cli("run", n2c, "--tasks", 0, 3199, "--out", os.path.join(OUT, "N2.json"), "--procs", 1)
    rn = json.load(open(os.path.join(OUT, "N2.json")))
    check("V4-N2-WP1-empty-certificate", rc == 1 and rn["tasks_completed"] < 3200
          and any(d["status"] == "COUNTEREXAMPLE" for d in rn["failure_details"]), out.strip()[:120])

    # ---------------- V6 coverage controls and invalid options ----------------
    rc, _ = cli("run", p2, "--tasks", 0, 1599, "--out", os.path.join(OUT, "P2a.json"), "--procs", 1)
    rc2, _ = cli("run", p2, "--tasks", 1601, 3199, "--out", os.path.join(OUT, "P2c.json"), "--procs", 1)
    rc3, _ = cli("run", p2, "--tasks", 1600, 1600, "--out", os.path.join(OUT, "P2b.json"), "--procs", 1)
    check("V6-ranges-run", rc == 0 and rc2 == 0 and rc3 == 0)
    rc, out = cli("merge", p2, os.path.join(OUT, "P2a.json"), os.path.join(OUT, "P2c.json"))
    check("V6-skipped-task-rejected", rc == 1 and "missing" in out, out.strip()[:120])
    rc, out = cli("merge", p2, os.path.join(OUT, "P2a.json"), os.path.join(OUT, "P2b.json"),
                  os.path.join(OUT, "P2c.json"))
    check("V6-three-ranges-merge-verified", rc == 0 and "MERGE VERIFIED" in out, out.strip()[:120])
    rc, out = cli("merge", p2, os.path.join(OUT, "P2.json"), os.path.join(OUT, "P2b.json"))
    check("V6-overlap-rejected", rc == 1 and "appears in" in out, out.strip()[:120])
    # truncated range file: last per-task entry removed
    r = json.load(open(os.path.join(OUT, "P2a.json")))
    r["per_task"] = r["per_task"][:-1]
    json.dump(r, open(os.path.join(OUT, "P2a_trunc.json"), "w"))
    rc, out = cli("merge", p2, os.path.join(OUT, "P2a_trunc.json"), os.path.join(OUT, "P2b.json"),
                  os.path.join(OUT, "P2c.json"))
    check("V6-truncated-range-rejected", rc == 1, out.strip()[:120])
    # range file claiming a larger range than it contains
    r = json.load(open(os.path.join(OUT, "P2b.json")))
    r["range_inclusive"] = [1600, 1601]
    json.dump(r, open(os.path.join(OUT, "P2b_claim.json"), "w"))
    rc, out = cli("merge", p2, os.path.join(OUT, "P2a.json"), os.path.join(OUT, "P2b_claim.json"),
                  os.path.join(OUT, "P2c.json"))
    check("V6-overclaimed-range-rejected", rc == 1, out.strip()[:120])
    # kernel hash mismatch and certificate mismatch
    r = json.load(open(os.path.join(OUT, "P2b.json")))
    r["kernel"]["sha256"] = "0" * 64
    json.dump(r, open(os.path.join(OUT, "P2b_kern.json"), "w"))
    rc, out = cli("merge", p2, os.path.join(OUT, "P2a.json"), os.path.join(OUT, "P2b_kern.json"),
                  os.path.join(OUT, "P2c.json"))
    check("V6-kernel-hash-mismatch-rejected", rc == 1 and "kernel hash" in out)
    rc, out = cli("merge", p1, os.path.join(OUT, "P2a.json"), os.path.join(OUT, "P2b.json"),
                  os.path.join(OUT, "P2c.json"))
    check("V6-certificate-mismatch-rejected", rc == 1 and "certificate hash" in out)
    # give-up by node budget (a parameter): the task is not CLOSED and the merge refuses
    rc, out = cli("run", REAL, "--tasks", 1848, 1848, "--out", os.path.join(OUT, "budget.json"),
                  "--procs", 1, "--node-budget", 5)
    rb = json.load(open(os.path.join(OUT, "budget.json")))
    check("V6-node-budget-give-up", rc == 1 and rb["per_task"][0][1] == "GAVE_UP", out.strip()[:120])
    # mixed parameters in a merge
    rc, out = cli("merge", REAL, os.path.join(OUT, "budget.json"), os.path.join(OUT, "P2b.json"))
    check("V6-mixed-inputs-rejected", rc == 1)
    # interrupted run leaves no result file
    ip = os.path.join(OUT, "interrupted.json")
    if os.path.exists(ip):
        os.remove(ip)
    pr = subprocess.Popen([PY, KERNEL, "run", REAL, "--tasks", "1840", "1860", "--out", ip, "--procs", "1"],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(3)
    pr.kill()
    pr.wait()
    check("V6-interrupted-run-writes-nothing", not os.path.exists(ip))
    # invalid options and malformed certificates: exit code 2 (or 1 for exact-check failures)
    bad_opts = [
        ["--procs", 0], ["--procs", 3], ["--procs", -1],
        ["--tasks", 5, 3], ["--tasks", -1, 0], ["--tasks", 0, 3200],
        ["--grid", 0, 1, 1], ["--grid", -1, 4, 4], ["--grid", 4, 4, 0],
        ["--node-budget", 0], ["--node-budget", -5],
    ]
    allbad = True
    for extra in bad_opts:
        args = ["run", p2, "--tasks", 0, 0, "--out", os.path.join(OUT, "bad.json"), "--procs", 1]
        # later duplicates override earlier ones in argparse
        rc, out = cli(*(args + extra))
        if rc != 2:
            allbad = False
            print("   unexpected rc", rc, extra, out[:100])
    check("V6-invalid-options-rejected (11 cases, exit 2)", allbad)
    malformed = {
        "trailing": "1 10 1 0 5\n", "nonint": "1 10 x 0\n", "W0zero": "1 10 0 0\n",
        "Lzero": "1 0 1 0\n", "short": "1 10 1 1 3 3\n", "float": "1 10 1 1 1.5 2 1\n",
        "negK": "-1 10 1 0\n",
    }
    allrej = True
    for nm, txt in malformed.items():
        pth = os.path.join(CTRL, "bad_%s.txt" % nm)
        open(pth, "w").write(txt)
        rc, out = cli("run", pth, "--tasks", 0, 0, "--out", os.path.join(OUT, "bad.json"), "--procs", 1)
        if rc != 2:
            allrej = False
            print("   unexpected rc", rc, nm, out[:100])
    check("V6-malformed-certificates-rejected (7 cases, exit 2)", allrej)
    semantic = {
        "outside": (1, 4, 1, [(5, 5, 1)]),
        "duplicate": (1, 4, 1, [(2, 2, 1), (2, 2, 1)]),
        "zeroweight": (1, 4, 1, [(2, 2, 0)]),
        "asym": (1, 4, 1, [(1, 1, 1)]),
        "total17": (1, 4, 1, [(2, 2, 17)]),
        "Lbelow1": (2, 3, 1, [(1, 1, 1), (2, 1, 1), (1, 2, 1), (2, 2, 1)]),
    }
    allsem = True
    for nm, (k, li, w0, pts) in semantic.items():
        pth = write_cert("sem_%s.txt" % nm, k, li, w0, pts)
        rc, out = cli("run", pth, "--tasks", 0, 0, "--out", os.path.join(OUT, "sem.json"), "--procs", 1)
        rs = json.load(open(os.path.join(OUT, "sem.json")))
        if rc != 1 or rs["certificate"]["exact_checks"] != "FAIL" or rs["status"] != "RANGE_NOT_VERIFIED":
            allsem = False
            print("   unexpected", nm, rc, out[:100])
    check("V6-exact-check-failures-rejected (6 cases, exit 1)", allsem)

    # ---------------- V7 / V5 real certificate ----------------
    K, Lint, W0, rpts, sha = W.load(REAL)
    check("V5-real-certificate-sha256",
          sha == "b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f")
    L = F(Lint, 2 ** K)
    fpts = [(F(x, 2 ** K), F(y, 2 ** K), w) for (x, y, w) in rpts]

    def weight_rot(cx, cy, co, si):
        return sum(w for (px, py, w) in fpts if inside_rot(px, py, cx, cy, co, si))

    def weight_slope(cx, cy, m):
        return sum(w for (px, py, w) in fpts if inside_slope(px, py, cx, cy, m))

    # V7: random admissible placements anywhere (full parameter space, any sign of angle)
    nsamp = 60 if QUICK else 400
    minw = None
    lows = []
    agree = True
    for _ in range(nsamp):
        k = F(rng.randrange(-2 ** 20, 2 ** 20), 2 ** 20)        # tan(theta/2) in (-1,1): theta in (-pi/2, pi/2)
        co, si, m = pyth_from_k(k)
        ext = (abs(co) + abs(si)) / 2
        cx = ext + (L - 2 * ext) * F(rng.randrange(0, 2 ** 16 + 1), 2 ** 16)
        cy = ext + (L - 2 * ext) * F(rng.randrange(0, 2 ** 16 + 1), 2 ** 16)
        wr = weight_rot(cx, cy, co, si)
        if 0 <= m <= 1:
            if W.placement_weight(cx, cy, m, fpts) != wr:
                agree = False
        if minw is None or wr < minw:
            minw = wr
    check("V7-random-full-space-placements-weight>=W0", minw >= W0,
          "(%d exact placements, min weight/W0 = %.6f; sampling sanity only)" % (nsamp, minw / W0))
    check("V7-kernel-placement_weight-agrees-with-rotation-form", agree)

    # tight placements inside the fundamental domain (slope form, dyadic coordinates)
    W.setup(K, Lint, W0, rpts, {})
    S, T = W._G["S"], W._G["T"]
    cand = []
    for _ in range(150 if QUICK else 1200):
        M = rng.randrange(0, 2 ** 12 + 1)
        m = F(M, 2 ** 12)
        rr = F(W.r_floor(M * 2 ** (T - 12)) + 1, 2 ** S)          # >= r(m)
        cx = rr + (L / 2 - rr) * F(rng.randrange(0, 2 ** 10 + 1), 2 ** 10)
        cy = rr + (L / 2 - rr) * F(rng.randrange(0, 2 ** 10 + 1), 2 ** 10)
        cx = F(int(cx * 2 ** 30) + 1, 2 ** 30)
        cy = F(int(cy * 2 ** 30) + 1, 2 ** 30)
        if cx > L / 2 or cy > L / 2:
            continue
        wt = weight_slope(cx, cy, m)
        inn = [(w, px, py) for (px, py, w) in fpts if inside_slope(px, py, cx, cy, m)]
        heavy = max(inn)[0]
        cand.append((wt - heavy, wt, cx, cy, m, max(inn)))
    cand.sort(key=lambda t: t[0])
    best_rm = cand[0]
    lightest = min(cand, key=lambda t: t[1])

    def tasks_containing(cx, cy, m):
        X, Y, M = cx * 2 ** S, cy * 2 ** S, m * 2 ** T
        res = []
        for i in range(W.n_top_tasks({})):
            b = W.top_box(i)
            if b[0] <= X <= b[1] and b[2] <= Y <= b[3] and b[4] <= M <= b[5]:
                res.append(i)
        return res

    # V5a: a single removed point breaks the D4 invariance -> exact checks fail
    rp = [t for t in rpts if not (t[0] == rpts[0][0] and t[1] == rpts[0][1])]
    c5a = write_cert("R1_one_point_removed.txt", K, Lint, W0, rp)
    rc, out = cli("run", c5a, "--tasks", 0, 0, "--out", os.path.join(OUT, "R1.json"), "--procs", 1)
    check("V5a-one-point-removed-rejected-by-exact-checks", rc == 1 and "exact checks (A) FAILED" in out)

    # V5b: remove the whole D4 orbit of the heaviest point of a tight placement Pi
    gap, wt, cx, cy, m, (hw, hx, hy) = best_rm
    HX, HY = int(hx * 2 ** K), int(hy * 2 ** K)
    orbit = {(HX, HY), (Lint - HX, HY), (HX, Lint - HY), (Lint - HX, Lint - HY),
             (HY, HX), (Lint - HY, HX), (HY, Lint - HX), (Lint - HY, Lint - HX)}
    rp = [t for t in rpts if (t[0], t[1]) not in orbit]
    removed_in = sum(w for (x, y, w) in rpts if (x, y) in orbit
                     and inside_slope(F(x, 2 ** K), F(y, 2 ** K), cx, cy, m))
    new_w = wt - removed_in
    forced = new_w < W0 and W.placement_admissible(cx, cy, m, L)
    c5b = write_cert("R2_orbit_removed.txt", K, Lint, W0, rp)
    tl = tasks_containing(cx, cy, m)
    rc, out = cli("run", c5b, "--tasks", tl[0], tl[0], "--out", os.path.join(OUT, "R2.json"), "--procs", 1)
    r2 = json.load(open(os.path.join(OUT, "R2.json")))
    check("V5b-orbit-removed-forced-failure", forced and rc == 1 and r2["per_task"][0][1] != "CLOSED",
          "(Pi=(%s,%s,m=%s) weight %d -> %d < W0 after removing orbit of w=%d; task %d status %s)" % (
              cx, cy, m, wt, new_w, hw, tl[0], r2["per_task"][0][1]))

    # V5c: threshold too high: W0' = weight(lightest sampled placement) + 1
    lw = lightest[1]
    c5c = write_cert("R3_threshold_high.txt", K, Lint, lw + 1, rpts)
    lcx, lcy, lm = lightest[2], lightest[3], lightest[4]
    tl = tasks_containing(lcx, lcy, lm)
    rc, out = cli("run", c5c, "--tasks", tl[0], tl[0], "--out", os.path.join(OUT, "R3.json"), "--procs", 1)
    r3 = json.load(open(os.path.join(OUT, "R3.json")))
    check("V5c-threshold-too-high-forced-failure",
          W.placement_admissible(lcx, lcy, lm, L) and rc == 1 and r3["per_task"][0][1] != "CLOSED",
          "(W0'=%d, placement weight %d, task %d status %s)" % (lw + 1, lw, tl[0], r3["per_task"][0][1]))

    # V5d: L' too large by 2 (points shifted by 1): corner square [0,1]^2 is empty
    sh = 2 ** K
    c5d = write_cert("R4_L_plus_2.txt", K, Lint + 2 * sh, W0, [(x + sh, y + sh, w) for (x, y, w) in rpts])
    rc, out = cli("run", c5d, "--tasks", 0, 0, "--out", os.path.join(OUT, "R4.json"), "--procs", 1)
    r4 = json.load(open(os.path.join(OUT, "R4.json")))
    check("V5d-L-too-large-by-2-counterexample", rc == 1 and r4["per_task"][0][1] == "COUNTEREXAMPLE",
          out.strip()[:120])
    # V5e (E1 control) is run separately over ALL tasks: see run_e1_control in KERNEL.txt.

    # ---------------- V8 mutation tests ----------------
    tmp = tempfile.mkdtemp(prefix="wpmut-")
    try:
        mA = mutated(tmp, "mut_no_interior", "if B4 * P0 > I0 and B4 * P1 < I1 and 4 * (A * A + B * B) > SS2:",
                     "if False:")
        check("V8-mutant-without-interior-test-caught", targeted_interior_case(mA) == 1,
              "(mutant calls the slope-3/4 violator sure-in; the targeted exact test catches it)")
        mB = mutated(tmp, "mut_wrong_corner", "and ok(py - y0, x1 - px)", "and ok(py - y0, x0 - px)")
        u, _ = v1_v2(mB, random.Random(5), 50, 150)
        check("V8-mutant-wrong-corner-caught", u > 0, "(unsound decisions found: %d)" % u)
        mC = mutated(tmp, "mut_drop_child", "            stack.append((h, x1, y0, y1, m0, m1, und, tot, d1))\n", "")
        mC.setup(K, Lint, W0, rpts, {})
        rr = mC.run_task(1848)
        check("V8-mutant-dropping-a-child-caught-by-accounting", rr["status"] == "ACCOUNTING_ERROR",
              "(status %s)" % rr["status"])
        mD = mutated(tmp, "mut_count_undecided", "            und.append(pt)\n            uw += w\n",
                     "            sure += w\n")
        mD.setup(1, 4, 1, [(1, 1, 1), (3, 1, 1), (1, 3, 1), (3, 3, 1)], {})
        closed_all = all(mD.run_task(i)["status"] == "CLOSED" for i in range(0, 3200, 7))
        W.setup(1, 4, 1, [(1, 1, 1), (3, 1, 1), (1, 3, 1), (3, 3, 1)], {})
        some_fail = any(W.run_task(i)["status"] != "CLOSED" for i in range(3200))
        check("V8-mutant-overcounting-detected-by-known-negative", closed_all and some_fail,
              "(mutant closes the sampled tasks of N1; the true kernel fails N1)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    npass = sum(1 for _, ok in RESULTS if ok)
    nfail = len(RESULTS) - npass
    print("VALIDATION SUMMARY: %d PASS, %d FAIL, %.0fs%s" % (npass, nfail, time.time() - t0,
                                                              " (quick)" if QUICK else ""))
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
