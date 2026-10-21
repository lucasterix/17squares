#!/usr/bin/env python3
"""audit_mutations.py -- wp147-kernel-audit, items 5 and 6: the auditor's own mutation
tests.  Every mutated certificate / range file / kernel copy is written under mut/ or
kmut/ in this directory; the frozen kernel is run as a subprocess (--procs 1).

A  certificate mutations (a FAIL of the kernel is forced by an exact reason):
   M1 remove one point                       -> (A) fails (asymmetric)
   M2 move one point off its D4 orbit        -> (A) fails (asymmetric)
   M3 raise W0 to w(Pi)+1, Pi an exact light admissible placement -> task of Pi not CLOSED
   M4 enlarge L' (shift all points by d)     -> exact light corner square -> task 0 not CLOSED
   M5 remove the D4 orbit of a heavy point of Pi (w(Pi) drops below W0) -> task of Pi not CLOSED
   M6 E1 control: stretch to L'' = 76604/2^14 > U; the dilated E1 squares (rational slopes)
      give an exact admissible square of weight < W0 -> its task not CLOSED
B  coverage mutations on the 13 shard range files with the kernel's merge
   (C0 positive control; C1 omit a file; C2 truncate a per-task list; C3 over-claim a range;
    C4 one task FAILED; C5 duplicate a file; C6 wrong kernel hash; C7 skip task 1366 with two
    consistent synthetic sub-range files; C8 a node-budget give-up range)
C  invalid CLI options must exit 2; a node budget of 5 must give GAVE_UP (exit 1)
D  kernel-code mutants (copies): K1 no interior test, K2 wrong corner, K3 double counting,
   K4 over-aggressive clip, K5 failure reported as CLOSED.  Each must be caught by one of
   the auditor's checks (own exact decision comparison, or a forced-failure control).
Replay: /opt/homebrew/bin/python3 audit_mutations.py      (writes audit_mutations_out.json)
"""
import copy
import glob
import hashlib
import json
import os
import random
import subprocess
import sys
import time
from decimal import Decimal
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import certtools as C  # noqa: E402
import indep_exact as IE  # noqa: E402

RUN = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(RUN))))
KDIR = os.path.join(RUN, "wp147-kernel")
KPATH = os.path.join(KDIR, "wp_indep.py")
CERT = os.path.join(KDIR, "inputs", "WP_L1176_256.txt")
KSHA = "10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746"
PY = "/opt/homebrew/bin/python3"
MUT = os.path.join(HERE, "mut")
KMUT = os.path.join(HERE, "kmut")
os.makedirs(MUT, exist_ok=True)
os.makedirs(KMUT, exist_ok=True)

RES = {"A": {}, "B": {}, "C": {}, "D": {}}
FAILS = []


