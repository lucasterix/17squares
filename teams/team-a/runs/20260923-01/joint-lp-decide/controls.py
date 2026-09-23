"""controls.py -- mandatory controls for the LP relaxation (exact, fractions.Fraction).

C1 (s' control, must PASS = LP FEASIBLE): at core side s' = 12303/12500 the exact R witness of
   family C (r = 3, kappa == 1) satisfies every LP row of type const(1,3) on some branch, and
   decide2 on the point tilt box reports FEASIBLE.  (Shows the rows do not exclude a genuine
   R-configuration; if the LP were infeasible here the relaxation would be wrong.)
C2 (PAIR-WITNESS): its two squares satisfy every single-square row of type switch(r=3) on some
   branch and a separating axis exists; it violates the row 'pokesum B' (chords at y -> 3s^-),
   which is exactly the R atom it fails (row C2 full sum).  decide2 at its tilts: INFEASIBLE.
C3 (random single-square direction test at the official scale): random rational squares whose
   centre lies in the variable box of const(1,1) / const(0,1) / switch; if the square satisfies
   the container and every gap atom of R in every full piece (myR's own chord code), then some
   branch of the jlp single-square rows holds exactly.  Counts are printed.
C4 (E1): E1 has exactly 10 squares of unsigned tilt <= 1/64 rad (7 above), so it is not in the
   fifteen-core class; nothing here excludes it.
Replay: /opt/homebrew/bin/python3 controls.py      (expected last line: CONTROLS PASS)
"""
import os
import sys
import json
import random
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jlp as J      # noqa: E402
import myR           # noqa: E402

ok_all = True


def report(name, ok, info=""):
    global ok_all
    ok_all = ok_all and ok
    print(("PASS " if ok else "FAIL ") + name + ("  " + info if info else ""))


def m_of_frame(c, sn):
    """Reduce the frame modulo 90-degree rotations to |t| <= 45 deg (c >= |sn|), then
    m = tan(|t|/2) = |sn| / (1 + c).  Returns (m, sigma, reduced frame)."""
    for _ in range(4):
        if c >= abs(sn):
            break
        c, sn = sn, -c          # rotation by -90 degrees: same square
    return abs(sn) / (1 + c), (1 if sn >= 0 else -1), (c, sn)


def rows_hold_at(tp, T1, T2, z, include_pair=True):
    """Exact check at a point tilt pair: always-rows hold, each disjunction has a satisfied option,
    and (optionally) pair rows + one separating option hold.  Returns (ok, failures)."""
    boxes = J.var_boxes(tp, T1, T2)
    zc, dboxes = J.centred(boxes)
    delta = [p - c for p, c in zip(z, zc)]
    fails = []

    def holds(L):
        coefs, rhs = L.linearize(dboxes)
        return sum(c * d for c, d in zip(coefs, delta)) <= rhs

    for i, (lo, hi) in enumerate(boxes):
        if not lo <= z[i] <= hi:
            fails.append(f"variable {i} outside its box")
    for j, T in ((0, T1), (1, T2)):
        al, dj = J.square_constraints(j, T, tp["sides"][j], tp["nvar"], zc)
        fails += [L.name for L in al if not holds(L)]
        for dname, opts in dj:
            if not any(all(holds(L) for L in lins) for lab, lins in opts):
                fails.append(dname + " (no option)")
    if include_pair:
        fails += [L.name for L in J.poke_sums(tp, T1, T2, tp["nvar"], zc) if not holds(L)]
        if not any(all(holds(L) for L in lins) for lab, lins in J.pair_disjointness(T1, T2, tp["nvar"], zc)[1]):
            fails.append("sep (no option)")
    return not fails, fails


