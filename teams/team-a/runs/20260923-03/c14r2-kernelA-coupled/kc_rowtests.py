"""kc_rowtests.py -- exact random tests of the coupled rows ("actual configuration => row").

Every test builds an ACTUAL small configuration with exact rationals, decides disjointness of
interiors by exact polygon clipping (area 0; not by SAT), and then checks the rows produced by
MY kernel (kc_coupled.CInst) on a synthetic structure object:

 (A) ch rows: two near-axis unit squares (tilt <= 2 atan(1/130) < 1/64), disjoint, with
     |dY| <= d  ==>  |dX| >= sigma0 and the ch row (with the order implied by boxes) holds.
 (B) coupled tc rows: a T square (m in [1/128, 0.41], both signs) and an A square (near-axis) with
     its centred core; disjoint  ==>  some coupled tc option holds, (i) with exact coefficients at a
     point tilt box, and (ii) for a random tilt box and a random split-restricted variable box
     containing the truth: true coefficients inside the intervals, true lhs <= relaxed rhs.
 (C) linked windows (Lemma LW): four near-axis A squares whose cores cover the lines just outside an
     end E, a T square poking STRICTLY past E with A_i inside the component; the true gap index m is
     read from the actual chords on a line just outside E; then EVERY row of option m (p, lo, hi, lc,
     hc) must hold, exactly and in interval form.  All four sides (L, R, B, T) via exact symmetry maps.
 --mutant K : use a deliberately WRONG (too strong) variant of my rows; the tests must then FAIL.
     K = lc_shift (lc point moved up by s/4), tc_K (tc normal constant + 1/100), ch_shift (sigma0+1/100).
Prints KC_ROWTESTS PASS / FAIL (or, with --mutant, MUTANT DETECTED / MUTANT NOT DETECTED).
"""
import json
import math
import os
import random
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X          # noqa: E402
import kc_coupled as KC     # noqa: E402
from xa_math import square_poly, clip, parea   # noqa: E402

V, S, D, GAM, SIG0 = X.V, X.S, X.D, X.GAM, X.SIG0
HALF = Fr(1, 2)


# ------------------------------------------------------------------ geometry helpers
def cm(m):
    return (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)


def poly(z, m, sg):
    if m == 0:
        return [(z[0] + HALF, z[1] + HALF), (z[0] - HALF, z[1] + HALF), (z[0] - HALF, z[1] - HALF),
                (z[0] + HALF, z[1] - HALF)]
    return square_poly(z, m, sg)


def core_poly(C):
    h = S / 2
    return [(C[0] + h, C[1] + h), (C[0] - h, C[1] + h), (C[0] - h, C[1] - h), (C[0] + h, C[1] - h)]


def disjoint(P, Q):
    return parea(clip(P, Q)) == 0


def inside_box(P):
    return all(0 <= x <= V and 0 <= y <= V for x, y in P)


def line_chord(P, axis, c):
    """open chord of convex polygon P on the line {coord[axis] = c}: (lo, hi) along the other axis,
    or None if the line misses the interior."""
    o = 1 - axis
    pts = []
    n = len(P)
    for k in range(n):
        A, B = P[k], P[(k + 1) % n]
        a, b = A[axis] - c, B[axis] - c
        if a == 0:
            pts.append(A[o])
        if (a < 0 < b) or (b < 0 < a):
            t = a / (a - b)
            pts.append(A[o] + t * (B[o] - A[o]))
    if len(pts) < 2:
        return None
    lo, hi = min(pts), max(pts)
    return (lo, hi) if lo < hi else None


def rq(rng, a, b, den=10 ** 6):
    """random rational in [a, b]."""
    return a + (b - a) * Fr(rng.randint(0, den), den)


# ------------------------------------------------------------------ synthetic structure
class FakeSt:
    def __init__(self, cores, X4=(), Y4=(), cx=None, cy=None):
        self.cores = cores
        self.X4 = list(X4)
        self.Y4 = list(Y4)
        self.cx = cx or [(Fr(0), V, [0])]
        self.cy = cy or [(Fr(0), V, [0])]


def make_inst(st, m0, m1, sg, splits=()):
    return KC.CInst(st, [(0, "*", 0, "*")], [[m0, m1]], [sg], splits=splits)


def zvec(inst, zT, cores_true):
    z = [zT[0], zT[1]]
    for k in inst.keys:
        z += [cores_true[k][0], cores_true[k][1]]
    return z


