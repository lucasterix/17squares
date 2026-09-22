"""Box-valid Farkas leaf certificates (Lemma 3 of DERIVATION.tex) + demos.

A leaf = (angle box, list of constraint labels, multipliers y >= 0, L0).
Labels: ("xlo",i) x_i >= w_i/2 ; ("xhi",i) -x_i >= w_i/2 - L0 ; same for y;
        ("pair",i,j,owner,k,sigma): sigma*<e_k(theta_owner), a_j - a_i> >= tau_ij.
Box: square i has t_i = tan(theta_i/2) in [lo_i, hi_i] subset [-1,1].

Lemma 3 (residual form): if y >= 0 and, with r_i(theta) the net coefficient
vector of a_i in sum_k y_k row_k(theta) and R = sum_i r_i (a constant vector
fixed by the wall multipliers), for all theta in the box
     sum_k y_k b_k(theta)  >  <R, m> + (L0-1)/2 * sum_{i,c} |r_ic(theta)|,
m = (L0/2, L0/2), then no configuration with angles in the box satisfies the
leaf constraints inside [0,L0]^2.  Verified with exact interval arithmetic.

Sections (all exact unless labelled):
  A. complete toy certificate: two unit squares, ANY angles, do not fit in
     [0,19/10]^2 -- full 8-branch coverage on a subdivided cover of the angle
     square [-T,T]^2, T = 41422/100000 >= sqrt2-1 (pipeline validation only;
     s_2 = 2 is classical and is NOT a result for s_17).
  B. a 5-chain leaf at L0 = V valid on the box t_i in [0,1/100] (i=0..4).
  C. O4 witness: an exact feasible 5-chain leaf at common tilt t = 1/4 in
     [0,V]^2 (chain leaves stop refuting at large common tilt).
  D. E1 negative control: an exact rational admissible packing at L = V
     obtained from E1 (rationalised angles, scaled centres), and the check that
     the Farkas search finds NO certificate for its satisfied-branch LP.

Replay:  python box_certificate.py            (under 1 minute; writes e1_rational_at_V.json)
Expected final line:  BOX CERTIFICATE CHECKS PASS
"""
import json, sys
from fractions import Fraction as Fr
import exact_core as X
from exact_core import I, V, pyth, cs_interval, farkas, verify_farkas, build_rows

FAIL = []


def req(c, msg):
    if not c:
        FAIL.append(msg)
        print("FAIL:", msg)


def mig(iv):
    return iv.absv().lo


def maxabs(iv):
    return max(abs(iv.lo), abs(iv.hi))


# ---------------------------------------------------------------- Lemma 3
def labels_for(n_sq, pairs):
    lab = []
    for i in range(n_sq):
        lab += [("xlo", i), ("xhi", i), ("ylo", i), ("yhi", i)]
    for p in pairs:
        lab.append(("pair",) + tuple(p))
    return lab


def verify_leaf(box, labels, y, L0):
    """Exact interval verification of Lemma 3.  box: list of (lo,hi) per square."""
    L0 = Fr(L0)
    if any(v < 0 for v in y) or len(y) != len(labels):
        return False
    CS = [cs_interval(lo, hi) for (lo, hi) in box]
    n = len(box)
    r = [[I(0), I(0)] for _ in range(n)]
    Rtot = [Fr(0), Fr(0)]
    lb = Fr(0)
    for lab, yk in zip(labels, y):
        if yk == 0:
            continue
        kind = lab[0]
        if kind in ("xlo", "xhi", "ylo", "yhi"):
            i = lab[1]
            C, S = CS[i]
            wlb = mig(C) + mig(S)
            coord = 0 if kind[0] == "x" else 1
            sgn = 1 if kind.endswith("lo") else -1
            r[i][coord] = r[i][coord] + I(sgn * yk)
            Rtot[coord] += sgn * yk
            lb += yk * (wlb / 2 if sgn == 1 else wlb / 2 - L0)
        else:
            _, i, j, owner, k, sg = lab
            Ci, Si = CS[i]
            Cj, Sj = CS[j]
            Co, So = (Ci, Si) if owner == "i" else (Cj, Sj)
            nvec = (Co, So) if k == 1 else (-So, Co)
            for c_ in (0, 1):
                f = nvec[c_] * (sg * yk)
                r[j][c_] = r[j][c_] + f
                r[i][c_] = r[i][c_] - f
            cd = Ci * Cj + Si * Sj
            sd = Ci * Sj - Si * Cj
            tlb = max(Fr(1), (1 + mig(cd) + mig(sd)) / 2)
            lb += yk * tlb
    M = Rtot[0] * L0 / 2 + Rtot[1] * L0 / 2
    M += (L0 - 1) / 2 * sum(maxabs(r[i][c_]) for i in range(n) for c_ in (0, 1))
    return lb > M