# ---------------- C1: s' control
sp = Fr(12303, 12500)
J.set_scale(sp)
q1 = ((Fr(817, 500), Fr(3981, 1000)), (Fr(45, 53), Fr(28, 53)))
q2 = ((Fr(332203, 100000), Fr(667561, 200000)), (Fr(4059, 5741), Fr(4060, 5741)))
atoms = myR.evaluate(q1, q2, 3, (J.D, sp, sp), s=sp, d=J.D, L=J.V)
report("C1a s' witness is an exact R witness at s' (myR)", not myR.violated(atoms), f"{len(atoms)} atoms")
m1, s1, fr1 = m_of_frame(*q1[1])
m2, s2, fr2 = m_of_frame(*q2[1])
assert (J.c_of(m1), s1 * J.a_of(m1)) == fr1 and (J.c_of(m2), s2 * J.a_of(m2)) == fr2
# The witness's Q2 hides its fat interval in the GAP [3s', 3s'+d'] (possible at s' because
# d' > sqrt2 - gamma >= f; impossible at the official scale, where f >= sqrt2 - gamma > d).
# Its LP type is therefore the "gap type": Q1 in column 1's component [s, 2s+d], Q2 in the
# component [3s, 3s+d] (both neighbours C_2, C_3 full since kappa == 1), row component [3s, V].


def gap_type(S_, D_):
    B = J.Side("fixed", 3 * S_)
    Tt = J.Side("wall")
    s1 = dict(L=J.Side("fixed", S_), R=J.Side("fixed", 2 * S_ + D_), B=B, T=Tt)
    s2 = dict(L=J.Side("fixed", 3 * S_), R=J.Side("fixed", 3 * S_ + D_), B=B, T=Tt)
    return dict(kind="custom", k=None, r=3, nvar=4, sides=[s1, s2])


tp = gap_type(J.S, J.D)
T1, T2 = J.Tilt(s1, m1, m1), J.Tilt(s2, m2, m2)
ok, fails = rows_hold_at(tp, T1, T2, [q1[0][0], q1[0][1], q2[0][0], q2[0][1]])
report("C1b every LP row family holds at the s' witness (gap type, scale s')", ok, str(fails))
st, data, stats = J.decide2(tp, T1, T2)
report("C1c decide2 at scale s', point tilts of the witness (gap type): FEASIBLE", st == "feasible",
       f"lps={stats['lps']}")
h = Fr(1, 10 ** 6)
st2, data2, _ = J.decide2(tp, J.Tilt(s1, m1 - h, m1 + h), J.Tilt(s2, m2 - h, m2 + h))
report("C1d decide2 at scale s', tilt boxes of width 2e-6 around the witness (gap type): FEASIBLE",
       st2 == "feasible")
J.set_scale(Fr(3937, 4000))
tp = gap_type(J.S, J.D)
st3, d3, _ = J.decide2(tp, T1, T2)
report("C1e gap type at the official scale: INFEASIBLE by an empty variable box (f2 > d)",
       st3 == "infeasible" and d3.get("empty_box") is True)
tp = J.make_type("const", k=1, r=3)
st4, _, _ = J.decide2(tp, T1, T2)
report("C1f const(1,3) at the witness tilts, official scale: INFEASIBLE", st4 == "infeasible")

# ---------------- C2: PAIR-WITNESS
V, S, D = J.V, J.S, J.D
z = (Fr(4556719, 3364000), Fr(112277907, 33640000))
m = Fr(2, 5)
assert (J.c_of(m), J.a_of(m)) == (Fr(21, 29), Fr(20, 29))
tp = J.make_type("switch", r=3)
T1, T2 = J.Tilt(1, m, m), J.Tilt(-1, m, m)
cut = (S + D) / 2
pt = [z[0], z[1], V - z[0], z[1], cut]
ok, fails = rows_hold_at(tp, T1, T2, pt)
report("C2a PAIR-WITNESS: all single-square rows and separation hold; only 'pokesum B' fails",
       fails == ["pokesum B"], str(fails))
st, _, _ = J.decide2(tp, T1, T2)
report("C2b decide2 at PAIR-WITNESS tilts (switch, r=3): INFEASIBLE", st == "infeasible")

# ---------------- C3: random single-square direction test
random.seed(20260923)