def true_lhs_minus_rhs(inst, inst_pt, name, z):
    """relaxed row of `inst` evaluated with the TRUE coefficients (from the point instance)."""
    coef, rhi = inst.row(name)
    cex, _ = inst_pt.row(name)
    tot = Fr(0)
    for j, c in cex.items():
        if c[0] != c[1]:
            raise AssertionError("point instance has a non-degenerate coefficient")
        if not (coef[j][0] <= c[0] <= coef[j][1]):
            raise AssertionError(("true coefficient outside its interval", name))
        tot += c[0] * (z[j] - inst.zeta[j])
    return tot - rhi


def random_splits(rng, inst0, z):
    """random splits keeping z inside: for some variables cut the box at a point on each side."""
    sp = []
    for j in range(len(inst0.lo)):
        if rng.random() < 0.5:
            a = rq(rng, inst0.lo[j], z[j])
            sp.append((j, a, "hi"))
        if rng.random() < 0.5:
            b = rq(rng, z[j], inst0.hi[j])
            sp.append((j, b, "lo"))
    return sp


# ------------------------------------------------------------------ mutants (deliberately wrong rows)
MUTANT = None


class MutInst(KC.CInst):
    def child(self, j, c, side):
        return MutInst(*self.cbase, splits=self.csplits + ((j, c, side),))

    def _row(self, name):
        coef, r = KC.CInst._row(self, name)
        p = name.split(":")
        if MUTANT == "lc_shift" and p[0] == "pk" and len(p) > 4 and p[4] == "lc":
            # move the point up by s/4: n.(P' - z) >= 1/2 with n_y < 0 -> rhs decreases by |n_y| s/4
            T = self.T[int(p[1])]
            n = T.sides[p[2]][0]
            k = 1 if p[2] in "LR" else 0
            r = r - min(abs(n[k][0]), abs(n[k][1])) * S / 4
        if MUTANT == "tc_K" and p[0] == "tc" and p[3] in ("u+", "u-", "v+", "v-"):
            r = r - Fr(1, 100)
        if MUTANT == "ch_shift" and p[0] == "ch":
            r = r - Fr(1, 100)
        return coef, r


def CI(*a, **k):
    return MutInst(*a, **k) if MUTANT else KC.CInst(*a, **k)


# ------------------------------------------------------------------ (A) ch rows
def test_ch(rng, n, fails, stat):
    done = 0
    tries = 0
    while done < n and tries < 50 * n:
        tries += 1
        ma = [rq(rng, Fr(-1, 130), Fr(1, 130)) for _ in range(2)]
        A0 = (rq(rng, Fr(1), V - 1), rq(rng, Fr(1), V - 1))
        # second square to the right, |dY| <= d, gap small
        dY = rq(rng, -D, D)
        dX = rq(rng, SIG0 - Fr(1, 50), Fr(13, 10))
        A1 = (A0[0] + dX, A0[1] + dY)
        P0 = poly(A0, abs(ma[0]), 1 if ma[0] >= 0 else -1)
        P1 = poly(A1, abs(ma[1]), 1 if ma[1] >= 0 else -1)
        if not (inside_box(P0) and inside_box(P1)):
            continue
        if not disjoint(P0, P1):
            continue
        if rng.random() < 0.6:
            lo, hi = Fr(0), dX
            for _ in range(40):
                mid = (lo + hi) / 2
                P = poly((A1[0] - mid, A1[1]), abs(ma[1]), 1 if ma[1] >= 0 else -1)
                if inside_box(P) and disjoint(P0, P):
                    lo = mid
                else:
                    hi = mid
            A1 = (A1[0] - lo, A1[1])
            P1 = poly(A1, abs(ma[1]), 1 if ma[1] >= 0 else -1)
        done += 1
        # structure: two cores in one "row"; boxes = tiny boxes around the truth, ordered in x,
        # other-axis spread <= d
        e = Fr(1, 10 ** 4)
        cores = {"a": (A0[0] - e, A0[0] + e, A0[1] - e, A0[1] + e),
                 "b": (A1[0] - e, A1[0] + e, A1[1] - e, A1[1] + e)}
        if not (max(cores["a"][3], cores["b"][3]) - min(cores["a"][2], cores["b"][2]) <= D
                and cores["a"][1] <= cores["b"][0]):
            continue
        st = FakeSt(cores)
        inst = CI(st, [(0, "*", 0, "*")], [[Fr(1, 10), Fr(1, 10)]], [1])
        z = [inst.zeta[0], inst.zeta[1], A0[0], A0[1], A1[0], A1[1]]
        coef, rhi = inst.row("ch:x:a:b")
        v = sum(c[0] * (z[j] - inst.zeta[j]) for j, c in coef.items()) - rhi
        stat["ch_min_slack"] = min(stat.get("ch_min_slack", Fr(10)), -v)
        if v > 0:
            fails.append(("ch row violated", [str(q) for q in A0 + A1], [str(q) for q in ma]))
        # reversed order must be refused by the kernel (boxes not ordered)
        try:
            inst.row("ch:x:b:a")
            fails.append(("ch row with unordered boxes accepted",))
        except AssertionError:
            pass
    stat["ch_tests"] = done