def find_leaf(box, pairs, L0):
    """Multipliers from the exact Farkas search at the box midpoint (search),
    then exact verification over the whole box (certification)."""
    mids = [(lo + hi) / 2 for (lo, hi) in box]
    cs = [pyth(t) for t in mids]
    A, b, _ = build_rows(len(box), cs, pairs, Fr(L0))
    y = farkas(A, b)
    if y is None:
        return None, "midpoint LP feasible"
    if not verify_farkas(A, b, y):
        return None, "bad midpoint certificate"
    labels = labels_for(len(box), pairs)
    if verify_leaf(box, labels, y, L0):
        return y, "ok"
    return None, "box too large"


# --------------------------------------------------- A. two-square toy
ALL8 = [(o, k, s) for o in ("i", "j") for k in (1, 2) for s in (1, -1)]


def section_A(L0=Fr(19, 10), T=Fr(41422, 100000), depth_max=7):
    req((1 + T) ** 2 >= 2, "A: T >= sqrt2 - 1")
    leaves = []
    stack = [((-T, T), (-T, T), 0)]
    nboxes = 0
    while stack:
        b1, b2, dpt = stack.pop()
        box = [b1, b2]
        ok_all, ys = True, []
        for br in ALL8:
            y, why = find_leaf(box, [(0, 1) + br], L0)
            if y is None:
                ok_all = False
                break
            ys.append((br, y))
        if ok_all:
            nboxes += 1
            leaves.append({"box": [[str(b1[0]), str(b1[1])], [str(b2[0]), str(b2[1])]],
                           "leaves": [{"branch": list(br), "y": [str(v) for v in y]} for br, y in ys]})
            continue
        req(dpt < depth_max, "A: depth exceeded at box %s %s (%s)" % (b1, b2, why))
        if dpt >= depth_max:
            continue
        m1, m2 = (b1[0] + b1[1]) / 2, (b2[0] + b2[1]) / 2
        for c1 in ((b1[0], m1), (m1, b1[1])):
            for c2 in ((b2[0], m2), (m2, b2[1])):
                stack.append((c1, c2, dpt + 1))
    cert = {"statement": "two unit squares, any angles, no packing in [0,19/10]^2",
            "L0": str(L0), "T": str(T), "boxes": leaves}
    print("A: toy certificate built: %d boxes x 8 branches" % nboxes)
    # serialise to text and hand only the text to the independent replay
    return json.dumps(cert)


def replay_A(text):
    """Independent replay from the serialised certificate text: cover
    completeness by area + disjointness of boxes, 8 branches per box,
    Lemma 3 on every leaf."""
    d = json.loads(text)
    L0, T = Fr(d["L0"]), Fr(d["T"])
    boxes = []
    for bx in d["boxes"]:
        b = [(Fr(bx["box"][0][0]), Fr(bx["box"][0][1])), (Fr(bx["box"][1][0]), Fr(bx["box"][1][1]))]
        req(all(-T <= lo < hi <= T for lo, hi in b), "replay A: box inside [-T,T]^2")
        brs = sorted(tuple(lf["branch"]) for lf in bx["leaves"])
        req(brs == sorted((o, k, s) for (o, k, s) in ALL8), "replay A: 8 branches")
        for lf in bx["leaves"]:
            br = tuple(lf["branch"])
            y = [Fr(v) for v in lf["y"]]
            req(verify_leaf(b, labels_for(2, [(0, 1) + br]), y, L0), "replay A: leaf")
        boxes.append(b)
    # cover: boxes are dyadic sub-boxes; total area = (2T)^2 and interiors disjoint
    area = sum((b[0][1] - b[0][0]) * (b[1][1] - b[1][0]) for b in boxes)
    req(area == (2 * T) ** 2, "replay A: total area")
    for a in range(len(boxes)):
        for c in range(a + 1, len(boxes)):
            A_, B_ = boxes[a], boxes[c]
            ov = all(max(A_[z][0], B_[z][0]) < min(A_[z][1], B_[z][1]) for z in (0, 1))
            req(not ov, "replay A: overlapping boxes")
    print("A: independent replay of %d boxes: cover (area + disjoint interiors) and all leaves verified" % len(boxes))


