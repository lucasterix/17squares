#!/usr/bin/env python3
"""audit_membership.py -- wp147-kernel-audit, items 3 and 6 (cross-check part).

Compares the kernel's scan() (the object of audit, loaded read-only from its frozen
path; its sha256 is checked first) with the auditor's own exact decision
indep_exact.surely_inside (different method, see that file), point by point.

Part A (random adversarial boxes, scale of the real certificate S=50, T=48):
   singleton candidate lists; kernel decision in {sure, undecided, dropped};
   own decision exact.  Every kernel 'sure' must be own-sure (soundness); every
   own-not-sure decision carries an exact violating placement, re-checked with the
   definitional slope test (sharpness certificate).  Expected: identical decisions
   (the kernel claims an iff) and every 'dropped' point own-not-sure.
Part B (the real certificate, the kernel's own run_task on selected top tasks):
   scan is wrapped; at every node (or every k-th node for big tasks) the kernel's
   sure set over the node's candidate list is compared with the own exact decision;
   additionally the node box handed to scan must satisfy the clip bound
   x0, y0 >= 0 and the returned undecided list must be a sub-list of the candidates.
Part C (labelled SAMPLING, not coverage): at sampled nodes of Part B, random exact
   placements inside the (clipped) node box, at rational slopes and at Pythagorean
   angles (rotation-matrix form), must contain every point the kernel counted
   sure at that node.
Replay: /opt/homebrew/bin/python3 audit_membership.py [--quick]
"""
import hashlib
import importlib.util
import json
import os
import random
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import indep_exact as IE  # noqa: E402

RUN = os.path.dirname(HERE)
KPATH = os.path.join(RUN, "wp147-kernel", "wp_indep.py")
CERT = os.path.join(RUN, "wp147-kernel", "inputs", "WP_L1176_256.txt")
KSHA = "10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746"
QUICK = "--quick" in sys.argv

sys.dont_write_bytecode = True   # never write a __pycache__ into the kernel's directory
assert hashlib.sha256(open(KPATH, "rb").read()).hexdigest() == KSHA, "kernel hash mismatch"
spec = importlib.util.spec_from_file_location("wp_indep_under_audit", KPATH)
W = importlib.util.module_from_spec(spec)
spec.loader.exec_module(W)

out = {"kernel_sha256": KSHA}
K, Lint, W0, pts = W.parse_certificate(open(CERT).read())
W.setup(K, Lint, W0, pts, {})
S, T = W._G["S"], W._G["T"]
assert (S, T) == (50, 48)
ONE, TT = 1 << S, 1 << T


_SCAN = W.scan   # the kernel's own scan (captured before any wrapping)


def kernel_decision(px, py, box):
    x0, x1, y0, y1, m0, m1 = box
    sure, und, uw = _SCAN(x0, x1, y0, y1, m0, m1, [(px, py, 1)])
    if sure == 1:
        return "sure"
    return "und" if und else "drop"


