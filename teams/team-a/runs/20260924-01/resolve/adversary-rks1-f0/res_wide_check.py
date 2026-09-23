"""res_wide_check.py -- resolver adversary-rks1-f0, OWN exact checker (fractions.Fraction only).

Purpose: decide, for the si-20 cross pair (0101,0202) with holes H = {(1,1),(2,2)}, whether each of
the four sign pairs has a tilt point (m1,m2) in the closed wide-wide box [r,M]^2 at which
  (A) there is an ACTUAL configuration of 16 closed unit squares with pairwise disjoint interiors in
      [0,V]^2: fourteen A squares (unsigned tilt <= 1/64) whose cores satisfy Fix for H, and two T
      squares with the given signs and tilts, whose fat intervals are typed into cells 0101 / 0202;
  (B) the configuration (T centres, A centres = core centres) is a point of R14X+ (coupled R14 ^ X14
      of C14X.md s.3 + ORBIT20.md s.3: wl boxes, ch base rows, B1-B3, every pk / tt / tc disjunction,
      aa for all 91 core pairs, ta for all 28 (T, core) pairs), evaluated from the written definitions.
Nothing is imported from the producer, the object (c14-rev5-lemmas) or the adversary (adversary-rks1);
their JSON point files are read as DATA only.  Every inequality is exact.  No float is used in any
decision (floats appear only in printed margins).

Conventions (C14X.md s.0, s.3): V = 11689/2500, s = 3937/4000, d = V-4s, gamma = V-4, iota = (1-s)/2,
sigma0 = 1-d/64.  T square: m = tan(t/2), c = (1-m^2)/(1+m^2), a = 2m/(1+m^2), w = c+a,
f = w - gamma (w^2-1), sign sg, frame u = (c, sg a), v = (-sg a, c) (rotation by sg*t).  A square in the
adversary's format [X, Y, mA]: centre (X,Y), rotation by 2 atan(mA) (mA signed, exact rational frame).
Cell key "kl": column k (x), row l (y).  Core of cell kl: open axis-parallel square of side s centred at
the A centre, corner (p,q) = (X - s/2, Y - s/2).

Usage: python3 res_wide_check.py FILE.json [FILE.json ...]   (prints RES WIDE CHECK PASS or raises)
       python3 res_wide_check.py --controls FILE.json        (mutation controls; prints RES CONTROLS PASS)
"""
import json
import sys
from fractions import Fraction as Q

V = Q(11689, 2500)
s = Q(3937, 4000)
d = V - 4 * s
gam = V - 4
iota = (1 - s) / 2
sig0 = 1 - d / 64
EPS = Q(1, 64)
HALF = Q(1, 2)
r = Q(54310919, 2 ** 30)
M = Q(41422, 100000)
MMIN = Q(1, 128)
HOLES = {(1, 1), (2, 2)}
OCC = [(k, l) for k in range(4) for l in range(4) if (k, l) not in HOLES]
KEYS = sorted(f"{k}{l}" for k, l in OCC)