# ------------------------------------------------------------------ (B) coupled tc rows
TC_OPTS = ("xr", "xl", "yu", "yd", "u+", "u-", "v+", "v-")


def test_tc(rng, n, fails, stat):
    done = 0
    tries = 0
    minsl = None
    while done < n and tries < 60 * n:
        tries += 1
        m = rq(rng, Fr(1, 128), Fr(41, 100))
        sg = rng.choice((1, -1))
        z = (rq(rng, Fr(1), V - 1), rq(rng, Fr(1), V - 1))
        ang = rng.random() * 6.283185307179586
        r = rq(rng, Fr(1, 2), Fr(3, 2))
        C = (z[0] + r * Fr(round(1000 * math.cos(ang)), 1000), z[1] + r * Fr(round(1000 * math.sin(ang)), 1000))
        mA = rq(rng, Fr(-1, 130), Fr(1, 130))
        PT = poly(z, m, sg)
        PA = poly(C, abs(mA), 1 if mA >= 0 else -1)
        if not (inside_box(PT) and inside_box(PA)):
            continue
        if not disjoint(PT, PA):
            continue
        if rng.random() < 0.6:
            lo, hi = Fr(0), Fr(1)
            for _ in range(40):
                mid = (lo + hi) / 2
                Cm = (C[0] + (z[0] - C[0]) * mid, C[1] + (z[1] - C[1]) * mid)
                P = poly(Cm, abs(mA), 1 if mA >= 0 else -1)
                if inside_box(P) and disjoint(PT, P):
                    lo = mid
                else:
                    hi = mid
            C = (C[0] + (z[0] - C[0]) * lo, C[1] + (z[1] - C[1]) * lo)
            PA = poly(C, abs(mA), 1 if mA >= 0 else -1)
        # the core lies in A (Lemma core; checked exactly: core vertices inside A)
        K = core_poly(C)
        if parea(clip(K, PA)) != parea(K):
            fails.append(("core not inside its A square", [str(q) for q in C], str(mA)))
            continue
        done += 1
        e = Fr(1, 10 ** 3)
        cores = {"00": (C[0] - e, C[0] + 2 * e, C[1] - 2 * e, C[1] + e)}
        st = FakeSt(cores)
        ipt = CI(st, [(0, "*", 0, "*")], [[m, m]], [sg])
        zz = zvec(ipt, z, {"00": C})
        if any(not (ipt.lo[j] <= zz[j] <= ipt.hi[j]) for j in range(len(zz))):
            fails.append(("tc: truth outside box",))
            continue
        ok_pt = []
        for o in TC_OPTS:
            nm = f"tc:0:00:{o}"
            coef, rhi = ipt.row(nm)
            v = sum(c[0] * (zz[j] - ipt.zeta[j]) for j, c in coef.items()) - rhi
            if v <= 0:
                ok_pt.append((o, -v))
        if not ok_pt:
            fails.append(("tc: no option holds (point tilt)", [str(q) for q in z + C], str(m), sg, str(mA)))
            continue
        # interval form
        m0 = max(Fr(1, 128), m - rq(rng, Fr(0), Fr(1, 50)))
        m1 = min(X.MMAX, m + rq(rng, Fr(0), Fr(1, 50)))
        i0 = CI(st, [(0, "*", 0, "*")], [[m0, m1]], [sg])
        sp = random_splits(rng, i0, zz)
        ii = CI(st, [(0, "*", 0, "*")], [[m0, m1]], [sg], splits=sp)
        ipt2 = CI(st, [(0, "*", 0, "*")], [[m, m]], [sg], splits=sp)
        good = False
        for o, _ in ok_pt:
            v = true_lhs_minus_rhs(ii, ipt2, f"tc:0:00:{o}", zz)
            if v <= 0:
                good = True
                minsl = -v if minsl is None else min(minsl, -v)
        if not good:
            fails.append(("tc: interval form of the true option fails", [str(q) for q in z + C], str(m), sg))
    stat["tc_tests"] = done
    stat["tc_min_slack"] = minsl