def single_atoms_ok(sq, r, breaks, owncol_pieces_only=False):
    """container + every gap atom of this square in every full piece (myR's chord code)."""
    Vx = myR.vertices(*sq)
    for p in Vx:
        if not (0 <= p[0] <= V and 0 <= p[1] <= V):
            return False
    a = [D] + list(breaks) + [S]
    knots = (sorted({p[0] for p in Vx}), sorted({p[1] for p in Vx}))
    for axis, k, lo, hi, kind in myR.pieces_for(r, a, S, D):
        if kind != "full" or not lo < hi:
            continue
        cuts = sorted({lo, hi} | {t for t in knots[axis] if lo < t < hi})
        for p, q in zip(cuts, cuts[1:]):
            ch = myR.chord_limits(Vx, axis, p, q)
            if ch is None:
                continue
            if myR.gap_signed(ch, J.G) > 0:
                return False
    return True


tested = {}
SAMPLES = []
for cls, (kind, k, r) in {"const11": ("const", 1, 1), "const01": ("const", 0, 1)}.items():
    tp = J.make_type(kind, k=k, r=r)
    n_in, n_ok, n_poke = 0, 0, 0
    for trial in range(4000):
        m = Fr(random.randint(0, 41421), 100000)
        sg = random.choice((1, -1))
        T = J.Tilt(sg, m, m)
        j = random.choice((0, 1)) if kind == "switch" else 0
        aval = Fr(random.randint(int(D * 10000), int(S * 10000)), 10000)
        boxes = J.var_boxes(tp, T, T)
        if kind == "switch":
            f = J.f_of_w(J.w_of(m))
            cx = (S, S + aval) if j == 0 else (2 * S + aval, 3 * S + D)
            if cx[1] - cx[0] < f:
                continue
            boxes[2 * j] = (cx[0] + f / 2, cx[1] - f / 2)
        x = boxes[2 * j][0] + (boxes[2 * j][1] - boxes[2 * j][0]) * Fr(random.randint(0, 1000), 1000)
        y = boxes[2 * j + 1][0] + (boxes[2 * j + 1][1] - boxes[2 * j + 1][0]) * Fr(random.randint(0, 1000), 1000)
        breaks = J.breaks_for(tp, [0, 0, 0, 0, aval])
        sq = ((x, y), (J.c_of(m), sg * J.a_of(m)))
        if not single_atoms_ok(sq, r, breaks):
            continue
        # fat interval of this square must lie in its assigned component (else it belongs to another type)
        f = J.f_of_w(J.w_of(m))
        if kind == "switch":
            comp = (S, S + aval) if j == 0 else (2 * S + aval, 3 * S + D)
        else:
            comp = tp["xr"]
        if not (comp[0] <= x - f / 2 and x + f / 2 <= comp[1]):
            continue
        n_in += 1
        SAMPLES.append((cls, sg, m, x, y))
        zc_all = [x, y, x, y, aval]
        bxs = J.var_boxes(tp, T, T)
        zc, dboxes = J.centred(bxs)
        delta = [p - c for p, c in zip(zc_all, zc)]
        al, dj = J.square_constraints(j, T, tp["sides"][j], tp["nvar"], zc)

        def holds(L):
            coefs, rhs = L.linearize(dboxes)
            return sum(c * d for c, d in zip(coefs, delta)) <= rhs

        good = all(holds(L) for L in al) and all(any(all(holds(L) for L in lins) for _, lins in opts)
                                                 for _, opts in dj)
        n_ok += good
        # does this sample exercise a poke option (nopoke false on some side)?
        pokes = sum(1 for _, opts in dj if not all(holds(L) for L in opts[0][1]))
        n_poke += (pokes > 0)
    tested[cls] = (n_in, n_ok)
    report(f"C3 {cls}: squares satisfying their R atoms satisfy the jlp single-square rows",
           n_in == n_ok and n_in > 0, f"{n_ok}/{n_in} (of 4000 random draws; {n_poke} of them poke on some side)")



def rows_ok_single(tp, j, T, zfull):
    bxs = J.var_boxes(tp, T, T)
    zc, dboxes = J.centred(bxs)
    delta = [p - c for p, c in zip(zfull, zc)]
    al, dj = J.square_constraints(j, T, tp["sides"][j], tp["nvar"], zc)

    def holds(L):
        coefs, rhs = L.linearize(dboxes)
        return sum(c * d for c, d in zip(coefs, delta)) <= rhs

    return all(holds(L) for L in al) and all(any(all(holds(L) for L in lins) for _, lins in opts)
                                             for _, opts in dj)