# --------------------------------------------------- B. 5-chain leaf at V
def section_B():
    box = [(Fr(0), Fr(1, 100))] * 5
    pairs = [(i, i + 1, "i", 1, 1) for i in range(4)]
    y, why = find_leaf(box, pairs, V)
    req(y is not None, "B: chain leaf (%s)" % why)
    if y is not None:
        print("B: 5-chain leaf (branches <e1(theta_i), a_{i+1}-a_i> >= tau) infeasible at L0=V "
              "for all t_i in [0,1/100]: verified (Lemma 3)")


# --------------------------------------------------- C. O4 feasible chain
def section_C():
    t = Fr(1, 4)
    c, s = pyth(t)                      # (15/17, 8/17), about 28.07 deg
    w = X.width(c, s)
    T = X.tau(c, s, c, s)               # = 1 for parallel squares
    lo = w / 2
    # centres along the diagonal d = (T/w, T/w) of the centre region, so that the
    # consecutive e1-separation is <e1, d> = T (c+s)/w = T exactly
    e1 = (c, s)
    p0 = (lo, lo)
    pts = [(p0[0] + k * T / w, p0[1] + k * T / w) for k in range(5)]
    ok = all(X.contained(p, c, s, V) for p in pts)
    ok &= all(X.dot(e1, (pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])) >= T for k in range(4))
    ok &= all(not X.interiors_intersect(X.vertices(pts[a], c, s), X.vertices(pts[b], c, s))
              for a in range(5) for b in range(a + 1, 5))
    req(ok, "C: feasible chain witness")
    print("C: exact feasible 5-chain at common t=1/4 (cos,sin)=(15/17,8/17) inside [0,V]^2: verified; "
          "last centre x =", pts[-1][0], "<= V - w/2 =", V - w / 2)


# --------------------------------------------------- D. E1 negative control
def section_D():
    d = json.load(open("../../../../../archive/legacy_workspace/candidate_data.json"))
    U = Fr(d["L"])
    lam = V / U
    sq = []
    for q in d["squares"]:
        c0, s0 = Fr(q["cos"]), Fr(q["sin"])
        t = (s0 / (1 + c0)).limit_denominator(10**6)
        c, s = pyth(t)
        x, y_ = Fr(q["x"]), Fr(q["y"])
        xs = V / 2 + lam * (x - U / 2)
        ys = V / 2 + lam * (y_ - U / 2)
        xs = Fr(round(xs * 10**8), 10**8)
        ys = Fr(round(ys * 10**8), 10**8)
        sq.append(((xs, ys), c, s))
    n = len(sq)
    okc = all(X.contained(a, c, s, V) for (a, c, s) in sq)
    pairs, okp = [], True
    for i in range(n):
        for j in range(i + 1, n):
            sb = X.satisfied_branches(sq[i][0], sq[i][1], sq[i][2], sq[j][0], sq[j][1], sq[j][2])
            if not sb:
                okp = False
            else:
                pairs.append((i, j) + sb[0])
    req(okc and okp, "D: rationalised scaled E1 is an admissible packing at V")
    print("D: exact rational admissible packing at L = V from E1 (17 squares, 136 pairs): %s"
          % ("verified" if okc and okp else "FAILED"))
    # LP negative control on a 9-square sub-configuration (all its pairs) to keep
    # the exact simplex small; the full packing is already an explicit witness.
    sub = [0, 1, 2, 3, 4, 5, 7, 8, 13]          # increasing, so pair orientation is kept
    idx = {g: k for k, g in enumerate(sub)}
    cs = [(sq[g][1], sq[g][2]) for g in sub]
    sp = [(idx[p[0]], idx[p[1]]) + tuple(p[2:]) for p in pairs if p[0] in idx and p[1] in idx]
    A, b, _ = build_rows(len(sub), cs, sp, V)
    y = farkas(A, b)
    req(y is None, "D: Farkas search must not refute a feasible branch LP")
    print("D: Farkas search on E1-derived branch LP (9 squares, %d pairs): %s"
          % (len(sp), "no certificate (correct)" if y is None else "FALSE CERTIFICATE"))
    json.dump({"note": "exact rational admissible packing at L=V derived from E1 (rationalised "
                        "t=tan(theta/2), centres scaled by V/U and rounded to 1e-8); verified by section D",
               "L": str(V),
               "squares": [{"x": str(a[0]), "y": str(a[1]), "cos": str(c), "sin": str(s)}
                           for (a, c, s) in sq]},
              open("e1_rational_at_V.json", "w"), indent=1)
    return sq


def main():
    section_B()
    section_C()
    section_D()
    replay_A(section_A())
    print("BOX CERTIFICATE CHECKS", "PASS" if not FAIL else "FAIL (%d)" % len(FAIL))


if __name__ == "__main__":
    main()
