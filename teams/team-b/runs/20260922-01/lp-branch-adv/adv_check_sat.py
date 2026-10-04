"""Item 1: independent exact checks of the SAT disjunction (sanity checks; the
theorem itself is proved in the audit text).

  (1) random exact instances (random, touching, +-eps perturbed, parallel,
      parallel mod 90): 8-branch test (general support function, Step-0
      equality asserted for every normal) vs own exact clipping area;
  (2) non-redundancy: for non-parallel pairs, for each of the 8 labels, d just
      outside the midpoint of the corresponding edge of K = R_iQ + R_jQ
      satisfies EXACTLY that one branch (and clipping says disjoint); at d = the
      midpoint itself exactly one branch holds with equality (touching);
      just inside, none holds (clipping says overlap);
  (3) parallel collapse: 8 labels -> 4 distinct normal vectors, tau = 1;
  (4) relabelling: replacing theta by theta+90deg permutes the 8 signed
      normals (same set), tau unchanged.

Replay:  python adv_check_sat.py
Expected last line:  ADV SAT CHECK PASS
"""
import random
from fractions import Fraction as F
from adv_core import (rot_from_t, sat_branches, interiors_meet, branch_list, common_tau,
                      support)

rng = random.Random(9090)
BAD = []


def req(c, m):
    if not c:
        BAD.append(m)
        if len(BAD) < 6:
            print("FAIL:", m)


def rt():
    r = rng.random()
    if r < 0.1:
        return F(0)
    if r < 0.2:
        return F(rng.choice([1, -1]), rng.choice([2, 3, 5, 7, 9]))
    return F(rng.randint(-999, 999), 1000)


def plus90(t):
    return (1 + t) / (1 - t)


def face_mid(v, c, s):
    """Midpoint of the face of R(c,s)Q with outer normal v."""
    e1, e2 = (c, s), (-s, c)
    p1 = v[0] * e1[0] + v[1] * e1[1]
    p2 = v[0] * e2[0] + v[1] * e2[1]
    sg1 = (p1 > 0) - (p1 < 0)
    sg2 = (p2 > 0) - (p2 < 0)
    return ((sg1 * e1[0] + sg2 * e2[0]) / 2, (sg1 * e1[1] + sg2 * e2[1]) / 2)


def main():
    z = (F(0), F(0))
    n_rand = n_disj = 0
    # (1) random
    for it in range(4000):
        t1 = rt()
        mode = it % 5
        if mode == 0:
            t2 = t1
        elif mode == 1:
            t2 = plus90(t1) if t1 != 1 else F(0)
        else:
            t2 = rt()
        c1, s1 = rot_from_t(t1)
        c2, s2 = rot_from_t(t2)
        if it % 3 == 0:
            a2 = (F(rng.randint(-1800, 1800), 1000), F(rng.randint(-1800, 1800), 1000))
        else:
            lab, n = rng.choice(branch_list(c1, s1, c2, s2))
            T = common_tau(c1, s1, c2, s2)
            eps = rng.choice([F(0), F(0), F(1, 10**7), F(-1, 10**7)])
            sh = F(rng.randint(-1600, 1600), 1000)
            a2 = (n[0] * (T + eps) - n[1] * sh, n[1] * (T + eps) + n[0] * sh)
        sat = bool(sat_branches(z, c1, s1, a2, c2, s2))
        meet = interiors_meet(z, c1, s1, a2, c2, s2)
        req(sat == (not meet), "random mismatch t=%s,%s a2=%s" % (t1, t2, a2))
        n_rand += 1
        n_disj += sat
    print("(1) random exact instances: %d (disjoint %d), mismatches %d" % (n_rand, n_disj, len(BAD)))
    # (2) non-redundancy
    cnt = 0
    for it in range(150):
        t1, t2 = rt(), rt()
        c1, s1 = rot_from_t(t1)
        c2, s2 = rot_from_t(t2)
        cd = c1 * c2 + s1 * s2
        sd = c1 * s2 - s1 * c2
        if cd == 0 or sd == 0:
            continue  # parallel mod 90
        normals = branch_list(c1, s1, c2, s2)
        req(len(set(n for _, n in normals)) == 8, "8 distinct normals")
        for lab, v in normals:
            m1 = face_mid(v, c1, s1)
            m2 = face_mid(v, c2, s2)
            # K = R1 Q + R2 Q (R1 Q symmetric); face of K with normal v
            m = (m1[0] + m2[0], m1[1] + m2[1])
            T = common_tau(c1, s1, c2, s2)
            req(v[0] * m[0] + v[1] * m[1] == T, "midpoint on supporting line")
            for eps, expect in ((F(1, 10**6), "one-strict"), (F(0), "one-eq"), (F(-1, 10**6), "none")):
                d = ((1 + eps) * m[0], (1 + eps) * m[1])
                sat = sat_branches(z, c1, s1, d, c2, s2)
                meet = interiors_meet(z, c1, s1, d, c2, s2)
                if expect == "none":
                    req(sat == [] and meet, "inside: no branch, overlap")
                else:
                    req(sat == [lab] and not meet, "exactly branch %s (%s) got %s" % (lab, expect, sat))
            cnt += 1
    print("(2) non-redundancy: %d (pair, label) cases, each label the unique satisfied branch" % cnt)
    # (3) parallel collapse
    for t in [F(0), F(1, 3), F(-2, 7), F(99, 100)]:
        c, s = rot_from_t(t)
        for t2 in (t, plus90(t)):
            c2, s2 = rot_from_t(t2)
            nv = set(n for _, n in branch_list(c, s, c2, s2))
            req(len(nv) == 4 and common_tau(c, s, c2, s2) == 1, "parallel collapse")
    print("(3) parallel pairs: 8 labels -> 4 normals, tau = 1")
    # (4) relabelling mod 90
    for it in range(200):
        t1, t2 = rt(), rt()
        if t1 == 1:
            continue
        c1, s1 = rot_from_t(t1)
        c1b, s1b = rot_from_t(plus90(t1))
        c2, s2 = rot_from_t(t2)
        req(set(n for _, n in branch_list(c1, s1, c2, s2)) == set(n for _, n in branch_list(c1b, s1b, c2, s2)),
            "relabel set")
        req(common_tau(c1, s1, c2, s2) == common_tau(c1b, s1b, c2, s2), "relabel tau")
    print("(4) theta -> theta+90: same 8 signed normals, same tau")
    print("ADV SAT CHECK", "PASS" if not BAD else "FAIL (%d)" % len(BAD))


if __name__ == "__main__":
    main()