# ------------------------------------------------------------------ (C) linked windows
def sym_point(g, P):
    x, y = P
    if g == "id":
        return (x, y)
    if g == "fx":
        return (V - x, y)
    if g == "tr":
        return (y, x)
    if g == "trfy":
        return (y, V - x)
    raise ValueError(g)


SIDE_OF = {"id": "L", "fx": "R", "tr": "B", "trfy": "T"}


def build_left_config(rng):
    """side-L configuration, or None if the random draw is invalid."""
    E = rq(rng, Fr(3, 2), Fr(16, 5))
    mw = rng.randint(0, 4)
    # T square (for the wall gaps 0 / 4: small tilt and the sign whose leftmost vertex is low / high)
    if mw in (0, 4) and rng.random() < 0.7:
        m = rq(rng, Fr(1, 128), Fr(1, 10))
        sg = -1 if mw == 0 else 1
    else:
        m = rq(rng, Fr(1, 128), Fr(41, 100))
        sg = rng.choice((1, -1))
    c, a = cm(m)
    w = c + a
    f = w - GAM * (w * w - 1)
    depth_max = GAM * a * c
    delta = rq(rng, depth_max / 1000, depth_max)
    # four A squares: gaps g0..g4 >= 0, sum = gamma - slack
    wAs, mAs = [], []
    for _ in range(4):
        mA = rq(rng, Fr(-1, 130), Fr(1, 130))
        cA, aA = cm(abs(mA))
        mAs.append(mA)
        wAs.append(cA + aA)
    free = V - sum(wAs)
    if free <= 0:
        return None
    if rng.random() < 0.5:
        cuts = sorted(rq(rng, Fr(0), free) for _ in range(4))
        gaps = [cuts[0]] + [cuts[k + 1] - cuts[k] for k in range(3)] + [free - cuts[3]]
    else:
        # the tip gap mw is large, the others share the rest (reaches the wall gaps m = 0, 4 too)
        big = free * rq(rng, Fr(1, 2), Fr(19, 20))
        cuts = sorted(rq(rng, Fr(0), free - big) for _ in range(3))
        rest = [cuts[0]] + [cuts[k + 1] - cuts[k] for k in range(2)] + [free - big - cuts[2]]
        gaps = rest[:mw] + [big] + rest[mw:]
    Y, y = [], Fr(0)
    for k in range(4):
        y += gaps[k]
        Y.append(y + wAs[k] / 2)
        y += wAs[k]
    # x positions: core corner p in [E - s, E) (lines just left of E cross the core); bias to the left
    Xc = []
    for k in range(4):
        r = rq(rng, Fr(1, 1000), Fr(1, 20)) if rng.random() < 0.8 else rq(rng, Fr(1, 1000), Fr(99, 100))
        p = E - S + r * S
        Xc.append(p + S / 2)
    # tip: leftmost vertex at (E - delta, y_v), y_v inside gap mw (between A tops/bottoms at centre x)
    lo_y = (Y[mw - 1] + wAs[mw - 1] / 2) if mw >= 1 else Fr(0)
    hi_y = (Y[mw] - wAs[mw] / 2) if mw <= 3 else V
    if hi_y <= lo_y:
        return None
    yv = rq(rng, lo_y, hi_y)
    off = (-(c + a) / 2, (c - a) / 2) if sg > 0 else (-(c + a) / 2, (a - c) / 2)
    z = (E - delta - off[0], yv - off[1])
    return {"E": E, "m": m, "sg": sg, "z": z, "f": f, "w": w, "A": [((Xc[k], Y[k]), mAs[k]) for k in range(4)]}


