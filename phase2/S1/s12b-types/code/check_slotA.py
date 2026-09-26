"""p2-s12b-types checker A for SLOT-CONFINEMENT at rho = 3/100 (adapted from a4b check_exact.py, phase1/A/a4b-slot-exact;
changes: parameters rho and dL (container [0, U_hi + dL]); 4-region = {16 cx + 19 cy > 71, cy > 27/20} with the EXACT
hull diameter (combin2); stage 5 claims for squares 2 and 13 (and SAT validity of (4,8)); STRUT-4 and (4,16) are only
reported (they are the subject of p2-s12a-strut4).
Original docstring:
a4b-slot-exact LAYER 2: rigorous checker (python-flint arb, prec 128; exact dyadic cell data; exact integers
for all combinatorics).  Re-verifies every decision of search_bb.py / search_slot.py and then proves the
per-cell hypotheses of STRUT (squares 4, 13), SHELF-midpoint (square 2) and SAT-branch validity.

Geometric facts used (proved in slot_exact.tex):
 (F1) SAT, support form.  Unit squares A, B (centres a_A, a_B, angles th_A, th_B); d = a_B - a_A, phi = th_B - th_A,
      w(phi) = (|cos phi| + |sin phi|)/2.  The edge line m of owner o separates iff
         G_{o,m} = n_{o,m} . (a_other - a_o) - 1/2 - w(phi) >= 0,
      and the interiors are disjoint iff max over the 8 lines of G >= 0.
 (F2) |n(th) - n(th')| <= |th - th'|;  w is (sqrt2/2)-Lipschitz;  the max of a linear form over a box is attained
      at the centre plus the l1-weighted half widths; the farthest point of a box D from 0 has norm
      sqrt((|dx_c|+r_x)^2 + (|dy_c|+r_y)^2).
 (F3) Centres of interior-disjoint unit squares are >= 1 apart; a unit square in [0,L]^2 has its centre in
      [w(th), L - w(th)]^2.
Usage: python check_slotA.py cert_bb_<tag>.npz cert_slot_<tag>.npz <rho e.g. 3/100> <dL e.g. 1/1000> [--tamper-bb]
Exit code 0 iff every check passes."""
import numpy as np, sys, json, time, hashlib, os
from flint import arb, fmpq, ctx
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "inputs"))
import e1arb
from e1arb import SQ, CORE, U_hi
import combin2 as combin
from combin2 import S, TH0

ctx.prec = 128
t00 = time.time()
fbb, fslot, rho_s, dL_s = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
TAMPER = "--tamper-bb" in sys.argv
from fractions import Fraction
_F = Fraction(rho_s); RHOQ = fmpq(_F.numerator, _F.denominator)
_G = Fraction(dL_s); DLQ = fmpq(_G.numerator, _G.denominator)
RHO = arb(RHOQ)
HALF = arb(fmpq(1, 2))
SQ2H = arb(2).sqrt() / 2
LMAX = arb(U_hi + DLQ)                  # >= U + dL
PI = arb.pi()
report = {"rho": rho_s, "dL": dL_s, "files": {}}
for f in (fbb, fslot):
    if f != "none":
        report["files"][f] = hashlib.sha256(open(f, "rb").read()).hexdigest()
FAIL = []


def fail(msg):
    FAIL.append(msg)
    print("FAIL:", msg, flush=True)


def ex(n, den=S):
    return arb(fmpq(int(n), den))


_cs = {}


def cs(t2):
    """cos, sin of the dyadic angle t2/(2S) (t2 = t0+t1 in units 2^-16)"""
    v = _cs.get(t2)
    if v is None:
        a = ex(t2, 2 * S)
        v = (a.cos(), a.sin())
        _cs[t2] = v
    return v


class Core:
    pass


CD = {}
for i in CORE:
    c = Core(); c.x, c.y, c.c, c.s, c.th = SQ[i]["x"], SQ[i]["y"], SQ[i]["c"], SQ[i]["s"], SQ[i]["th"]
    c.ac, c.as_ = abs(c.c), abs(c.s)
    CD[i] = c