def rec(sec, name, ok, info):
    RES[sec][name] = {"ok": bool(ok), "info": info}
    print(("PASS " if ok else "FAIL ") + name + "  " + json.dumps(info, default=str)[:400], flush=True)
    if not ok:
        FAILS.append(name)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def kernel(args, kpath=KPATH):
    p = subprocess.run([PY, kpath] + [str(a) for a in args], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def run_task(certpath, task, tag, kpath=KPATH, extra=()):
    outp = os.path.join(MUT, "%s_task%d.json" % (tag, task))
    if os.path.exists(outp):
        os.remove(outp)
    rc, txt = kernel(["run", certpath, "--tasks", task, task, "--out", outp, "--procs", 1] + list(extra),
                     kpath)
    r = json.load(open(outp)) if os.path.exists(outp) else None
    st = r["per_task"][0][1] if (r and r["per_task"]) else None
    det = r["failure_details"][0]["detail"] if (r and r["failure_details"]) else None
    return rc, txt, r, st, det


def check_witness(det, K, Lint, W0, pts):
    """independently re-check a kernel COUNTEREXAMPLE witness (exact Fractions)."""
    if not det or not det.get("witness"):
        return None
    w = det["witness"]
    cx, cy, m = F(w["cx"]), F(w["cy"]), F(w["m"])
    L = F(Lint, 1 << K)
    pf = [(F(x, 1 << K), F(y, 1 << K), wt) for (x, y, wt) in pts]
    wt = sum(p[2] for p in pf if IE.inside_slope(p[0], p[1], cx, cy, m))
    return {"admissible": IE.contained(cx, cy, m, L) and 0 <= m <= 1, "weight": wt, "lt_W0": wt < W0}


# ------------------------------------------------------------------ A
def part_a():
    K, Lint, W0, pts = C.parse(open(CERT).read())
    light = json.load(open(os.path.join(HERE, "light_placements.json")))["placements"]
    Pi = light[0]
    CX, CY, M = Pi["CX"], Pi["CY"], Pi["M"]
    wPi = C.weight(K, pts, CX, CY, M)
    assert wPi == Pi["weight"] and C.contained(K, Lint, CX, CY, M)
    tPi = C.task_of(K, Lint, CX, CY, M)
    RES["A"]["anchor"] = {"Pi": Pi, "task": tPi}

    # M1
    p1 = os.path.join(MUT, "M1_remove_one.txt")
    C.write(p1, K, Lint, W0, pts[1:])
    rc, txt, r, st, det = run_task(p1, tPi, "M1")
    own = C.exact_checks(K, Lint, W0, pts[1:])
    rec("A", "M1-remove-one-point", rc == 1 and r["status"] == "RANGE_NOT_VERIFIED"
        and r["certificate"]["exact_checks"] == "FAIL" and own, {"rc": rc, "own_errs": own[:2]})
    # M2
    pts2 = list(pts)
    x, y, w = pts2[5]
    pts2[5] = (x + 1, y, w)
    p2 = os.path.join(MUT, "M2_off_orbit.txt")
    C.write(p2, K, Lint, W0, pts2)
    rc, txt, r, st, det = run_task(p2, tPi, "M2")
    own = C.exact_checks(K, Lint, W0, pts2)
    rec("A", "M2-point-off-orbit", rc == 1 and r["status"] == "RANGE_NOT_VERIFIED"
        and r["certificate"]["exact_checks"] == "FAIL" and own, {"rc": rc, "moved": [x, y], "own_errs": own[:2]})
    # M3
    W0b = wPi + 1
    p3 = os.path.join(MUT, "M3_raise_W0.txt")
    C.write(p3, K, Lint, W0b, pts)
    assert not C.exact_checks(K, Lint, W0b, pts)
    rc, txt, r, st, det = run_task(p3, tPi, "M3")
    wit = check_witness(det, K, Lint, W0b, pts)
    rec("A", "M3-raise-W0-to-w(Pi)+1", rc == 1 and st in ("COUNTEREXAMPLE", "FAILED")
        and (wit is None or (wit["admissible"] and wit["lt_W0"])),
        {"W0'": W0b, "task": tPi, "status": st, "rc": rc, "kernel_witness_recheck": wit})
    # M4: shift by d; the axis-parallel corner square [0,1]^2 of the new frame has the weight
    # of the original points with X, Y <= 2^K - d; find the least d making it < W0
    d = None
    for dd in range(0, 1 << K):
        wc = sum(w for (x, y, w) in pts if x <= (1 << K) - dd and y <= (1 << K) - dd)
        if wc < W0:
            d = dd
            break
    pts4 = [(x + d, y + d, w) for (x, y, w) in pts]
    Lint4 = Lint + 2 * d
    p4 = os.path.join(MUT, "M4_enlarge_L.txt")
    C.write(p4, K, Lint4, W0, pts4)
    assert not C.exact_checks(K, Lint4, W0, pts4)
    ONE = 1 << C.SC
    wcorner = C.weight(K, pts4, ONE // 2, ONE // 2, 0)
    assert C.contained(K, Lint4, ONE // 2, ONE // 2, 0) and wcorner < W0
    t4 = C.task_of(K, Lint4, ONE // 2, ONE // 2, 0)
    rc, txt, r, st, det = run_task(p4, t4, "M4")
    wit = check_witness(det, K, Lint4, W0, pts4)
    rec("A", "M4-enlarge-L-by-2d", rc == 1 and st in ("COUNTEREXAMPLE", "FAILED")
        and (wit is None or (wit["admissible"] and wit["lt_W0"])),
        {"d_units_2^-14": d, "L''": str(F(Lint4, 1 << K)), "corner_weight": wcorner, "task": t4,
         "status": st, "kernel_witness_recheck": wit})
    # M5: remove the orbit of a heavy point inside Pi
    inside = []
    sh = C.SC - K
    TT = 1 << C.TM
    rhs = (1 << (2 * C.SC)) * (TT * TT + M * M)
    for (x, y, w) in pts:
        dx, dy = (x << sh) - CX, (y << sh) - CY
        s, t = dx * TT + M * dy, dy * TT - M * dx
        if 4 * s * s <= rhs and 4 * t * t <= rhs:
            inside.append((w, x, y))
    inside.sort(reverse=True)
    chosen = None
    for (w, x, y) in inside:
        orb = C.orbit(x, y, Lint)
        wi = sum(ww for (ww, xx, yy) in inside if (xx, yy) in orb)
        if wPi - wi < W0:
            chosen = (x, y, w, wi, orb)
            break
    x, y, w, wi, orb = chosen
    pts5 = [p for p in pts if (p[0], p[1]) not in orb]
    p5 = os.path.join(MUT, "M5_remove_orbit.txt")
    C.write(p5, K, Lint, W0, pts5)
    assert not C.exact_checks(K, Lint, W0, pts5)
    w5 = C.weight(K, pts5, CX, CY, M)
    assert w5 < W0
    rc, txt, r, st, det = run_task(p5, tPi, "M5")
    wit = check_witness(det, K, Lint, W0, pts5)
    rec("A", "M5-remove-orbit-of-heavy-point", rc == 1 and st in ("COUNTEREXAMPLE", "FAILED")
        and (wit is None or (wit["admissible"] and wit["lt_W0"])),
        {"point": [x, y, w], "orbit_size": len(orb), "w(Pi) after": w5, "task": tPi, "status": st,
         "kernel_witness_recheck": wit})
    # M6: E1 stretch control
    e1 = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    LE = F(Decimal(e1["L"]))
    Lint6 = 76604
    L6 = F(Lint6, 1 << K)
    # E1's recorded side (60-digit decimal of U) is below L''; the forcing used below is the
    # exact light square computed here, not this comparison.
    assert F(46755, 10000) < LE < L6
    dl = (Lint6 - Lint) // 2

    def st_(v):
        return v if 2 * v < Lint else (v + dl if 2 * v == Lint else v + 2 * dl)
    pts6 = [(st_(x), st_(y), w) for (x, y, w) in pts]
    p6 = os.path.join(MUT, "M6_E1_stretch.txt")
    C.write(p6, K, Lint6, W0, pts6)
    assert not C.exact_checks(K, Lint6, W0, pts6)
    lam = L6 / LE
    rows = []
    for sq in e1["squares"]:
        a = (F(Decimal(sq["x"])) * lam, F(Decimal(sq["y"])) * lam)
        co, si = F(Decimal(sq["cos"])), F(Decimal(sq["sin"]))
        m = si / co if abs(si) <= abs(co) else -co / si
        CXi = round(a[0] * ONE)
        CYi = round(a[1] * ONE)
        Mi = round(m * TT)
        adm = C.contained(K, Lint6, CXi, CYi, Mi)
        wt = C.weight(K, pts6, CXi, CYi, Mi)
        rows.append((wt, sq["i"], CXi, CYi, Mi, adm))
    rows.sort()
    tot17 = sum(r_[0] for r_ in rows)
    light6 = [r_ for r_ in rows if r_[5] and r_[0] < W0]
    info = {"L''": str(L6), "all_17_admissible": all(r_[5] for r_ in rows), "sum_17_weights": tot17,
            "total_weight": sum(w for (_, _, w) in pts6), "light_squares": [(r_[1], r_[0]) for r_ in light6]}
    ok6 = bool(light6)
    if light6:
        wt, i, CXi, CYi, Mi, adm = light6[0]
        rx, ry, rm = C.reduce_placement(K, Lint6, CXi, CYi, Mi)
        assert C.weight(K, pts6, rx, ry, rm) == wt and C.contained(K, Lint6, rx, ry, rm)
        t6 = C.task_of(K, Lint6, rx, ry, rm)
        rc, txt, r, st, det = run_task(p6, t6, "M6")
        wit = check_witness(det, K, Lint6, W0, pts6)
        info.update({"square": i, "weight": wt, "reduced": [rx, ry, rm], "task": t6, "status": st,
                     "kernel_witness_recheck": wit})
        ok6 = rc == 1 and st in ("COUNTEREXAMPLE", "FAILED") and (wit is None or (wit["admissible"] and wit["lt_W0"]))
    rec("A", "M6-E1-stretch-above-U", ok6, info)
    return (K, Lint, W0, pts, tPi, p3, p5, p4, t4)


# ------------------------------------------------------------------ B
def part_b():
    files = sorted(glob.glob(os.path.join(RUN, "wp147-shards", "shard-*", "*.json"))
                   + glob.glob(os.path.join(RUN, "wp147-shards", "shard-*", "out", "*.json")))
    files = [f for f in files if json.load(open(f)).get("schema") == "wp_indep-range/1"]
    assert len(files) == 13

    def merge(fs, tag):
        rc, txt = kernel(["merge", CERT] + fs)
        return rc, txt[:200]
    rc, txt = merge(files, "C0")
    rec("B", "C0-positive-13-shard-files-merge", rc == 0 and txt.startswith("MERGE VERIFIED"), {"rc": rc, "out": txt})
    big = [f for f in files if f.endswith("out_0687_1373.json")][0]
    rest = [f for f in files if f != big]
    rc, txt = merge(rest, "C1")
    rec("B", "C1-omit-a-file", rc == 1, {"rc": rc, "out": txt})
    orig = json.load(open(big))

    def dump(obj, name):
        p = os.path.join(MUT, name)
        json.dump(obj, open(p, "w"))
        return p
    o = copy.deepcopy(orig)
    o["per_task"] = [row for row in o["per_task"] if row[0] != 1366]
    rc, txt = merge(rest + [dump(o, "C2_trunc.json")], "C2")
    rec("B", "C2-truncated-per-task-list", rc == 1, {"rc": rc, "out": txt})
    o = copy.deepcopy(orig)
    o["range_inclusive"] = [687, 1374]
    rc, txt = merge(rest + [dump(o, "C3_overclaim.json")], "C3")
    rec("B", "C3-over-claimed-range", rc == 1, {"rc": rc, "out": txt})
    o = copy.deepcopy(orig)
    for row in o["per_task"]:
        if row[0] == 1366:
            row[1] = "FAILED"
    rc, txt = merge(rest + [dump(o, "C4_failed.json")], "C4")
    rec("B", "C4-one-task-FAILED-status-left-VERIFIED", rc == 1, {"rc": rc, "out": txt})
    rc, txt = merge(files + [big], "C5")
    rec("B", "C5-duplicate-file", rc == 1, {"rc": rc, "out": txt})
    o = copy.deepcopy(orig)
    o["kernel"]["sha256"] = "0" * 64
    rc, txt = merge(rest + [dump(o, "C6_hash.json")], "C6")
    rec("B", "C6-wrong-kernel-hash", rc == 1, {"rc": rc, "out": txt})
    # C7: two internally consistent sub-range files that skip task 1366
    parts = []
    for (a, b) in ((687, 1365), (1367, 1373)):
        o = copy.deepcopy(orig)
        o["range_inclusive"] = [a, b]
        o["per_task"] = [row for row in orig["per_task"] if a <= row[0] <= b]
        o["tasks_assigned"] = o["tasks_completed"] = b - a + 1
        o["nodes"] = sum(row[2] for row in o["per_task"])
        parts.append(dump(o, "C7_%d_%d.json" % (a, b)))
    rc, txt = merge(rest + parts, "C7")
    rec("B", "C7-skip-task-1366-consistent-subranges", rc == 1 and "missing" in txt, {"rc": rc, "out": txt})
    # C8: node-budget give-up on task 1366 inside a real run, then merged
    outp = os.path.join(MUT, "C8_budget.json")
    rc1, txt1 = kernel(["run", CERT, "--tasks", 1366, 1366, "--out", outp, "--procs", 1, "--node-budget", 5])
    r = json.load(open(outp))
    rc, txt = merge(rest + parts + [outp], "C8")
    rec("B", "C8-node-budget-give-up-range", rc1 == 1 and r["per_task"][0][1] == "GAVE_UP" and rc == 1,
        {"run_rc": rc1, "task_status": r["per_task"][0][1], "merge_rc": rc, "out": txt})


# ------------------------------------------------------------------ C
def part_c():
    o = os.path.join(MUT, "C_tmp.json")
    cases = [["run", CERT, "--tasks", 0, 0, "--out", o, "--procs", 0],
             ["run", CERT, "--tasks", 0, 0, "--out", o, "--procs", 3],
             ["run", CERT, "--tasks", 5, 3, "--out", o, "--procs", 1],
             ["run", CERT, "--tasks", 0, 3200, "--out", o, "--procs", 1],
             ["run", CERT, "--tasks", -1, 0, "--out", o, "--procs", 1],
             ["run", CERT, "--tasks", 0, 0, "--out", o, "--procs", 1, "--grid", 0, 20, 8],
             ["run", CERT, "--tasks", 0, 0, "--out", o, "--procs", 1, "--grid", 20, -1, 8],
             ["run", CERT, "--tasks", 0, 0, "--out", o, "--procs", 1, "--node-budget", 0],
             ["run", CERT, "--tasks", 0, 0, "--out", os.path.join(HERE, "no_such_dir", "x.json"), "--procs", 1]]
    rcs = []
    for c in cases:
        if os.path.exists(o):
            os.remove(o)
        rc, txt = kernel(c)
        rcs.append((rc, os.path.exists(o)))
    rec("C", "invalid-options-exit-2-and-no-output", all(rc == 2 and not ex for (rc, ex) in rcs), rcs)
    # malformed certificates of our own
    bad = {"float": "14 75264 1e9 0\n", "neg_W0": "0 2 -1 0\n", "zero_L": "0 0 1 0\n",
           "trailing": "0 2 1 1\n1 1 1\n7\n", "K_big": "65 2 1 0\n", "missing": "0 2 1 2\n1 1 1\n"}
    rcs = {}
    for k, txt in bad.items():
        p = os.path.join(MUT, "bad_%s.txt" % k)
        open(p, "w").write(txt)
        if os.path.exists(o):
            os.remove(o)
        rc, _ = kernel(["run", p, "--tasks", 0, 0, "--out", o, "--procs", 1])
        rcs[k] = (rc, os.path.exists(o))
    rec("C", "malformed-certificates-exit-2", all(v == (2, False) for v in rcs.values()), rcs)
    # WP-1 style certificate "1 10 1 0" (L'=5, no points): every task must fail, merge must fail
    p = os.path.join(MUT, "wp1_empty.txt")
    open(p, "w").write("1 10 1 0\n")
    rc, txt, r, st, det = run_task(p, 0, "WP1")
    rec("C", "WP1-empty-certificate-not-verified", rc == 1 and st in ("COUNTEREXAMPLE", "FAILED"),
        {"rc": rc, "status": st})


# ------------------------------------------------------------------ D
def mutant(name, old, new, count=1):
    src = open(KPATH).read()
    assert src.count(old) == count, (name, src.count(old))
    p = os.path.join(KMUT, "wp_indep_%s.py" % name)
    open(p, "w").write(src.replace(old, new))
    return p


def load_module(path, name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def compare_scan(mod, n_boxes=300, seed=5):
    """own exact decision vs a (mutant) scan on the adversarial generators"""
    import audit_membership as AM
    K, Lint, W0, pts = C.parse(open(CERT).read())
    mod.setup(K, Lint, W0, pts, {})
    rng = random.Random(seed)
    unsound = total = 0
    for _ in range(n_boxes):
        mode = rng.choice(["random", "tight", "interior"])
        box = AM.rand_box(rng) if mode == "random" else AM.tight_box(rng)
        if mode == "interior" and box[5] - box[4] < 2:
            box = box[:5] + (min(AM.TT, box[4] + 2 ** 30),)
        for _ in range(10):
            X, Y = AM.interior_point(rng, box) if mode == "interior" else AM.near_boundary_point(rng, box)
            s, und, uw = mod.scan(*box, [(X, Y, 1)])
            total += 1
            if s == 1 and not IE.surely_inside_int(X, Y, box, AM.S, AM.T):
                unsound += 1
    return unsound, total


def part_d(ctx):
    K, Lint, W0, pts, tPi, p3, p5, p4, t4 = ctx
    k1 = mutant("K1_no_interior", "if B4 * P0 > I0 and B4 * P1 < I1 and 4 * (A * A + B * B) > SS2:",
                "if False:")
    u, n = compare_scan(load_module(k1, "k1"))
    rec("D", "K1-no-interior-test-caught-by-own-exact-comparison", u > 0, {"unsound_decisions": u, "of": n})
    k2 = mutant("K2_wrong_corner", "and ok(py - y0, x1 - px)", "and ok(py - y0, x0 - px)")
    u, n = compare_scan(load_module(k2, "k2"))
    rec("D", "K2-wrong-corner-caught-by-own-exact-comparison", u > 0, {"unsound_decisions": u, "of": n})
    k3 = mutant("K3_double_count", "und, tot, d1))", "cand, tot, d1))", count=6)
    got = {}
    for (cp, t, tag) in ((p3, tPi, "M3"), (p5, tPi, "M5")):
        rc, txt, r, st, det = run_task(cp, t, "K3_" + tag, kpath=k3)
        got[tag] = st
    rec("D", "K3-double-counting-caught-by-forced-controls", any(v == "CLOSED" for v in got.values()),
        {"mutant_status_on_forced_failures": got,
         "meaning": "a CLOSED here is a false acceptance of a certificate with an exact counterexample"})
    k4 = mutant("K4_aggressive_clip", "R = r_floor(m0)\n", "R = r_floor(m0) + (1 << (S - 12))\n")
    rc, txt, r, st, det = run_task(p4, t4, "K4_M4", kpath=k4)
    rec("D", "K4-aggressive-clip-caught-by-forced-control", st == "CLOSED",
        {"mutant_status_on_M4": st,
         "meaning": "CLOSED = the mutant clipped away the exact light corner placement"})
    # K5: a failure turned into success -- every task result is reported CLOSED
    # (models the WP-1 class "an unfinished or failed traversal counted as success")
    k5 = mutant("K5_failure_reported_closed", 'return {"task": idx, "status": status, "nodes": nodes,',
                'return {"task": idx, "status": "CLOSED", "nodes": nodes,')
    rc, txt, r, st, det = run_task(p3, tPi, "K5_M3", kpath=k5)
    rec("D", "K5-failure-reported-closed-caught-by-forced-control", st == "CLOSED" and rc == 0,
        {"mutant_status_on_M3": st, "mutant_rc": rc,
         "meaning": "CLOSED/exit 0 = the mutant falsely accepts a task that contains an exact counterexample"})


def main():
    t0 = time.time()
    assert sha(KPATH) == KSHA
    ctx = part_a()
    part_b()
    part_c()
    part_d(ctx)
    RES["verdict"] = "PASS" if not FAILS else "FAIL"
    RES["fails"] = FAILS
    RES["seconds"] = round(time.time() - t0, 1)
    json.dump(RES, open(os.path.join(HERE, "audit_mutations_out.json"), "w"), indent=1, sort_keys=True,
              default=str)
    print("AUDIT-MUTATIONS %s (%d fails, %.0fs)" % (RES["verdict"], len(FAILS), time.time() - t0))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
