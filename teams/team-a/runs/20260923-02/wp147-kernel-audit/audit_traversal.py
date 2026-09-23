#!/usr/bin/env python3
"""audit_traversal.py -- wp147-kernel-audit, item 5 (and 6): an OWN re-implementation of
one top task's traversal, used to cross-check the kernel's per-task outcome.

Imports nothing from wp_indep.py or the producer.  Own pieces (the integer transcription
indep_exact.surely_inside_int is checked against the Fraction version by audit_ie_selftest.py):
 * top box: breakpoints lo + floor(i (hi - lo) / g) re-derived (certtools-free, here);
 * wall clip: R = the largest integer with R <= 2^S r(m0), found by exact integer
   comparisons 4 R^2 (2^2T + M0^2) <= 2^2S (2^T + M0)^2 (no isqrt formula reused);
 * sure test: indep_exact.surely_inside_int (own exact method, all 4 corners x 4 sides);
 * NO inscribed-disc shortcut; the only prune is the own exact far-point rule (distance
   > sqrt(2)/2 from the centre rectangle), which never removes a point that could become
   sure, so counts must still agree;
 * inherited weight: sum of the weights of points counted at ancestors (each point is
   counted at most once along a path because counted points are not passed down);
 * split rule: the kernel's documented heuristic (largest of w_x, w_y, (3/4) w_m at
   common scale, only axes with width >= 2^-32), needed only to reproduce node counts.
Expected: (status CLOSED, nodes, closed, empty, min slack) identical to the author's
full run for each replayed task.
Replay: /opt/homebrew/bin/python3 audit_traversal.py [task ...]
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import indep_exact as IE  # noqa: E402

RUN = os.path.dirname(HERE)
CERT = os.path.join(RUN, "wp147-kernel", "inputs", "WP_L1176_256.txt")
FULL = os.path.join(RUN, "wp147-kernel", "out", "full_author_run.json")

v = [int(t) for t in open(CERT).read().split()]
K, Lint, W0, n = v[:4]
PTS = [tuple(v[4 + 3 * i: 7 + 3 * i]) for i in range(n)]
S, T = K + 36, 48
MINS, MINT = 1 << (S - 32), 1 << (T - 32)
PS = sorted([((x << (S - K)), (y << (S - K)), w) for (x, y, w) in PTS], key=lambda p: -p[2])


def top(idx):
    lo, hi = 1 << (S - 1), Lint << (S - K - 1)
    ix, r = divmod(idx, 160)
    iy, im = divmod(r, 8)
    b = lambda i, g: lo + (hi - lo) * i // g  # noqa: E731
    return (b(ix, 20), b(ix + 1, 20), b(iy, 20), b(iy + 1, 20), (1 << T) * im // 8,
            (1 << T) * (im + 1) // 8)


def clip_floor(M0):
    TT = 1 << T
    lhs_c = 4 * (TT * TT + M0 * M0)
    rhs = (1 << (2 * S)) * (TT + M0) ** 2
    # r(m) in [1/2, 1]: search R in [2^(S-1), 2^S]
    lo, hi = 1 << (S - 1), 1 << S
    assert lhs_c * lo * lo <= rhs
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if lhs_c * mid * mid <= rhs:
            lo = mid
        else:
            hi = mid
    if lhs_c * hi * hi <= rhs:
        lo = hi
    assert lhs_c * lo * lo <= rhs < lhs_c * (lo + 1) * (lo + 1)
    return lo


def run(idx, budget=3000000):
    stack = [(top(idx), PS, 0)]
    nodes = closed = empty = 0
    slack = None
    while stack:
        (x0, x1, y0, y1, m0, m1), cand, inh = stack.pop()
        nodes += 1
        if nodes > budget:
            return {"status": "GAVE_UP"}
        R = clip_floor(m0)
        x0, y0 = max(x0, R), max(y0, R)
        if x0 > x1 or y0 > y1:
            empty += 1
            continue
        box = (x0, x1, y0, y1, m0, m1)
        sure = 0
        rest = []
        for p in cand:
            # own exact prune: every point of a unit square is within sqrt(2)/2 of its
            # centre, so a point at distance > sqrt(2)/2 from the whole centre rectangle
            # lies in no placement of the box and can never become sure below this node
            ex = x0 - p[0] if p[0] < x0 else (p[0] - x1 if p[0] > x1 else 0)
            ey = y0 - p[1] if p[1] < y0 else (p[1] - y1 if p[1] > y1 else 0)
            if 2 * (ex * ex + ey * ey) > (1 << (2 * S)):
                continue
            if IE.surely_inside_int(p[0], p[1], box, S, T):
                sure += p[2]
            else:
                rest.append(p)
        tot = inh + sure
        if tot >= W0:
            closed += 1
            slack = tot - W0 if slack is None else min(slack, tot - W0)
            continue
        wx, wy, wm = x1 - x0, y1 - y0, m1 - m0
        best = None
        if wx >= MINS:
            best = (wx * 4, 0)
        if wy >= MINS and (best is None or wy * 4 > best[0]):
            best = (wy * 4, 1)
        if wm >= MINT:
            sc = (wm * 3) << (S - T)
            if best is None or sc > best[0]:
                best = (sc, 2)
        if best is None:
            return {"status": "FAILED", "nodes": nodes}
        ax = best[1]
        lo_, hi_ = box[2 * ax], box[2 * ax + 1]
        h = (lo_ + hi_) // 2
        b1, b2 = list(box), list(box)
        b1[2 * ax + 1] = h
        b2[2 * ax] = h
        stack.append((tuple(b2), rest, tot))
        stack.append((tuple(b1), rest, tot))
    return {"status": "CLOSED", "nodes": nodes, "closed": closed, "empty": empty, "min_slack": slack}


def main():
    tasks = [int(a) for a in sys.argv[1:]] or [0, 728, 1206, 1589, 1366, 3119]
    ref = {r[0]: r for r in json.load(open(FULL))["per_task"]}
    res = {}
    ok = True
    for t in tasks:
        t0 = time.time()
        r = run(t)
        same = (r["status"], r.get("nodes"), r.get("min_slack")) == (ref[t][1], ref[t][2], ref[t][3])
        ok = ok and same
        r["equals_author_run"] = same
        r["author"] = ref[t]
        r["seconds"] = round(time.time() - t0, 1)
        res[t] = r
        print(t, r, flush=True)
    name = "audit_traversal_out.json" if len(sys.argv) == 1 else "audit_traversal_out_%s.json" % "_".join(sys.argv[1:])
    json.dump({"verdict": "PASS" if ok else "FAIL", "tasks": res}, open(os.path.join(HERE, name), "w"),
              indent=1, sort_keys=True)
    print("AUDIT-TRAVERSAL %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