_wc = {}


def wcore(t2, i):
    k = (t2, i)
    v = _wc.get(k)
    if v is None:
        cq, sq = cs(t2); C = CD[i]
        cph = cq * C.c + sq * C.s; sph = sq * C.c - cq * C.s     # cos, sin of (t - th_C)
        v = (abs(cph) + abs(sph)) / 2
        _wc[k] = v
    return v


def cell_parts(cell):
    x0, x1, y0, y1, t0, t1 = [int(v) for v in cell]
    return (ex(x0 + x1, 2 * S), fmpq(x1 - x0, 2 * S), ex(y0 + y1, 2 * S), fmpq(y1 - y0, 2 * S), t0 + t1, fmpq(t1 - t0, 2 * S))


def core_overlap(cell, i):
    """True if for all poses in cell and all poses of core square i within rho of E1 the interiors intersect"""
    xc, hx, yc, hy, t2, ht = cell_parts(cell)
    C = CD[i]
    rx = arb(hx + RHOQ); ry = arb(hy + RHOQ); hta = arb(ht)
    dx = xc - C.x; dy = yc - C.y
    Dn = ((abs(dx) + rx) ** 2 + (abs(dy) + ry) ** 2).sqrt()
    if Dn < 1:
        return True
    AC = (abs(C.c * dx + C.s * dy) + C.ac * rx + C.as_ * ry).max(abs(C.c * dy - C.s * dx) + C.as_ * rx + C.ac * ry) + RHO * Dn
    cq, sq = cs(t2)
    AQ = (abs(cq * dx + sq * dy) + abs(cq) * rx + abs(sq) * ry).max(abs(cq * dy - sq * dx) + abs(sq) * rx + abs(cq) * ry) + hta * Dn
    wl = wcore(t2, i) - SQ2H * (hta + RHO)
    return (AC.max(AQ) - HALF - wl) < 0


def container_out(cell):
    xc, hx, yc, hy, t2, ht = cell_parts(cell)
    cq, sq = cs(t2)
    wl = (abs(cq) + abs(sq)) / 2 - SQ2H * arb(ht)
    return bool((xc + hx - wl < 0) or (xc - hx + wl > LMAX) or (yc + hy - wl < 0) or (yc - hy + wl > LMAX))


def rows(A):
    return {tuple(r) for r in A.tolist()}


def children(C):
    x0, x1, y0, y1, t0, t1 = C.T
    xm, ym, tm = (x0 + x1) // 2, (y0 + y1) // 2, (t0 + t1) // 2
    out = []
    for (a, b) in ((x0, xm), (xm, x1)):
        for (c, d) in ((y0, ym), (ym, y1)):
            for (e, f) in ((t0, tm), (tm, t1)):
                out.append(np.stack([a, b, c, d, e, f], 1))
    return np.concatenate(out) if len(C) else np.zeros((0, 6), np.int64)