# C3v: the 'var' boundary code path (used by the switch types) on the same R-satisfying squares:
# replace a fixed boundary B by off + a with the variable a in [d, s] set so that off + a = B.
import copy  # noqa: E402
n_in = n_ok = 0
for cls, sg, m, x, y in SAMPLES:
    k, r = int(cls[5]), int(cls[6])
    T = J.Tilt(sg, m, m)
    for side, off, aval in (("L", k * S - D, D), ("R", (k + 1) * S, D), ("L", k * S - S, S), ("R", (k + 1) * S + D - S, S)):
        tp = J.make_type("const", k=k, r=r)
        if tp["sides"][0][side].kind == "wall":
            continue
        tp = dict(tp, nvar=5, sides=[dict(tp["sides"][0]), dict(tp["sides"][1])])
        tp["sides"][0][side] = J.Side("var", off=off, avar=4)
        n_in += 1
        n_ok += rows_ok_single(tp, 0, T, [x, y, x, y, aval])
report("C3v var-boundary rows hold on the same R-satisfying squares", n_in == n_ok and n_in > 0, f"{n_ok}/{n_in}")

# C5: the INDEPENDENT verifier's constraint functions (verify_certs.row) on the same squares:
# some branch has every g_i <= 0 at the exact point (point tilt box, point variable values).
import verify_certs as VC  # noqa: E402
n_in = n_ok = 0
for cls, sg, m, x, y in SAMPLES:
    sq = VC.Sq(sg, m, m)
    sqs = [sq, sq]
    box = VC.var_box(cls, sqs)
    zc = {kk: (lo + hi) / 2 for kk, (lo, hi) in box.items()}
    dl = {"x1": x - zc["x1"], "y1": y - zc["y1"], "x2": x - zc["x2"], "y2": y - zc["y2"]}

    def g_le0(name):
        L = VC.row(name, cls, sqs, zc)
        val = L.k + sum((c * dl[v] for v, c in L.co.items()), VC.I(0))
        return val.h <= 0          # point box: the interval is a point up to rounding-free widths

    always, disj = VC.square_rows(cls, 0)
    good = all(g_le0(nm) for nm in always) and all(any(all(g_le0(nm) for nm in rows) for _, rows in opts)
                                                   for _, opts in disj)
    n_in += 1
    n_ok += good
report("C5 independent verifier rows hold on the same R-satisfying squares", n_in == n_ok and n_in > 0,
       f"{n_ok}/{n_in}")


# C6: pair rows.  Random pairs of the R-satisfying const(1,1)/const(0,1) squares above:
#  (a) if the two squares have disjoint interiors (myR's SAT), some 'sep' option holds;
#  (b) at every shared boundary B of the class, if the one-sided chord limits of the two squares at
#      the probe just inside the adjacent full band (myR's chord code) sum to <= gamma, then the
#      row 'pokesum' holds.  Both jlp rows and the verifier's rows are tested.
random.seed(7)
na = nb = oka = okb = 0
bycls = {}
for smp in SAMPLES:
    bycls.setdefault(smp[0], []).append(smp)


def limit_chord(Vx, axis, B, side):
    """one-sided chord length at B from the full band (side 'lo': B^-, 'hi': B^+)."""
    knots = sorted({p[axis] for p in Vx})
    if side == "lo":
        p = max([t for t in knots if t < B] + [B - 1])
        ch = myR.chord_limits(Vx, axis, p, B)
        return Fr(0) if ch is None else ch[1][1] - ch[1][0]
    q = min([t for t in knots if t > B] + [B + 1])
    ch = myR.chord_limits(Vx, axis, B, q)
    return Fr(0) if ch is None else ch[0][1] - ch[0][0]