class Fail(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise Fail(msg)


# ------------------------------------------------------------------ core-corner bounds (own derivation)
def corner_bounds(axis, wplus):
    """Tightest bounds on the core corner coordinate (p if axis 0, q if axis 1) implied by
    Fix (p in [ks, ks+d]), W1 (iota <= p <= V-s-iota), W2 (same line, ordered: diff >= sigma0) and,
    if wplus, Lemma W+ (p >= #occupied before, p + s <= V - #occupied after, diff >= s + #between).
    All difference edges go from smaller to larger index on the same line, so the constraint graph
    is a DAG; one forward sweep (lower bounds) and one backward sweep (upper bounds) give the
    longest-path values exactly."""
    lo, hi = {}, {}
    lines = {}
    for c in OCC:
        lines.setdefault(c[1 - axis], []).append(c)
    for line, cells in lines.items():
        cells.sort(key=lambda c: c[axis])
        n = len(cells)
        for j, c in enumerate(cells):
            i = c[axis]
            lo[c] = max(i * s, iota)
            hi[c] = min(i * s + d, V - s - iota)
            if wplus:
                lo[c] = max(lo[c], Q(j))
                hi[c] = min(hi[c], V - s - (n - 1 - j))

        def gap(ja, jb):
            g = sig0
            if wplus:
                g = max(g, s + (jb - ja - 1))
            return g
        for jb in range(n):
            for ja in range(jb):
                lo[cells[jb]] = max(lo[cells[jb]], lo[cells[ja]] + gap(ja, jb))
        for ja in range(n - 1, -1, -1):
            for jb in range(ja + 1, n):
                hi[cells[ja]] = min(hi[cells[ja]], hi[cells[jb]] - gap(ja, jb))
    for c in OCC:
        need(lo[c] <= hi[c], "empty corner box")
    return lo, hi


def centre_boxes(wplus):
    bx = corner_bounds(0, wplus)
    by = corner_bounds(1, wplus)
    return {f"{k}{l}": (bx[0][(k, l)] + s / 2, bx[1][(k, l)] + s / 2, by[0][(k, l)] + s / 2, by[1][(k, l)] + s / 2)
            for (k, l) in OCC}


def component_of_bands(axis, wplus):
    """Closed component of [0,V] minus X4 (X4 = {x: >= 4 guaranteed open core ranges contain x})
    that contains the hole bands.  Returns (eL, eR, bands met)."""
    lo, hi = corner_bounds(axis, wplus)
    ivs = [(hi[c], lo[c] + s) for c in OCC]          # guaranteed open ranges (P+, P- + s)
    pts = sorted(set([Q(0), V] + [x for I in ivs for x in I if 0 < x < V]))
    cnt = lambda x: sum(1 for (a, b) in ivs if a < x < b)
    # pieces: points pts[j] and open intervals (pts[j], pts[j+1]); mark X4 membership
    pieces = []
    for j, x in enumerate(pts):
        pieces.append(("pt", x, x, cnt(x) >= 4 and 0 < x < V))
        if j + 1 < len(pts):
            mid = (x + pts[j + 1]) / 2
            pieces.append(("iv", x, pts[j + 1], cnt(mid) >= 4))
    # components of the complement = maximal runs of pieces not in X4
    comps = []
    cur = None
    for kind, a, b, inx in pieces:
        if not inx:
            cur = [a, b] if cur is None else [cur[0], b]
        else:
            if cur is not None:
                comps.append(tuple(cur))
            cur = None
    if cur is not None:
        comps.append(tuple(cur))
    holes_ax = sorted(set(h[axis] for h in HOLES))
    target = None
    for (a, b) in comps:
        bands = [k for k in holes_ax if max(a, k * s + d) < min(b, (k + 1) * s)]
        if bands:
            need(target is None, "hole bands in two components")
            target = (a, b, bands)
    need(target is not None, "no component with hole bands")
    return target


# ------------------------------------------------------------------ geometry
def frame_from_m(m, sg):
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return (c, sg * a), (-sg * a, c)


def verts(z, u, v):
    return [(z[0] + e1 * u[0] / 2 + e2 * v[0] / 2, z[1] + e1 * u[1] / 2 + e2 * v[1] / 2)
            for e1 in (1, -1) for e2 in (1, -1)]


def dot(n, p):
    return n[0] * p[0] + n[1] * p[1]


def sep_margin(P1, P2, axes):
    """max over axes of the (signed) gap between the projection intervals; >= 0 iff some axis
    separates with disjoint interiors of the projections (touching allowed)."""
    best = None
    for n in axes:
        a = [dot(n, p) for p in P1]
        b = [dot(n, p) for p in P2]
        g = max(min(b) - max(a), min(a) - max(b))
        best = g if best is None or g > best else best
    return best


def load(path):
    D = json.load(open(path))
    cells = D["cells"]
    signs = [int(x) for x in D["signs"]]
    m = [Q(x) for x in D["m"]]
    T = [(Q(p[0]), Q(p[1])) for p in D["T"]]
    A = {}
    if "A" in D:
        for k, v in D["A"].items():
            A[k] = (Q(v[0]), Q(v[1]), Q(v[2]))
    else:
        for k, v in D["cores"].items():
            A[k] = (Q(v[0]), Q(v[1]), Q(0))
    return {"cells": cells, "signs": signs, "m": m, "T": T, "A": A}


# ------------------------------------------------------------------ checks
def check(P, verbose=True, packing=True):
    out = {}
    cells, signs, m, Tz, A = P["cells"], P["signs"], P["m"], P["T"], P["A"]
    need(cells == ["0101", "0202"], "cells")
    need(all(g in (1, -1) for g in signs) and len(signs) == 2, "signs")
    need(sorted(A) == KEYS, "A keys must be the 14 occupied cells of H")
    # ---- tilt classes and the wide-wide box
    for mi in m:
        need(r <= mi <= M, "T tilt parameter not in [r,M]")
        need(mi * mi + 2 * mi - 1 <= 0, "T tilt > pi/4")            # m <= tan(pi/8)
        need(mi > Q(1, 64), "T tilt class")                          # tan(1/128) <= 1/64 < m => t > 1/64
    for k in KEYS:
        need(abs(A[k][2]) <= Q(1, 128), "A tilt > 1/64")              # |mA| <= 1/128 <= tan(1/128)
    # ---- Fix for the fourteen cores
    for k in KEYS:
        kk, ll = int(k[0]), int(k[1])
        p, q = A[k][0] - s / 2, A[k][1] - s / 2
        need(kk * s <= p <= kk * s + d and ll * s <= q <= ll * s + d, "Fix " + k)
    # ---- (A) actual packing of 16 squares in [0,V]^2
    sq = []
    for i in range(2):
        u, v = frame_from_m(m[i], signs[i])
        need(u[0] ** 2 + u[1] ** 2 == 1, "frame")
        sq.append(("T%d" % i, Tz[i], u, v))
    for k in KEYS:
        mA = A[k][2]
        u, v = frame_from_m(abs(mA), 1 if mA >= 0 else -1)
        sq.append((k, (A[k][0], A[k][1]), u, v))
    VS = [verts(z, u, v) for (_, z, u, v) in sq]
    for (nm, _, _, _), P4 in zip(sq, VS):
        need(all(0 <= x <= V and 0 <= y <= V for x, y in P4), "containment " + nm)
    minsep = None
    for i in (range(16) if packing else ()):
        for j in range(i + 1, 16):
            g = sep_margin(VS[i], VS[j], [sq[i][2], sq[i][3], sq[j][2], sq[j][3]])
            need(g >= 0, "overlap %s %s" % (sq[i][0], sq[j][0]))
            minsep = g if minsep is None or g < minsep else minsep
    out["packing_min_gap"] = minsep
    # ---- structure: boxes and components
    B14, BP = centre_boxes(False), centre_boxes(True)
    for k in KEYS:
        for B in (B14, BP):
            b = B[k]
            need(b[0] <= A[k][0] <= b[1] and b[2] <= A[k][1] <= b[3], "core not in its box " + k)
        need(BP[k][0] >= B14[k][0] and BP[k][1] <= B14[k][1] and BP[k][2] >= B14[k][2] and BP[k][3] <= B14[k][3], "W+ not inside W14")
    comp = {}
    for wp in (False, True):
        for ax in (0, 1):
            comp[(wp, ax)] = component_of_bands(ax, wp)
            need(comp[(wp, ax)][2] == [1, 2], "component must contain bands C1, C2")
            need(comp[(wp, ax)][1] - comp[(wp, ax)][0] >= Q(141421357, 10 ** 8) - gam, "live")
    out["J_W14"] = (comp[(False, 0)][:2], comp[(False, 1)][:2])
    out["J_Wplus"] = (comp[(True, 0)][:2], comp[(True, 1)][:2])
    g2 = 2 * s                                                         # g = (k+1)s with k = 1
    # ---- T rows: B1, B2 (narrowest J), B3, pk
    worst = []
    Tdat = []
    for i in range(2):
        mi, sg = m[i], signs[i]
        c = (1 - mi * mi) / (1 + mi * mi)
        a = 2 * mi / (1 + mi * mi)
        w = c + a
        f = w - gam * (w * w - 1)
        u, v = frame_from_m(mi, sg)
        z = Tz[i]
        Tdat.append({"c": c, "a": a, "w": w, "f": f, "u": u, "v": v, "z": z})
        lab = cells[i][1]
        need(cells[i][0] == "0" and cells[i][2] == "0" and cells[i][3] == lab and lab in "12", "cell code")
        for ax in (0, 1):
            x = z[ax]
            need(w / 2 <= x <= V - w / 2, "B1")
            eL = max(comp[(False, ax)][0], comp[(True, ax)][0])
            eR = min(comp[(False, ax)][1], comp[(True, ax)][1])
            if eL > 0:
                need(x - f / 2 >= eL, "B2 left")
                worst.append(("B2", x - f / 2 - eL))
            if eR < V:
                need(x + f / 2 <= eR, "B2 right")
                worst.append(("B2", eR - x - f / 2))
            if lab == "1":
                need(x + f / 2 <= g2 + d, "B3 label 1")
                worst.append(("B3", g2 + d - x - f / 2))
            else:
                need(x - f / 2 >= g2, "B3 label 2")
                worst.append(("B3", x - f / 2 - g2))
    # poke disjunctions at every non-wall end, for the W14 ends and for the W+ ends
    pk_used = {}
    # every combination: ends from W14 or W+ components, covering cores from W14 or W+ boxes
    for wp, wb in ((False, False), (False, True), (True, False), (True, True)):
        boxes = BP if wb else B14
        for i in range(2):
            T = Tdat[i]
            for side in "LRBT":
                ax = 0 if side in "LR" else 1
                eL, eR = comp[(wp, ax)][0], comp[(wp, ax)][1]
                E = eL if side in "LB" else eR
                if not (0 < E < V):
                    continue
                zc = T["z"][ax]
                if side in "LB":
                    np_ok = zc - T["w"] / 2 >= E
                    np_sl = zc - T["w"] / 2 - E
                else:
                    np_ok = zc + T["w"] / 2 <= E
                    np_sl = E - zc - T["w"] / 2
                if np_ok:
                    pk_used[(wp, wb, i, side)] = ("np", np_sl)
                    continue
                sl = poke_option(T, side, E, boxes, A)
                need(sl is not None, "pk %d %s: no option" % (i, side))
                pk_used[(wp, wb, i, side)] = sl
    out["pk"] = pk_used
    # ---- tt
    z0, z1 = Tdat[0]["z"], Tdat[1]["z"]
    best = None
    for o in (0, 1):
        q = 1 - o
        for key in "uv":
            n = Tdat[o][key]
            K = HALF + (abs(dot(n, Tdat[q]["u"])) + abs(dot(n, Tdat[q]["v"]))) / 2
            for g in (1, -1):
                val = g * dot(n, (z1[0] - z0[0], z1[1] - z0[1])) - K
                best = val if best is None or val > best else best
    need(best >= 0, "tt")
    worst.append(("tt", best))
    # ---- tc (coupled), ta, per (T, core)
    for i in range(2):
        T = Tdat[i]
        z = T["z"]
        K1 = (T["w"] + s) / 2
        Kn = HALF + s * T["w"] / 2
        Wlo = T["w"] * (1 - EPS * EPS / 2) - abs(T["c"] - T["a"]) * EPS
        Kta = (1 + Wlo) / 2
        for k in KEYS:
            C = (A[k][0], A[k][1])
            Dl = (C[0] - z[0], C[1] - z[1])
            tc = max(z[0] - C[0] - K1, C[0] - z[0] - K1, z[1] - C[1] - K1, C[1] - z[1] - K1,
                     abs(dot(T["u"], Dl)) - Kn, abs(dot(T["v"], Dl)) - Kn)
            need(tc >= 0, "tc %d %s" % (i, k))
            worst.append(("tc", tc))
            ta = max(abs(dot(T["u"], Dl)) - Kta, abs(dot(T["v"], Dl)) - Kta,
                     abs(Dl[0]) + abs(Dl[1]) * EPS - Kta, abs(Dl[1]) + abs(Dl[0]) * EPS - Kta)
            need(ta >= 0, "ta %d %s" % (i, k))
            worst.append(("ta", ta))
    # ---- aa (all 91 pairs) and ch (box-defined rows, both box systems; plus the robust W2 form)
    nch = 0
    for ia, ka in enumerate(KEYS):
        for kb in KEYS[ia + 1:]:
            dX, dY = A[kb][0] - A[ka][0], A[kb][1] - A[ka][1]
            aa = max(abs(dX) + abs(dY) * EPS, abs(dY) + abs(dX) * EPS) - 1
            need(aa >= 0, "aa %s %s" % (ka, kb))
            worst.append(("aa", aa))
            if abs(dY) <= d:
                need(abs(dX) >= sig0, "W2 x %s %s" % (ka, kb))
            if abs(dX) <= d:
                need(abs(dY) >= sig0, "W2 y %s %s" % (ka, kb))
    for B in (B14, BP):
        for ka in KEYS:
            for kb in KEYS:
                if ka == kb:
                    continue
                for ax in (0, 1):
                    o = 1 - ax
                    if max(B[ka][2 * o + 1], B[kb][2 * o + 1]) - min(B[ka][2 * o], B[kb][2 * o]) <= d and B[ka][2 * ax + 1] <= B[kb][2 * ax]:
                        need(A[kb][ax] - A[ka][ax] >= sig0, "ch")
                        worst.append(("ch", A[kb][ax] - A[ka][ax] - sig0))
                        nch += 1
    out["n_ch_rows_checked"] = nch
    out["worst"] = min(worst, key=lambda t: t[1])
    return out


def poke_option(T, side, E, boxes, A):
    """Poke disjunction at a non-wall end E where the T square does poke: some window m in 0..4
    must satisfy the rows p, lo, hi and, when exactly four cores are guaranteed to cover the lines
    just outside E (sorted with ordered boxes), lc (m >= 1) and hc (m <= 3).  Returns
    ('m<j>', min slack) or None."""
    z, u, v, w = T["z"], T["u"], T["v"], T["w"]
    ax = 0 if side in "LR" else 1
    o = 1 - ax
    normals = [u, v, (-u[0], -u[1]), (-v[0], -v[1])]
    want = -1 if side in "LB" else 1
    sel = [n for n in normals if (n[ax] > 0 and want == 1) or (n[ax] < 0 and want == -1)]
    need(len(sel) == 2, "extreme vertex normals")
    nlo = [n for n in sel if n[o] < 0]
    nhi = [n for n in sel if n[o] > 0]
    need(len(nlo) == 1 and len(nhi) == 1, "extreme vertex normals 2")
    nlo, nhi = nlo[0], nhi[0]
    # poke-depth condition of the (P) proof: depth < min(a, c) so the line crosses the two edges at the vertex
    # covering cores (own re-derivation of the linked-window hypothesis)
    cov = []
    for k in KEYS:
        b = boxes[k]
        ga, gb = b[2 * ax + 1] - s / 2, b[2 * ax] + s / 2
        if (ga < E <= gb) if side in "LB" else (ga <= E < gb):
            cov.append(k)
    if len(cov) == 4:
        cov.sort(key=lambda k: boxes[k][2 * o])
        if not all(boxes[p][2 * o + 1] <= boxes[q][2 * o] for p, q in zip(cov, cov[1:])):
            cov = None
    else:
        cov = None

    def pt(P):
        return P if ax == 0 else (P[1], P[0])        # P given as (E-coordinate, other-coordinate)
    res = None
    for mw in range(5):
        sl = []
        pz = z[ax] - w / 2 if side in "LB" else z[ax] + w / 2
        sl.append((E - pz) if side in "LB" else (pz - E))                # p: poke
        Plo = pt((E, Q(mw)))
        Phi = pt((E, Q(mw) + gam))
        sl.append(dot(nlo, (Plo[0] - z[0], Plo[1] - z[1])) - HALF)
        sl.append(dot(nhi, (Phi[0] - z[0], Phi[1] - z[1])) - HALF)
        if cov is not None:
            if mw >= 1:
                kc = cov[mw - 1]
                P = pt((E, A[kc][o] + s / 2))
                sl.append(dot(nlo, (P[0] - z[0], P[1] - z[1])) - HALF)
            if mw <= 3:
                kc = cov[mw]
                P = pt((E, A[kc][o] - s / 2))
                sl.append(dot(nhi, (P[0] - z[0], P[1] - z[1])) - HALF)
        if min(sl) >= 0:
            cand = ("m%d" % mw, min(sl), "linked" if cov is not None else "abstract")
            if res is None or cand[1] > res[1]:
                res = cand
    return res


# ------------------------------------------------------------------ controls
def controls(path):
    """Mutations that must be rejected (each for a stated reason).  'rel' = relaxation rows only
    (the actual-packing test is skipped, so the B / pk / tc / aa rows themselves are exercised)."""
    import copy
    P0 = load(path)
    check(P0, verbose=False)
    T0 = P0["T"][0]
    m0 = P0["m"][0]
    c0 = (1 - m0 * m0) / (1 + m0 * m0); a0 = 2 * m0 / (1 + m0 * m0); w0 = c0 + a0
    f0 = w0 - gam * (w0 * w0 - 1)
    muts = []
    P = copy.deepcopy(P0); P["T"][0] = (P["A"]["12"][0], P["A"]["12"][1]); muts.append(("T0 onto core 12", P, True))
    P = copy.deepcopy(P0); P["T"][0] = (P["A"]["12"][0], P["A"]["12"][1]); muts.append(("rel: T0 onto core 12", P, False))
    P = copy.deepcopy(P0); P["T"][1] = P["T"][0]; muts.append(("T1 onto T0", P, True))
    P = copy.deepcopy(P0); P["m"][0] = r - Q(1, 2 ** 40); muts.append(("m0 just below r", P, True))
    P = copy.deepcopy(P0); P["m"][1] = M + Q(1, 10 ** 9); muts.append(("m1 above M", P, True))
    P = copy.deepcopy(P0); a = P["A"]["21"]; P["A"]["21"] = (a[0], s + d + s / 2 + Q(1, 10 ** 6), a[2]); muts.append(("core 21 just above its Fix range", P, True))
    P = copy.deepcopy(P0); a = P["A"]["00"]; P["A"]["00"] = (Q(1, 2) - Q(1, 10 ** 6), a[1], a[2]); muts.append(("A00 through the wall", P, True))
    P = copy.deepcopy(P0); P["cells"] = ["0202", "0101"]; muts.append(("cells swapped", P, True))
    P = copy.deepcopy(P0); a = P["A"]["00"]; P["A"]["00"] = (a[0], a[1], Q(1, 100)); muts.append(("A00 tilt > 1/64", P, True))
    P = copy.deepcopy(P0); P["T"][0] = (2 * s + d - f0 / 2 + Q(1, 10 ** 4), T0[1]); muts.append(("rel: T0 fat interval crosses 2s+d (B3 label 1)", P, False))
    P = copy.deepcopy(P0); P["T"][0] = (T0[0], s + iota + f0 / 2 - Q(1, 10 ** 4)); muts.append(("rel: T0 fat y-interval below e_L (B2)", P, False))
    P = copy.deepcopy(P0); a = P["A"]["01"]; b = P["A"]["00"]; P["A"]["01"] = (b[0] + Q(1, 100), b[1] + 1 - Q(1, 10 ** 3), a[2]); muts.append(("rel: cores 00/01 closer than S1 allows", P, False))
    bad = 0
    for name, P, pk in muts:
        try:
            check(P, verbose=False, packing=pk)
            print("  CONTROL NOT REJECTED:", name)
            bad += 1
        except Fail as e:
            print("  rejected:", name, "->", str(e))
    if bad:
        raise SystemExit("RES CONTROLS FAIL")
    print("RES CONTROLS PASS", path.split("/")[-1])


def main(argv):
    if argv and argv[0] == "--controls":
        for p in argv[1:]:
            controls(p)
        return
    need(len(argv) >= 1, "usage")
    for p in argv:
        P = load(p)
        o = check(P)
        pk = {("J:W+" if k[0] else "J:W14") + ("/cov:W+" if k[1] else "/cov:W14") + ":T%d:%s" % (k[2], k[3]): (v[0], float(v[1])) + tuple(v[2:]) for k, v in o["pk"].items()}
        pokes = {k: v for k, v in pk.items() if v[0] != "np"}
        print("OK %s signs %s m %s min_gap %.6f worst %s %.6f ch_rows %d pokes %s" % (
            p.split("/")[-1], P["signs"], [str(x) for x in P["m"]], float(o["packing_min_gap"]),
            o["worst"][0], float(o["worst"][1]), o["n_ch_rows_checked"], pokes if pokes else "none"))
    print("RES WIDE CHECK PASS")


if __name__ == "__main__":
    main(sys.argv[1:])