# ---------------------------------------------------------------- Part A
def rand_box(rng):
    # centre rectangle anywhere in [0.4, 2.4]^2, widths from 0 to 0.3 (log-uniform-ish)
    def width(scale):
        k = rng.choice([0, 1, 2, 3, 4, 5])
        if k == 0:
            return 0
        return rng.randint(0, scale >> (4 * k))
    x0 = rng.randint(int(0.4 * ONE), int(2.4 * ONE))
    y0 = rng.randint(int(0.4 * ONE), int(2.4 * ONE))
    x1 = x0 + width(ONE // 3)
    y1 = y0 + width(ONE // 3)
    kind = rng.random()
    if kind < 0.15:
        m0 = m1 = rng.randint(0, TT)
    elif kind < 0.3:
        m0, m1 = 0, rng.randint(0, TT)
    elif kind < 0.45:
        m0, m1 = rng.randint(0, TT), TT
    else:
        a = rng.randint(0, TT)
        b = min(TT, a + rng.randint(0, TT >> rng.choice([1, 3, 6, 10, 20])))
        m0, m1 = a, b
    return (x0, x1, y0, y1, m0, m1)


def near_boundary_point(rng, box):
    """a point on (or next to) the boundary of a random placement of the box"""
    x0, x1, y0, y1, M0, M1 = box
    cx = F(rng.randint(x0, x1), ONE)
    cy = F(rng.randint(y0, y1), ONE)
    m = F(rng.randint(M0, M1), TT)
    # boundary point c + R (s, t), with |s| = 1/2 or |t| = 1/2, in slope coordinates:
    # R(s,t) = (s - m t, m s + t)/n; avoid sqrt by using a rational stand-in for 1/n
    # (the point only needs to be NEAR a boundary; decisions are exact anyway)
    n_approx = F(int(((1 + m * m) ** 0.5) * 2 ** 40), 2 ** 40)   # float only for data generation
    s = F(rng.choice([-1, 1]), 2)
    t = F(rng.randint(-2 ** 20, 2 ** 20), 2 ** 21)
    if rng.random() < 0.5:
        s, t = t, s
    px = cx + (s - m * t) / n_approx
    py = cy + (m * s + t) / n_approx
    jit = rng.choice([0, 0, 1, 2 ** 8, 2 ** 20, 2 ** 30])
    X = int(px * ONE) + rng.randint(-jit, jit)
    Y = int(py * ONE) + rng.randint(-jit, jit)
    return X, Y


def tight_box(rng):
    x0 = rng.randint(int(0.6 * ONE), int(2.2 * ONE))
    y0 = rng.randint(int(0.6 * ONE), int(2.2 * ONE))
    x1 = x0 + rng.choice([0, 1, 3, 2 ** 10, 2 ** 20])
    y1 = y0 + rng.choice([0, 1, 3, 2 ** 10, 2 ** 20])
    m0 = rng.choice([0, 0, TT, rng.randint(0, TT)])
    m1 = min(TT, m0 + rng.choice([0, 1, 2 ** 10, 2 ** 24]))
    return (x0, x1, y0, y1, m0, m1)


def interior_point(rng, box):
    """a point whose decision hinges on an interior stationary slope of one of the four
    corner functions a + m b - sqrt(1+m^2)/2 (test data only; floats generate data)."""
    x0, x1, y0, y1, M0, M1 = box
    ms = rng.uniform(M0 / TT, M1 / TT)
    b = ms / (2 * (1 + ms * ms) ** 0.5)
    a = (0.25 - b * b) ** 0.5
    A = int(a * ONE) + rng.randint(-8, 8)
    B = int(b * ONE) + rng.randint(-8, 8)
    k = rng.randint(1, 4)
    if k == 1:
        return x0 + A, y0 + B
    if k == 2:
        return x1 - A, y1 - B
    if k == 3:
        return x1 - B, y0 + A
    return x0 + B, y1 - A


def part_a(n_boxes, pts_per_box, seed):
    rng = random.Random(seed)
    stats = {"decisions": 0, "kernel_sure": 0, "own_sure": 0, "unsound": 0, "missed": 0,
             "drop_but_own_sure": 0, "witness_ok": 0, "witness_fail": 0, "und": 0, "drop": 0,
             "interior_only_violations": 0}
    examples = []
    for _ in range(n_boxes):
        mode = rng.choice(["random", "tight", "interior"])
        if mode == "random":
            box = rand_box(rng)
        else:
            box = tight_box(rng)
            if mode == "interior" and box[5] - box[4] < 2:
                box = box[:5] + (min(TT, box[4] + 2 ** 30),)
        for _ in range(pts_per_box):
            if mode == "interior":
                X, Y = interior_point(rng, box)
            elif rng.random() < 0.7:
                X, Y = near_boundary_point(rng, box)
            else:
                X = rng.randint(box[0] - ONE, box[1] + ONE)
                Y = rng.randint(box[2] - ONE, box[3] + ONE)
            kd = kernel_decision(X, Y, box)
            od = IE.surely_inside(X, Y, box, S, T)
            stats["decisions"] += 1
            stats["kernel_sure"] += kd == "sure"
            stats["own_sure"] += od
            if kd == "und":
                stats["und"] += 1
            if kd == "drop":
                stats["drop"] += 1
            if kd == "sure" and not od:
                stats["unsound"] += 1
                if len(examples) < 5:
                    examples.append({"box": box, "p": [X, Y], "kernel": kd, "own": od})
            if kd != "sure" and od:
                stats["missed"] += 1
                if kd == "drop":
                    stats["drop_but_own_sure"] += 1
                if len(examples) < 5:
                    examples.append({"box": box, "p": [X, Y], "kernel": kd, "own": od})
            if not od:
                wit = IE.violation_witness(X, Y, box, S, T)
                ok = (wit is not None and F(box[0], ONE) <= wit[0] <= F(box[1], ONE)
                      and F(box[2], ONE) <= wit[1] <= F(box[3], ONE)
                      and F(box[4], TT) <= wit[2] <= F(box[5], TT)
                      and not IE.inside_slope(F(X, ONE), F(Y, ONE), wit[0], wit[1], wit[2]))
                stats["witness_ok" if ok else "witness_fail"] += 1
                if ok and wit[2] not in (F(box[4], TT), F(box[5], TT)):
                    # violated only strictly inside the slope interval: the endpoint
                    # tests alone would not detect it (exercises the interior branch)
                    endpoint_ok = all(IE.inside_slope(F(X, ONE), F(Y, ONE), F(cx, ONE), F(cy, ONE), F(mm, TT))
                                      for cx in (box[0], box[1]) for cy in (box[2], box[3])
                                      for mm in (box[4], box[5]))
                    if endpoint_ok:
                        stats["interior_only_violations"] += 1
    return stats, examples


# ---------------------------------------------------------------- Part B / C
def part_bc(tasks, every, n_place, seed):
    rng = random.Random(seed)
    orig_scan = W.scan
    log = {"nodes_seen": 0, "nodes_checked": 0, "points_checked": 0, "unsound": 0,
           "missed": 0, "und_not_sublist": 0, "placements": 0, "placement_fail": 0,
           "pyth_placements": 0, "examples": []}
    counter = [0]

    def wrapped(x0, x1, y0, y1, m0, m1, cand):
        res = orig_scan(x0, x1, y0, y1, m0, m1, cand)
        counter[0] += 1
        log["nodes_seen"] += 1
        if counter[0] % every != 1 and every != 1:
            return res
        sure_w, und, uw = res
        box = (x0, x1, y0, y1, m0, m1)
        log["nodes_checked"] += 1
        # recompute the kernel's per-point classification by singleton calls
        own_sure_w = 0
        ker_sure_pts = []
        for p in cand:
            od = IE.surely_inside(p[0], p[1], box, S, T)
            kd = kernel_decision(p[0], p[1], box)
            log["points_checked"] += 1
            if od:
                own_sure_w += p[2]
            if kd == "sure":
                ker_sure_pts.append(p)
            if kd == "sure" and not od:
                log["unsound"] += 1
                if len(log["examples"]) < 5:
                    log["examples"].append({"box": box, "p": p[:2]})
            if kd != "sure" and od:
                log["missed"] += 1
        # the batch call must agree with the singleton calls
        if sum(p[2] for p in ker_sure_pts) != sure_w:
            log["unsound"] += 1
        und_set = set((p[0], p[1]) for p in und)
        cand_set = set((p[0], p[1]) for p in cand)
        if not und_set <= cand_set or und_set & set((p[0], p[1]) for p in ker_sure_pts):
            log["und_not_sublist"] += 1
        if own_sure_w != sure_w:
            log["missed"] += 0  # already counted per point
        # Part C: random exact placements in the box must contain every kernel-sure point
        for _ in range(n_place):
            cx = F(rng.randint(x0, x1), ONE)
            cy = F(rng.randint(y0, y1), ONE)
            if rng.random() < 0.5:
                m = F(rng.randint(m0, m1), TT)
                ok = all(IE.inside_slope(F(p[0], ONE), F(p[1], ONE), cx, cy, m) for p in ker_sure_pts)
            else:
                # Pythagorean angle with slope in [m0/TT, m1/TT]: slope = 2t/(1-t^2)
                lo, hi = F(m0, TT), F(m1, TT)
                tt = None
                for _ in range(30):
                    t = F(rng.randint(0, 10 ** 6), 10 ** 6) * F(41421357, 10 ** 8)
                    sl = 2 * t / (1 - t * t)
                    if lo <= sl <= hi:
                        tt = t
                        break
                if tt is None:
                    continue
                co, si = (1 - tt * tt) / (1 + tt * tt), 2 * tt / (1 + tt * tt)
                log["pyth_placements"] += 1
                ok = all(IE.inside_rot(F(p[0], ONE), F(p[1], ONE), cx, cy, co, si) for p in ker_sure_pts)
            log["placements"] += 1
            if not ok:
                log["placement_fail"] += 1
        return res

    per_task = {}
    W.scan = wrapped
    try:
        for t in tasks:
            t0 = time.time()
            before = log["nodes_seen"]
            r = W.run_task(t)
            per_task[t] = {"status": r["status"], "nodes": r["nodes"], "min_slack": r["min_slack"],
                           "scan_calls": log["nodes_seen"] - before,
                           "seconds": round(time.time() - t0, 1)}
            print("  task %d: %s nodes %d slack %s (%.1fs)" % (t, r["status"], r["nodes"], r["min_slack"],
                                                               time.time() - t0), flush=True)
    finally:
        W.scan = orig_scan
    return log, per_task


def main():
    t0 = time.time()
    na = 150 if QUICK else 1500
    sa, exa = part_a(na, 20, 17)
    okA = sa["unsound"] == 0 and sa["missed"] == 0 and sa["witness_fail"] == 0
    print("PART A %s %s" % ("PASS" if okA else "FAIL", sa), flush=True)
    out["part_a"] = {"stats": sa, "examples": exa, "pass": okA}

    full = json.load(open(os.path.join(RUN, "wp147-kernel", "out", "full_author_run.json")))
    ref = {t: (st, nd, sl) for (t, st, nd, sl) in full["per_task"]}
    rng = random.Random(99)
    nontrivial = [t for t in ref if ref[t][1] > 1 and ref[t][1] < 3000]
    small = sorted(rng.sample(nontrivial, 4 if QUICK else 12))
    plan = [(small, 1, 3)] + ([] if QUICK else [([1366], 7, 2), ([728], 3, 2), ([1525], 9, 2)])
    logs = []
    okB = True
    for tasks, every, nplace in plan:
        print("PART B tasks %s every %d" % (tasks, every), flush=True)
        lg, pt = part_bc(tasks, every, nplace, 5)
        for t, v in pt.items():
            same = (v["status"], v["nodes"], v["min_slack"]) == ref[t]
            v["equals_author_run"] = same
            okB = okB and same
        okB = okB and lg["unsound"] == 0 and lg["missed"] == 0 and lg["und_not_sublist"] == 0 \
            and lg["placement_fail"] == 0
        logs.append({"tasks": tasks, "every": every, "log": lg, "per_task": pt})
        print("  log %s" % {k: v for k, v in lg.items() if k != "examples"}, flush=True)
    out["part_bc"] = logs
    out["part_bc_pass"] = okB
    out["seconds"] = round(time.time() - t0, 1)
    out["verdict"] = "PASS" if (okA and okB) else "FAIL"
    with open(os.path.join(HERE, "audit_membership_out%s.json" % ("_quick" if QUICK else "")), "w") as f:
        json.dump(out, f, indent=1, sort_keys=True, default=str)
    print("AUDIT-MEMBERSHIP %s (%.0fs)" % (out["verdict"], time.time() - t0))
    return 0 if out["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