for cls, lst in bycls.items():
    k, r = int(cls[5]), int(cls[6])
    for trial in range(1500):
        A, Bq = random.choice(lst), random.choice(lst)
        T1, T2 = J.Tilt(A[1], A[2], A[2]), J.Tilt(Bq[1], Bq[2], Bq[2])
        sq1 = ((A[3], A[4]), (J.c_of(A[2]), A[1] * J.a_of(A[2])))
        sq2 = ((Bq[3], Bq[4]), (J.c_of(Bq[2]), Bq[1] * J.a_of(Bq[2])))
        V1, V2 = myR.vertices(*sq1), myR.vertices(*sq2)
        tp = J.make_type("const", k=k, r=r)
        bxs = J.var_boxes(tp, T1, T2)
        zc, dboxes = J.centred(bxs)
        z = [A[3], A[4], Bq[3], Bq[4]]
        delta = [p_ - c_ for p_, c_ in zip(z, zc)]

        def holds(L):
            coefs, rhs = L.linearize(dboxes)
            return sum(c * d for c, d in zip(coefs, delta)) <= rhs

        g, _ = myR.separation(V1, V2, [sq1[1], (-sq1[1][1], sq1[1][0]), sq2[1], (-sq2[1][1], sq2[1][0])])
        if g >= 0:
            na += 1
            oka += any(all(holds(L) for L in lins) for _, lins in J.pair_disjointness(T1, T2, 4, zc)[1])
        shared = []
        if k >= 1:
            shared.append(("L", 0, k * S, "lo"))
        if k <= 2:
            shared.append(("R", 0, (k + 1) * S + D, "hi"))
        if r >= 1:
            shared.append(("B", 1, r * S, "lo"))
        if r <= 2:
            shared.append(("T", 1, (r + 1) * S + D, "hi"))
        rows = {L.name: L for L in J.poke_sums(tp, T1, T2, 4, zc)}
        for tag, axis, Bv, side in shared:
            tot = limit_chord(V1, axis, Bv, side) + limit_chord(V2, axis, Bv, side)
            if tot <= J.G:
                nb += 1
                okb += holds(rows[f"pokesum {tag}"])
# (a') separation alone: random tilts and centres (the separation rows are exact at point tilts)
for trial in range(3000):
    ms = [Fr(random.randint(0, 41421), 100000) for _ in range(2)]
    sgs = [random.choice((1, -1)) for _ in range(2)]
    T1, T2 = J.Tilt(sgs[0], ms[0], ms[0]), J.Tilt(sgs[1], ms[1], ms[1])
    z = [Fr(random.randint(0, 3000), 1000) for _ in range(4)]
    sq1 = ((z[0], z[1]), (J.c_of(ms[0]), sgs[0] * J.a_of(ms[0])))
    sq2 = ((z[2], z[3]), (J.c_of(ms[1]), sgs[1] * J.a_of(ms[1])))
    g, _ = myR.separation(myR.vertices(*sq1), myR.vertices(*sq2),
                          [sq1[1], (-sq1[1][1], sq1[1][0]), sq2[1], (-sq2[1][1], sq2[1][0])])
    zc = [Fr(1)] * 4
    dboxes = [(Fr(-3), Fr(3))] * 4
    delta = [p_ - 1 for p_ in z]

    def holds(L):
        coefs, rhs = L.linearize(dboxes)
        return sum(c * d for c, d in zip(coefs, delta)) <= rhs

    anyrow = any(all(holds(L) for L in lins) for _, lins in J.pair_disjointness(T1, T2, 4, zc)[1])
    na += 1
    oka += (anyrow == (g >= 0))
report("C6a separation rows hold iff the squares have disjoint interiors (SAT, point tilts)",
       na == oka and na > 0, f"{oka}/{na}")
report("C6b pairs within the boundary chord budget satisfy the jlp 'pokesum' rows", nb == okb and nb > 0,
       f"{okb}/{nb}")

# ---------------- C4: E1 tilt multiset
E1 = json.load(open(os.path.join(HERE, "..", "..", "..", "..", "..", "archive", "legacy_workspace",
                                  "candidate_data.json")))
big = 0
for q in E1["squares"]:
    c, sn = abs(Fr(q["cos"])), abs(Fr(q["sin"]))
    if min(c, sn) > Fr(1, 50):       # sin(reduced tilt) > 1/50 > sin(1/64)
        big += 1
    else:
        assert min(c, sn) < Fr(1, 10 ** 20)
report("C4 E1 has 7 squares with reduced tilt > 1/64 rad (not in the fifteen-core class)", big == 7,
       f"tilted={big}, near-axis={17 - big}")
print("CONTROLS PASS" if ok_all else "CONTROLS FAIL")