# ---------------------------------------------------------------- stage 1: tree + exclusions
def stage1():
    d = np.load(fbb); L = int(d["maxlev"])
    assert Fraction(str(d["rho"])) == _F, "rho mismatch"
    assert Fraction(str(d["dL"])) == _G, "dL mismatch"
    h = 8192
    xs = np.arange(32768, 278528, h); ts = np.arange(-65536, 40960, h)     # x,y in [1/2,17/4], th in [-1,5/8]
    assert 32768 == S // 2 and 278528 == 17 * S // 4 and 40960 == 5 * S // 8
    assert U_hi + DLQ - fmpq(1, 2) < fmpq(17, 4) and 5 / 8 + 1 > float(PI.mid()) / 2
    X, Y, T = np.meshgrid(xs, xs, ts, indexing="ij")
    expect = np.stack([X.ravel(), X.ravel() + h, Y.ravel(), Y.ravel() + h, T.ravel(), T.ravel() + h], 1).astype(np.int64)
    kept = []; nex = {"container": 0, "core": 0}; nchk = 0
    tampered = False
    for lev in range(L + 1):
        cells, st, wit = d["cells%d" % lev], d["st%d" % lev].copy(), d["wit%d" % lev]
        if rows(cells) != rows(expect) or len(cells) != len(expect):
            fail("stage1: level %d cell set differs from the regenerated subdivision" % lev); return None
        if TAMPER and not tampered:
            # negative control: declare the kept cell containing the E1 pose of square 13 as excluded by core 3
            p = (float(SQ[13]["x"].mid()), float(SQ[13]["y"].mid()), float((SQ[13]["th"] - PI / 2).mid()))
            m = np.nonzero((cells[:, 0] <= p[0] * S) & (p[0] * S <= cells[:, 1]) & (cells[:, 2] <= p[1] * S) & (p[1] * S <= cells[:, 3])
                           & (cells[:, 4] <= p[2] * S) & (p[2] * S <= cells[:, 5]) & ((st == 1) | (st == 3)))[0]
            if len(m):
                st[m[0]] = 0; wit = wit.copy(); wit[m[0]] = 3; tampered = True
                print("TAMPER: cell", cells[m[0]].tolist(), "marked excluded by core 3", flush=True)
        if lev == L and (st == 2).any():
            fail("stage1: split cells at last level"); return None
        if not np.isin(st, [0, 1, 2, 3]).all():
            fail("stage1: unknown status code at level %d" % lev); return None
        for n in np.nonzero(st == 0)[0]:
            w = int(wit[n]); nchk += 1
            if w == 100:
                ok = container_out(cells[n]); nex["container"] += 1
            elif w in CD:
                ok = core_overlap(cells[n], w); nex["core"] += 1
            else:
                ok = False
            if not ok:
                fail("stage1: exclusion witness not verified: level %d cell %s witness %d" % (lev, cells[n].tolist(), w))
                if len(FAIL) > 20: return None
        kept.append(cells[(st == 1) | (st == 3)])
        expect = children(cells[st == 2])
        print("  stage1 level %d: %d cells, %d exclusions verified so far (%.1fs)" % (lev, len(cells), nchk, time.time() - t00), flush=True)
    if len(expect):
        fail("stage1: children after last level"); return None
    K = np.concatenate(kept)
    report["stage1"] = dict(levels=L + 1, exclusions_verified=nchk, **nex, kept=int(len(K)), PASS=not FAIL)
    return K


# ---------------------------------------------------------------- pair test for arc consistency
def pair_overlap(A, B):
    xa, hxa, ya, hya, ta2, hta = cell_parts(A)
    xb, hxb, yb, hyb, tb2, htb = cell_parts(B)
    dx = xb - xa; dy = yb - ya; rx = arb(hxa + hxb); ry = arb(hya + hyb)
    Dn = ((abs(dx) + rx) ** 2 + (abs(dy) + ry) ** 2).sqrt()
    if Dn < 1:
        return True
    ca, sa = cs(ta2); cb, sb = cs(tb2)
    Aa = (abs(ca * dx + sa * dy) + abs(ca) * rx + abs(sa) * ry).max(abs(ca * dy - sa * dx) + abs(sa) * rx + abs(ca) * ry) + arb(hta) * Dn
    Ab = (abs(cb * dx + sb * dy) + abs(cb) * rx + abs(sb) * ry).max(abs(cb * dy - sb * dx) + abs(sb) * rx + abs(cb) * ry) + arb(htb) * Dn
    cph = cb * ca + sb * sa; sph = sb * ca - cb * sa
    wl = (abs(cph) + abs(sph)) / 2 - SQ2H * arb(hta + htb)
    return (Aa.max(Ab) - HALF - wl) < 0


RES = {"2": (512, 512), "13": (512, 512), "4": (512, 512), "9": (1024, 1024)}
MAXL = 6


def enc(B):
    return (B[:, 0] << 42) | (B[:, 1] << 21) | B[:, 2]