def push_contact(cfg, PT, PAs):
    """move the A square just below the T chord up, and the one just above it down, to near-contact
    (exact bisection on the shift; every accepted position is exactly disjoint)."""
    E = cfg["E"]
    cl = E - Fr(1, 10 ** 9)
    tch = line_chord(PT, 0, cl)
    if tch is None:
        return cfg
    A = list(cfg["A"])
    order = sorted(range(4), key=lambda k: A[k][0][1])
    below = [k for k in order if A[k][0][1] < tch[0]]
    above = [k for k in order if A[k][0][1] > tch[1]]
    moves = []
    if below:
        moves.append((below[-1], 1))
    if above:
        moves.append((above[0], -1))
    for k, dirn in moves:
        C, mA = A[k]
        others = [poly(A[j][0], abs(A[j][1]), 1 if A[j][1] >= 0 else -1) for j in range(4) if j != k]
        lo, hi = Fr(0), Fr(1)
        for _ in range(40):
            mid = (lo + hi) / 2
            Cm = (C[0], C[1] + dirn * mid)
            P = poly(Cm, abs(mA), 1 if mA >= 0 else -1)
            if inside_box(P) and disjoint(P, PT) and all(disjoint(P, Q) for Q in others):
                lo = mid
            else:
                hi = mid
        A[k] = ((C[0], C[1] + dirn * lo), mA)
    out = dict(cfg)
    out["A"] = A
    return out


