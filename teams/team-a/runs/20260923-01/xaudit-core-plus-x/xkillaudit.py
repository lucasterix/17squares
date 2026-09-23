"""Point-level kill audit of the AUDITOR's kernel on leaves of the producer's certificates (bug detector; sampling,
not part of any proof).  For sampled leaves, xk.kill gives the first firing test; random exact rational points of the
leaf are then checked with the independent point evaluator xpoint.py: the point must violate the atom that the test
claims (or containment, for tests that use the admissible x-range).

Usage: /opt/homebrew/bin/python3 xkillaudit.py CERTDIR NLEAVES SEED [PTS_PER_LEAF]
Expected last line: XKILLAUDIT PASSED
"""
import base64
import json
import os
import random
import sys
import zlib
from fractions import Fraction as Fr

import xk
import xpoint as xp
from xk import V, G, S, D_, DB, C, B


def leaves_of(t, rng, prob):
    trace = zlib.decompress(base64.b64decode(t["trace_z"])).decode()
    st = [(tuple(t["box1"]), tuple(t["box2"]))]
    pos = 0
    out = []
    while st:
        n1, n2 = st.pop()
        c = trace[pos]
        pos += 1
        if c == ".":
            if xk.bsize(n1) >= xk.bsize(n2):
                for cc in xk.bsplit(n1):
                    st.append((cc, n2))
            else:
                for cc in xk.bsplit(n2):
                    st.append((n1, cc))
        elif c == "K" and rng.random() < prob:
            out.append((n1, n2))
    return out


def rnd_in(lo, hi, rng):
    return lo + (hi - lo) * Fr(rng.randrange(0, 1001), 1000)


def point_in(bx, rng):
    (t0, t1), (x0, x1), (y0, y1) = xk.box_ranges(bx)
    t = rnd_in(t0, t1, rng)
    n = xk.normal(t)
    return (rnd_in(x0, x1, rng), rnd_in(y0, y1, rng), n[0], n[1], xk.HALF)


def contained(K):
    return xp.contain_excess(K) <= 0


def union_measure(ivs):
    tot, cur = Fr(0), None
    for a, b in sorted(ivs):
        if cur is None or a > cur[1]:
            if cur:
                tot += cur[1] - cur[0]
            cur = [a, b]
        else:
            cur[1] = max(cur[1], b)
    if cur:
        tot += cur[1] - cur[0]
    return tot


def check(reason, r, Q1, Q2):
    """True iff the point pair (Q1, Q2) violates what `reason` asserts."""
    who, test = (reason[0], reason[1:]) if reason[0] in "12" else (None, reason)
    Q = Q1 if who == "1" else Q2
    if test == "A1":
        rhs = DB + G - xp.f_of(Q)            # need sqrt2 > rhs
        return rhs < 0 or rhs * rhs < 2
    if test == "A2":
        return not contained(Q)
    if test == "A3":
        return (not contained(Q)) or any(xp.gap_rect(Q, B[i], C[l]) < 0 for l in range(4) if l != r
                                         for i in range(4))
    if test == "A6":
        return all(xp.gap_rect(Q, B[i], C[r]) >= 0 for i in range(4))
    if test == "A7":
        return all(xp.gap_rect(Q, C[k], B[m]) >= 0 for k in range(4) for m in range(4))
    if test == "A4":
        return xp.ta_point(Q, r)
    if test == "A5":
        return (not contained(Q)) or xk.capacity(xp.phi_point(Q, r), xp.point_cuts(Q, r)) < 3
    if test == "P1":
        return xp.f_of(Q1) + xp.f_of(Q2) > DB
    if test == "PM":
        gs = [xk.hshadow(K, C[r]) for K in (Q1, Q2)]
        return (not contained(Q1)) or (not contained(Q2)) or union_measure([g for g in gs if g]) > DB
    if test == "P4":
        return any(xk.sup_sum_hchords([Q1, Q2], C[l][0], C[l][1]) > G + (1 if l == r else 0) for l in range(4))
    if test == "P2":
        return (not contained(Q1)) or (not contained(Q2)) or xp.gap_sq(Q1, Q2) < 0
    if test == "P3":
        return (not contained(Q1)) or (not contained(Q2)) or xk.capacity(
            xp.phi_point(Q1, r) + xp.phi_point(Q2, r), xp.point_cuts(Q1, r) + xp.point_cuts(Q2, r)) < 3
    raise ValueError(reason)


def main():
    cdir, nleaves, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    ppl = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    rng = random.Random(seed)
    dom = json.load(open(os.path.join(cdir, "domain.json")))
    r = dom["r"]
    xk.roots()
    tasks = []
    for fn in sorted(os.listdir(cdir)):
        if fn.startswith("tasks_"):
            for line in open(os.path.join(cdir, fn)):
                tasks.append(json.loads(line))
    total = sum(t["nodes"] for t in tasks) / 2
    prob = min(1.0, 1.5 * nleaves / total)
    leaves = []
    for t in rng.sample(tasks, len(tasks)):
        leaves += leaves_of(t, rng, prob)
        if len(leaves) >= nleaves:
            break
    leaves = leaves[:nleaves]
    stats, bad = {}, []
    for n1, n2 in leaves:
        why = xk.kill(n1, n2, r, True)
        assert why, "leaf not killed by xk"
        stats[why] = stats.get(why, 0) + 1
        for _ in range(ppl):
            Q1, Q2 = point_in(n1, rng), point_in(n2, rng)
            if not check(why, r, Q1, Q2):
                bad.append((why, n1, n2, [str(v) for v in Q1[:4]], [str(v) for v in Q2[:4]]))
    print(json.dumps({"certdir": cdir, "r": r, "leaves": len(leaves), "points": len(leaves) * ppl,
                      "reasons": dict(sorted(stats.items())), "mismatches": len(bad), "examples": bad[:3]}))
    print("XKILLAUDIT PASSED" if not bad else "XKILLAUDIT FAILED")


if __name__ == "__main__":
    main()