def stage2_4(K):
    K4, KP = combin.split_regions(K)
    ok4, dd, nh = combin.hull_diam_ok(K4)
    occ = combin.grid_cover(KP)
    okc, comps, info = combin.clusters(occ)
    report["stage2"] = dict(cells4=int(len(K4)), hull_diam=dd, hull_vertices=nh, diam_lt_1=bool(ok4), cellsP=int(len(KP)), **info, PASS=bool(ok4 and okc))
    print("  stage2/3:", report["stage2"], flush=True)
    if not (ok4 and okc):
        fail("stage2/3: capacity or cluster test failed"); return None
    cand = {"2": combin.candidates(KP, occ, comps[0]), "9": combin.candidates(KP, occ, comps[1]),
            "13": combin.candidates(KP, occ, comps[2]), "4": K4}
    BINS = {s: combin.to_bins(cand[s], *RES[s]) for s in cand}
    # every candidate cell must be covered by bins of its label: independent exact re-check.  A closed cell
    # [x0,x1]x[y0,y1]x[t0,t1] is covered by the closed bins with indices floor(x0/b)..ceil(x1/b)-1 (same in y, t);
    # all of them must be present in BINS[s].
    ncov = 0
    for s in BINS:
        bxy, bt = RES[s]
        Kc = cand[s]
        lo = np.stack([Kc[:, 0] // bxy, Kc[:, 2] // bxy, (Kc[:, 4] - TH0) // bt], 1)
        hi = np.stack([-((-Kc[:, 1]) // bxy) - 1, -((-Kc[:, 3]) // bxy) - 1, -((-(Kc[:, 5] - TH0)) // bt) - 1], 1)
        eb = np.sort(enc(BINS[s]))
        span = hi - lo + 1
        for di in range(int(span[:, 0].max())):
            for dj in range(int(span[:, 1].max())):
                for dk in range(int(span[:, 2].max())):
                    m = (di < span[:, 0]) & (dj < span[:, 1]) & (dk < span[:, 2])
                    q = enc(np.stack([lo[m, 0] + di, lo[m, 1] + dj, lo[m, 2] + dk], 1))
                    p_ = np.searchsorted(eb, q)
                    if not ((p_ < len(eb)) & (eb[np.minimum(p_, len(eb) - 1)] == q)).all():
                        fail("stage3: bins of %s do not cover the candidate cells" % s); return None
                    ncov += int(m.sum())
    report["stage3_bin_cover_checks"] = ncov
    report["stage3_bins"] = {s: int(len(v)) for s, v in BINS.items()}
    c = np.load(fslot)
    nst = int(c["nsteps"]); npairs = 0; nrem = 0
    for k in range(nst):
        a, b = str(c["a%d" % k]), str(c["b%d" % k])
        rem, wa, wl, wk = c["rem%d" % k], c["wa%d" % k], c["wl%d" % k], c["wk%d" % k]
        cur_a, cur_b = BINS[a], BINS[b]
        # removed bins must be current bins of a
        ea = enc(cur_a); er = enc(rem)
        pos = np.searchsorted(ea, er) if len(ea) else np.zeros(len(er), int)
        sorted_ok = (np.diff(ea) > 0).all()
        if not sorted_ok or not (pos < len(ea)).all() or not (ea[np.minimum(pos, len(ea) - 1)] == er).all():
            fail("stage4 step %d: removed bins not in current set of %s" % (k, a)); return None
        # coverage of the current b set by the witness nodes of every removed bin (disjoint dyadic nodes, counts add up)
        nb = len(cur_b)
        codes = []; cnts = []
        for l in range(MAXL + 1):
            u, cn = np.unique(cur_b >> l, axis=0, return_counts=True)
            codes.append(enc(u) + (l << 60)); cnts.append(cn)
        allc = np.concatenate(codes); allcnt = np.concatenate(cnts)
        o = np.argsort(allc); allc, allcnt = allc[o], allcnt[o]
        wcode = enc(wk) + (wl.astype(np.int64) << 60)
        p = np.searchsorted(allc, wcode)
        valid = (p < len(allc)) & (allc[np.minimum(p, len(allc) - 1)] == wcode)
        if not valid.all():
            fail("stage4 step %d: witness node without current %s-bins" % (k, b)); return None
        wid = p   # index of node in allc
        tot = np.bincount(wa, weights=allcnt[wid], minlength=len(rem))
        if not (tot == nb).all():
            fail("stage4 step %d: witness counts do not add up to |current %s| for %d bins" % (k, b, int((tot != nb).sum()))); return None
        pk = wa.astype(np.int64) * len(allc) + wid
        if len(np.unique(pk)) != len(pk):
            fail("stage4 step %d: duplicate witness nodes" % k); return None
        pks = np.sort(pk)
        for up in range(1, MAXL + 1):   # no witness node may have an ancestor in the same witness set
            m = wl + up <= MAXL
            if not m.any():
                continue
            anc = enc(wk[m] >> up) + ((wl[m].astype(np.int64) + up) << 60)
            pa_ = np.searchsorted(allc, anc)
            okn = (pa_ < len(allc)) & (allc[np.minimum(pa_, len(allc) - 1)] == anc)
            key = wa[m].astype(np.int64)[okn] * len(allc) + pa_[okn]
            q = np.searchsorted(pks, key)
            if ((q < len(pks)) & (pks[np.minimum(q, len(pks) - 1)] == key)).any():
                fail("stage4 step %d: nested witness nodes" % k); return None
        # arb verification of every (removed bin, witness node) certain overlap
        RA = combin.bin_boxes(rem, 0, *RES[a]).tolist()
        NBa = np.zeros((len(wa), 6), np.int64)
        for l in range(MAXL + 1):
            mm = wl == l
            if mm.any():
                NBa[mm] = combin.bin_boxes(wk[mm], l, *RES[b])
        CHK = 1_000_000          # chunked conversion to Python lists (memory; same checks, same order)
        for c0 in range(0, len(wa), CHK):
            NBl = NBa[c0:c0 + CHK].tolist(); wal = wa[c0:c0 + CHK].tolist()
            for jj in range(len(wal)):
                if not pair_overlap(RA[wal[jj]], NBl[jj]):
                    j = c0 + jj
                    fail("stage4 step %d: pair overlap not verified (%s bin %s vs %s node l=%d %s)" % (k, a, rem[wa[j]].tolist(), b, wl[j], wk[j].tolist()))
                    return None
        npairs += len(wa); nrem += len(rem)
        keep = np.ones(len(cur_a), bool); keep[pos] = False
        BINS[a] = cur_a[keep]
        print("  stage4 step %d %s<-%s: removed %d verified with %d witness pairs (%.1fs)" % (k, a, b, len(rem), len(wa), time.time() - t00), flush=True)
    for s in BINS:
        if not np.array_equal(BINS[s], c["final_" + s]):
            fail("stage4: final set of %s differs from certificate" % s)
    report["stage4"] = dict(steps=nst, removed_bins=nrem, witness_pairs_verified=npairs, final={s: int(len(v)) for s, v in BINS.items()}, PASS=not FAIL)
    return BINS


# ---------------------------------------------------------------- stage 5: per-bin hypotheses
TB = SQ[0]["th"]
TIGHT = {("2", 6): [("Q", PI / 2), ("C", -PI / 2)],
         ("13", 3): [("C", TB - PI / 2), ("Q", TB + PI / 2)],
         ("13", 12): [("Q", TB - PI / 2)],
         ("4", 8): [("C", TB - PI / 2), ("Q", TB + PI / 2)],
         ("4", 16): [("Q", TB - PI / 2)]}
E1IDX = {"2": 2, "13": 13, "4": 4}
# claimed by this certificate; the others are only reported (square 4: subject of p2-s12a-strut4)
CLAIM_SAT = {("2", 6), ("13", 3), ("13", 12), ("4", 8)}
CLAIM_STRUT = {"13"}


def angred(a):
    """reduce an arb angle to (-pi, pi] using the float midpoint to choose the multiple of 2 pi"""
    k = round(float(a.mid()) / (2 * float(PI.mid())))
    return a - 2 * k * PI


def line_G_ub(owner, m, Qbox, i, qpose=None):
    """rigorous upper bound ball of G for line m of owner ('Q' slot square in Qbox, or 'C' core square i)"""
    xc, hx, yc, hy, t2, ht = Qbox
    C = CD[i]
    rx = arb(hx + RHOQ); ry = arb(hy + RHOQ); hta = arb(ht)
    dx = xc - C.x; dy = yc - C.y          # d = a_Q - a_C
    Dn = ((abs(dx) + rx) ** 2 + (abs(dy) + ry) ** 2).sqrt()
    wl = wcore(t2, i) - SQ2H * (hta + RHO)
    if owner == "C":
        ang = C.th + m * PI / 2
        n = (ang.cos(), ang.sin())
        lin = n[0] * dx + n[1] * dy + abs(n[0]) * rx + abs(n[1]) * ry + RHO * Dn
    else:
        ang = ex(t2, 2 * S) + m * PI / 2
        n = (ang.cos(), ang.sin())
        lin = -(n[0] * dx + n[1] * dy) + abs(n[0]) * rx + abs(n[1]) * ry + hta * Dn
    return lin - HALF - wl, ang


def is_designated(owner, ang, halfw, tight):
    for (o, a) in tight:
        if o == owner:
            dlt = abs(angred(ang - a))
            if dlt + halfw < PI / 4:
                return True
            if not (dlt - halfw > PI / 4):
                raise RuntimeError("ambiguous line identification")
    return False


def stage5(BINS):
    out = {}
    allok = True
    # (a) SAT-branch validity per bin, plus negative control at E1 (designated lines are E1-tight, others not)
    for (s, i), tight in TIGHT.items():
        B = combin.bin_boxes(BINS[s], 0, *RES[s])
        nbad = 0
        for cell in B:
            Qb = cell_parts(cell)
            for owner in ("C", "Q"):
                for m in range(4):
                    G, ang = line_G_ub(owner, m, Qb, i)
                    hw = RHO if owner == "C" else arb(Qb[5])
                    if is_designated(owner, ang, hw, tight):
                        continue
                    if not (G < 0):
                        nbad += 1
        # negative control at the exact E1 pose (point box, rho = 0): designated lines have G = 0, others G < 0
        j = E1IDX[s]
        e1 = SQ[j]
        th = e1["th"] - (PI / 2 if s != "2" else 0)
        nt = 0; nn = 0
        for owner in ("C", "Q"):
            for m in range(4):
                C = CD[i]
                d = (e1["x"] - C.x, e1["y"] - C.y)
                ph = th - C.th
                w = (abs(ph.cos()) + abs(ph.sin())) / 2
                ang = (C.th if owner == "C" else th) + m * PI / 2
                n = (ang.cos(), ang.sin())
                G = (n[0] * d[0] + n[1] * d[1]) * (1 if owner == "C" else -1) - HALF - w
                des = is_designated(owner, ang, arb(0), tight)
                if des:
                    nt += 1
                    if not (abs(G) < fmpq(1, 10 ** 25)):
                        allok = False; fail("negctl: designated line %s,%d of pair %s-%d is not E1-tight" % (owner, m, s, i))
                else:
                    nn += 1
                    if not (G < 0):
                        allok = False; fail("negctl: non-designated line %s,%d of pair %s-%d not strictly failing at E1" % (owner, m, s, i))
        out["SATvalid_%s-%d" % (s, i)] = dict(bins=int(len(B)), bins_lines_undecided=nbad, e1_tight_lines=nt, e1_nontight=nn,
                                             claimed=(s, i) in CLAIM_SAT)
        if nbad and (s, i) in CLAIM_SAT:
            allok = False; fail("stage5: SAT validity undecided for pair %s-%d (%d line-bins)" % (s, i, nbad))
    # (b) STRUT-A per bin for S=4 (H=8,K=16) and S=13 (H=3,K=12):  tan(|phi|/2) <= 1/2 - |beta|
    for s, H, Kk in (("4", 8, 16), ("13", 3, 12)):
        B = combin.bin_boxes(BINS[s], 0, *RES[s])
        CH, CK = CD[H], CD[Kk]
        # corner P = P_{K,1} = a_K + (-u_K + v_K)/2 at E1; displacement per component <= rho + (sqrt2/2) rho
        P = (CK.x + (-CK.c - CK.s) / 2, CK.y + (-CK.s + CK.c) / 2)
        rP = RHO * (1 + SQ2H)
        uB = (TB.cos(), TB.sin())
        slack_min = None; mu_min = None; phimax = arb(0); blo = None; bhi = None; nfail = 0
        ulo = uhi = None
        for cell in B:
            xc, hx, yc, hy, t2, ht = cell_parts(cell)
            thc = ex(t2, 2 * S)
            k = round(float((TB - thc).mid()) / (float(PI.mid()) / 2))
            thS = thc + k * PI / 2
            phic = thS - CH.th
            phiub = abs(phic) + arb(ht) + RHO
            if not (phiub < PI / 4):
                nfail += 1; continue
            uS = (thS.cos(), thS.sin())
            dx = P[0] - xc; dy = P[1] - yc
            rx = arb(hx) + rP; ry = arb(hy) + rP
            Dn = ((abs(dx) + rx) ** 2 + (abs(dy) + ry) ** 2).sqrt()
            bc = uS[0] * dx + uS[1] * dy
            eb = abs(uS[0]) * rx + abs(uS[1]) * ry + arb(ht) * Dn
            babs = abs(bc) + eb
            mu = HALF - babs
            slack = mu - (phiub / 2).tan()
            if not (slack >= 0):
                nfail += 1
            lo_s = float((slack - 0).lower().mid()) if False else float(slack.mid() - slack.rad())
            slack_min = lo_s if slack_min is None else min(slack_min, lo_s)
            mlo = float(mu.mid() - mu.rad()); mu_min = mlo if mu_min is None else min(mu_min, mlo)
            phimax = phimax.max(phiub)
            b_lo = float((bc - eb).mid() - (bc - eb).rad()); b_hi = float((bc + eb).mid() + (bc + eb).rad())
            blo = b_lo if blo is None else min(blo, b_lo); bhi = b_hi if bhi is None else max(bhi, b_hi)
            us = uB[0] * (xc - CH.x) + uB[1] * (yc - CH.y)
            e_u = abs(uB[0]) * arb(hx) + abs(uB[1]) * arb(hy)
            a_ = float((us - e_u).mid() - (us - e_u).rad()); b_ = float((us + e_u).mid() + (us + e_u).rad())
            ulo = a_ if ulo is None else min(ulo, a_); uhi = b_ if uhi is None else max(uhi, b_)
        out["STRUT_A_%s" % s] = dict(bins=int(len(B)), bins_failing=nfail, min_slack_lower=slack_min, min_mu_lower=mu_min,
                                    phi_abs_max_deg_upper=float((phimax * 180 / PI).mid() + (phimax * 180 / PI).rad()),
                                    beta_range=[blo, bhi], uS_range_E1frame=[ulo, uhi], claimed=s in CLAIM_STRUT)
        if nfail and s in CLAIM_STRUT:
            allok = False; fail("stage5: STRUT-A fails on %d bins of %s" % (nfail, s))
        # case (B) prerequisites: |f| <= 1/2 and h >= 1/2 for all core poses within rho (natural interval extension)
        thH = arb(CH.th.mid(), CH.th.rad() + RHO.mid() + RHO.rad())
        thK = arb(CK.th.mid(), CK.th.rad() + RHO.mid() + RHO.rad())
        aH = (arb(CH.x.mid(), CH.x.rad() + RHO.mid() + RHO.rad()), arb(CH.y.mid(), CH.y.rad() + RHO.mid() + RHO.rad()))
        aK = (arb(CK.x.mid(), CK.x.rad() + RHO.mid() + RHO.rad()), arb(CK.y.mid(), CK.y.rad() + RHO.mid() + RHO.rad()))
        cK, sK = thK.cos(), thK.sin()
        PP = (aK[0] + (-cK - sK) / 2, aK[1] + (-sK + cK) / 2)
        cH, sH = thH.cos(), thH.sin()
        f = cH * (PP[0] - aH[0]) + sH * (PP[1] - aH[1])
        hh = sH * (PP[0] - aH[0]) - cH * (PP[1] - aH[1])
        okB = bool(abs(f) < HALF) and bool(hh > HALF)
        out["STRUT_B_prereq_%s" % s] = dict(f=[float(f.mid() - f.rad()), float(f.mid() + f.rad())], h=[float(hh.mid() - hh.rad()), float(hh.mid() + hh.rad())], PASS=okB,
                                            claimed=s in CLAIM_STRUT)
        if not okB and s in CLAIM_STRUT:
            allok = False; fail("stage5: STRUT case-B prerequisites fail for %s" % s)
    # (c) SHELF midpoint hypothesis per bin of square 2: |x(M6) - x2| <= (cos phi2 - |sin phi2|)/2, |phi2| < pi/4
    B = combin.bin_boxes(BINS["2"], 0, *RES["2"])
    C6 = CD[6]
    xm_lo = C6.x - RHO - RHO.sin() / 2      # x(M6) = x6 + sin(psi)/2, |psi| <= rho (psi = theta_6, E1 value 0)
    xm_hi = C6.x + RHO + RHO.sin() / 2
    assert (C6.th).contains(0) and abs(C6.th) < fmpq(1, 10 ** 30)
    marg = None; nfail = 0; tmax = arb(0)
    for cell in B:
        x0, x1, y0, y1, t0, t1 = [int(v) for v in cell]
        tm = arb(fmpq(max(abs(t0), abs(t1)), S))
        if not (tm < PI / 4):
            nfail += 1; continue
        half = (tm.cos() - tm.sin()) / 2
        dev = (xm_hi - ex(x0)).max(ex(x1) - xm_lo)
        mg = half - dev
        if not (mg >= 0):
            nfail += 1
        v = float(mg.mid() - mg.rad()); marg = v if marg is None else min(marg, v)
        tmax = tmax.max(tm)
    out["SHELF_mid_2"] = dict(bins=int(len(B)), bins_failing=nfail, min_margin_lower=marg,
                              x2_range=[float(B[:, 0].min() / S), float(B[:, 1].max() / S)], y2_range=[float(B[:, 2].min() / S), float(B[:, 3].max() / S)],
                              theta2_abs_max_deg=float((tmax * 180 / PI).mid() + (tmax * 180 / PI).rad()))
    if nfail:
        allok = False; fail("stage5: SHELF hypothesis fails on %d bins" % nfail)
    B9 = combin.bin_boxes(BINS["9"], 0, *RES["9"])
    out["square9_centre_box"] = [float(B9[:, 0].min() / S), float(B9[:, 1].max() / S), float(B9[:, 2].min() / S), float(B9[:, 3].max() / S)]
    out["PASS"] = allok
    report["stage5"] = out
    for k, v in out.items():
        print("  stage5", k, v, flush=True)
    return allok


if __name__ == "__main__":
    K = stage1()
    ok = K is not None and not FAIL
    if ok:
        BINS = stage2_4(K)
        ok = BINS is not None and not FAIL
        if ok:
            report["final_bins"] = {s: BINS[s].tolist() for s in BINS} if "--dump-bins" in sys.argv else None
            ok = stage5(BINS) and not FAIL
            np.savez_compressed(fslot.replace("cert_slot_", "final_bins_"), **{"b" + s: BINS[s] for s in BINS})
    report["FAIL"] = FAIL
    report["PASS"] = bool(ok)
    report["seconds"] = round(time.time() - t00, 1)
    tag = (fslot if fslot != "none" else fbb.replace("cert_bb_", "bbonly_")).replace("cert_slot_", "").replace(".npz", "") + ("_TAMPER" if TAMPER else "")
    json.dump(report, open("checkA_%s.json" % tag, "w"), indent=1, default=str)
    print("RESULT", "PASS" if ok else "FAIL", "(%.1fs)" % (time.time() - t00))
    sys.exit(0 if ok else 1)