def test_linked(rng, n, fails, stat):
    done = {g: 0 for g in SIDE_OF}
    tries = 0
    minsl = {"lc": None, "hc": None}
    mhist = [0] * 5
    target = n
    while min(done.values()) < target and tries < 400 * n:
        tries += 1
        cfg = build_left_config(rng)
        if cfg is None:
            continue
        E, m, sg, z = cfg["E"], cfg["m"], cfg["sg"], cfg["z"]
        PT = poly(z, m, sg)
        PAs = [poly(C, abs(mA), 1 if mA >= 0 else -1) for C, mA in cfg["A"]]
        if not inside_box(PT) or not all(inside_box(P) for P in PAs):
            continue
        if not all(disjoint(PT, P) for P in PAs):
            continue
        if not all(disjoint(PAs[i], PAs[j]) for i in range(4) for j in range(i + 1, 4)):
            continue
        if rng.random() < 0.5:
            cfg = push_contact(cfg, PT, PAs)
            PAs = [poly(C, abs(mA), 1 if mA >= 0 else -1) for C, mA in cfg["A"]]
        # hypotheses of Lemma LW in the base (side L) configuration
        assert z[0] - cfg["w"] / 2 < E, "not a strict poke"
        assert z[0] - cfg["f"] / 2 >= E, "A_i not inside the component"
        for g, side in SIDE_OF.items():
            if done[g] >= target:
                continue
            # map everything
            zg = sym_point(g, z)
            sgg = sg if g in ("id", "trfy") else -sg
            PTg = [sym_point(g, p) for p in PT]
            # sanity: the mapped polygon is the square (zg, m, sgg) (same vertex set)
            if set(PTg) != set(poly(zg, m, sgg)):
                fails.append(("symmetry map of the T square is wrong", g))
                continue
            Ag = [(sym_point(g, C), mA if g in ("id", "trfy") else -mA) for C, mA in cfg["A"]]
            PAg = [poly(C, abs(mA), 1 if mA >= 0 else -1) for C, mA in Ag]
            Eg = E if g in ("id", "tr") else V - E
            ax = 0 if side in "LR" else 1
            eh = Fr(1, 2)
            e = Fr(1, 10 ** 5)
            cores = {str(k): (Ag[k][0][0] - e, Ag[k][0][0] + e, Ag[k][0][1] - e, Ag[k][0][1] + e) for k in range(4)}
            if side == "L":
                st = FakeSt(cores, X4=[(Eg - eh, Eg)], cx=[(Eg, V, [1])])
            elif side == "R":
                st = FakeSt(cores, X4=[(Eg, Eg + eh)], cx=[(Fr(0), Eg, [1])])
            elif side == "B":
                st = FakeSt(cores, Y4=[(Eg - eh, Eg)], cy=[(Eg, V, [1])])
            else:
                st = FakeSt(cores, Y4=[(Eg, Eg + eh)], cy=[(Fr(0), Eg, [1])])
            ipt = CI(st, [(0, "*", 0, "*")], [[m, m]], [sgg])
            cov = ipt.covering(0, side)
            if cov is None:
                stat["linked_no_cov"] = stat.get("linked_no_cov", 0) + 1
                continue
            zz = zvec(ipt, zg, {str(k): Ag[k][0] for k in range(4)})
            if ipt.empty or any(not (ipt.lo[j] <= zz[j] <= ipt.hi[j]) for j in range(len(zz))):
                fails.append(("linked: truth outside the box", side))
                continue
            # true gap index from the actual chords on a line just outside E
            eps = min(Fr(1, 10 ** 7), (cfg["w"] / 2 - (z[0] - E)) / 1000)  # well inside the poke
            cl = Eg - eps if side in "LB" else Eg + eps
            tch = line_chord(PTg, ax, cl)
            achs = [line_chord(P, ax, cl) for P in PAg]
            if tch is None or any(ch is None for ch in achs):
                fails.append(("linked: missing chord on the test line", side))
                continue
            achs.sort()
            below = [ch for ch in achs if ch[1] <= tch[0]]
            above = [ch for ch in achs if ch[0] >= tch[1]]
            if len(below) + len(above) != 4:
                fails.append(("linked: T chord overlaps an A chord (config invalid?)", side))
                continue
            mt = len(below)
            mhist[mt] += 1
            opts = ipt.options(f"pk:0:{side}")
            rows = opts[f"m{mt}"]
            if not any(r.endswith(":lc") or r.endswith(":hc") for r in rows):
                fails.append(("linked rows not offered", side))
                continue
            # exact point check
            bad = False
            for rname in rows:
                coef, rhi = ipt.row(rname)
                v = sum(cc[0] * (zz[j] - ipt.zeta[j]) for j, cc in coef.items()) - rhi
                if v > 0:
                    fails.append(("linked: row of the true option fails (point)", rname, side,
                                  str(m), sgg, float(v)))
                    bad = True
                part = rname.split(":")[-1]
                if part in ("lc", "hc"):
                    minsl[part] = -v if minsl[part] is None else min(minsl[part], -v)
            if bad:
                continue
            # interval check
            m0 = max(Fr(1, 128), m - rq(rng, Fr(0), Fr(1, 100)))
            m1 = min(X.MMAX, m + rq(rng, Fr(0), Fr(1, 100)))
            i0 = CI(st, [(0, "*", 0, "*")], [[m0, m1]], [sgg])
            if i0.empty or any(not (i0.lo[j] <= zz[j] <= i0.hi[j]) for j in range(len(zz))):
                fails.append(("linked: truth outside the interval box", side))
                continue
            sp = random_splits(rng, i0, zz)
            ii = CI(st, [(0, "*", 0, "*")], [[m0, m1]], [sgg], splits=sp)
            ip2 = CI(st, [(0, "*", 0, "*")], [[m, m]], [sgg], splits=sp)
            if ii.covering(0, side) != cov:
                fails.append(("covering depends on the tilt box", side))
            for rname in ii.options(f"pk:0:{side}")[f"m{mt}"]:
                v = true_lhs_minus_rhs(ii, ip2, rname, zz)
                if v > 0:
                    fails.append(("linked: interval row of the true option fails", rname, side, float(v)))
            done[g] += 1
    stat["linked_tests_per_side"] = {SIDE_OF[g]: v for g, v in done.items()}
    stat["linked_true_m_hist"] = mhist
    stat["linked_min_slack"] = {k: (None if v is None else float(v)) for k, v in minsl.items()}
    stat["linked_draws"] = tries


def main():
    global MUTANT
    if "--mutant" in sys.argv:
        MUTANT = sys.argv[sys.argv.index("--mutant") + 1]
    seed = 20260923
    n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 300
    rng = random.Random(seed)
    fails, stat = [], {}
    test_ch(rng, n, fails, stat)
    test_tc(rng, n, fails, stat)
    test_linked(rng, max(1, n // 3), fails, stat)
    out = {"seed": seed, "n": n, "mutant": MUTANT, "stat": stat, "fails": fails[:50], "nfail": len(fails)}
    fn = "kc_rowtests.json" if not MUTANT else f"kc_rowtests_mutant_{MUTANT}.json"
    json.dump(out, open(os.path.join(HERE, fn), "w"), indent=1, default=str)
    print(json.dumps({k: (float(v) if isinstance(v, Fr) else v) for k, v in stat.items()}, default=str))
    if MUTANT:
        print("MUTANT DETECTED" if fails else "MUTANT NOT DETECTED", len(fails))
    else:
        print("KC_ROWTESTS PASS" if not fails else f"KC_ROWTESTS FAIL {fails[:3]}")


if __name__ == "__main__":
    main()
