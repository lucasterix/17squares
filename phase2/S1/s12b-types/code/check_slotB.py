"""p2-s12b-types checker B for SLOT-CONFINEMENT at rho = 3/100 (adapted from a4b check2_vertex.py, phase1/A/a4b-slot-exact;
changes: parameters rho and dL (container [0, U_hi + dL]); OWN implementation of the oblique 4-region
{16 cx + 19 cy > 71, cy > 27/20} and of the exact diameter of the 4-region centre set (all box corners, extreme points
per row, then Jarvis-march hull and brute-force diameter, all in Python integers); stage-5 claims for squares 2 and 13
and pair (4,8) only (STRUT-4 and (4,16) are reported, not claimed).  Imports none of check_slotA/combin2/e1arb/fsearch.
Original docstring:
a4b-slot-exact: SECOND, independent checker (arb natural interval extension, vertex form of SAT).

Independent of check_exact.py / combin.py / e1arb.py (imports none of them):
  * own E1 loader (Horner in arb on the exact K-coefficients, t0 from the exact isolating interval);
  * the overlap criterion is the plain SAT lemma (local_e1 Lemma 2.1): interiors intersect if the centres are
    < 1 apart, or if for each of the 8 edge lines some vertex of the other square is certainly on the wrong side;
    evaluated by natural interval extension (arb balls for x, y, theta of both squares, cos/sin of balls);
    if undecided, the 6-D product box is bisected (widest coordinate) up to MAXDEPTH times;
  * tree regeneration, capacity, triangles (Python-int bitsets), components (BFS), bins, Morton-range coverage
    of the arc-consistency witnesses are all re-implemented.
Checks: stage 1 exclusions, stage 2-3 capacity/clusters, stage 4 (all witness pairs, or a deterministic sample if
--sample N is given), stage 5 SAT validity / STRUT / SHELF per final bin (vertex form, own formulas).
Usage: python check_slotB.py <tag e.g. r0.03_L4> <rho e.g. 3/100> <dL e.g. 1/1000> [--sample N] [--part k/K]
(run in the data directory; reads cert_bb_<tag>.npz and cert_slot_<tag>.npz)"""
import sys, json, time, hashlib
from fractions import Fraction
import numpy as np
from flint import arb, fmpq, ctx

ctx.prec = 128
t00 = time.time()
tag, rho_s, dL_s = sys.argv[1], sys.argv[2], sys.argv[3]
SAMPLE = int(sys.argv[sys.argv.index("--sample") + 1]) if "--sample" in sys.argv else 0
PART = tuple(int(v) for v in sys.argv[sys.argv.index("--part") + 1].split("/")) if "--part" in sys.argv else (0, 1)
_F = Fraction(rho_s); RQ = fmpq(_F.numerator, _F.denominator)
_G = Fraction(dL_s); DLQ = fmpq(_G.numerator, _G.denominator)
SU = 65536
HALF = arb(fmpq(1, 2))
PI = arb.pi()
MAXDEPTH = 10
FAIL = []
REP = {"tag": tag, "rho": rho_s, "dL": dL_s, "part": PART, "sample": SAMPLE}


def fail(m):
    FAIL.append(m); print("FAIL:", m, flush=True)


# ------------------------------------------------------------------ own E1 loader
E1PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
raw = open(E1PATH, "rb").read()
assert hashlib.sha256(raw).hexdigest() == "c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b"
DJ = json.loads(raw)


def fq(s):
    f = Fraction(s)
    return fmpq(f.numerator, f.denominator)


ia, ib = (fq(v) for v in DJ["t0_isolating_interval"])
PTc = [fmpq(c) for c in DJ["P_t_desc"]]


def hor_q(c, x):
    r = fmpq(0)
    for a in c:
        r = r * x + a
    return r


assert hor_q(PTc, ia) < 0 < hor_q(PTc, ib)
T0 = arb((ia + ib) / 2, (ib - ia) / 2)


def kv(coeffs):
    r = arb(0)
    for c in reversed(coeffs):
        r = r * T0 + fq(c)
    return r


E = {}
for rec in DJ["squares"]:
    E[rec["i"]] = (kv(rec["x"]), kv(rec["y"]), arb.atan2(kv(rec["sin"]), kv(rec["cos"])))
UA, UB_ = (fq(v) for v in DJ["U_isolating_interval"])
LMAXQ = UB_ + DLQ
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]


def qbounds(a):
    """exact rational outer bounds of an arb ball"""
    m, e = a.mid().man_exp(); mq = fmpq(m) * (fmpq(2) ** e if e >= 0 else fmpq(1, 2 ** (-e)))
    r = a.rad()
    if r.is_zero():
        rq = fmpq(0)
    else:
        m2, e2 = r.man_exp(); rq = fmpq(m2) * (fmpq(2) ** e2 if e2 >= 0 else fmpq(1, 2 ** (-e2)))
    return mq - rq, mq + rq


COREBOX = {}
for i in CORE:
    COREBOX[i] = tuple((lo - RQ, hi + RQ) for (lo, hi) in (qbounds(v) for v in E[i]))


def B(lo, hi):
    return arb((lo + hi) / 2, (hi - lo) / 2)


EK = ((1, 1), (-1, 1), (-1, -1), (1, -1))


def verts(x, y, c, s):
    return [(x + (e1 * c - e2 * s) / 2, y + (e1 * s + e2 * c) / 2) for (e1, e2) in EK]


def normals(c, s):
    return ((c, s), (-s, c), (-c, -s), (s, -c))


def overlap_vertex(qb, cb):
    Qx, Qy, Qt = (B(*v) for v in qb); Cx, Cy, Ct = (B(*v) for v in cb)
    dx = Qx - Cx; dy = Qy - Cy
    if dx * dx + dy * dy < 1:
        return True
    cq, sq = Qt.cos(), Qt.sin(); cc, sc = Ct.cos(), Ct.sin()
    VQ = verts(Qx, Qy, cq, sq); VC = verts(Cx, Cy, cc, sc)
    for (ox, oy, c, s, V) in ((Cx, Cy, cc, sc, VQ), (Qx, Qy, cq, sq, VC)):
        for (nx, ny) in normals(c, s):
            if not any((nx * (P[0] - ox) + ny * (P[1] - oy) - HALF) < 0 for P in V):
                return False
    return True


def bisect(box, k):
    lo, hi = box[k]; m = (lo + hi) / 2
    a = list(box); b = list(box); a[k] = (lo, m); b[k] = (m, hi)
    return tuple(a), tuple(b)


NSUB = [0]


def overlap_sub(qb, cb, depth=0):
    if overlap_vertex(qb, cb):
        return True
    if depth >= MAXDEPTH:
        return False
    NSUB[0] += 1
    box = qb + cb
    k = max(range(6), key=lambda j: box[j][1] - box[j][0])
    b1, b2 = bisect(box, k)
    return overlap_sub(b1[:3], b1[3:], depth + 1) and overlap_sub(b2[:3], b2[3:], depth + 1)


def cellbox(c):
    x0, x1, y0, y1, t0, t1 = (int(v) for v in c)
    return ((fmpq(x0, SU), fmpq(x1, SU)), (fmpq(y0, SU), fmpq(y1, SU)), (fmpq(t0, SU), fmpq(t1, SU)))


def container_out(c):
    (x0, x1), (y0, y1), (t0, t1) = cellbox(c)
    Qt = B(t0, t1); cq, sq = Qt.cos(), Qt.sin()
    for (px, py) in verts(B(x0, x1), B(y0, y1), cq, sq):
        if px < 0 or py < 0 or px > LMAXQ or py > LMAXQ:
            return True
    return False


# ------------------------------------------------------------------ stage 1
def stage1():
    d = np.load("cert_bb_%s.npz" % tag); L = int(d["maxlev"])
    if Fraction(str(d["rho"])) != _F or Fraction(str(d["dL"])) != _G:
        fail("stage1: certificate rho/dL differ from the checked values"); return None
    assert LMAXQ - fmpq(1, 2) < fmpq(17, 4)
    h = SU // 8
    # cells of one level are encoded as single integers (x0, y0, t0+SU packed); sizes are checked separately
    code = lambda x0, y0, t0: (np.asarray(x0, np.int64) << 38) | (np.asarray(y0, np.int64) << 19) | (np.asarray(t0, np.int64) + SU)
    g = np.array([(x, y, t) for x in range(SU // 2, 17 * SU // 4, h) for y in range(SU // 2, 17 * SU // 4, h)
                  for t in range(-SU, 5 * SU // 8, h)], np.int64)
    expect = np.sort(code(g[:, 0], g[:, 1], g[:, 2]))
    kept = []; nex = 0
    for lev in range(L + 1):
        cells = d["cells%d" % lev]; st = d["st%d" % lev]; wit = d["wit%d" % lev]
        hl = h >> lev
        if not ((cells[:, 1] - cells[:, 0] == hl).all() and (cells[:, 3] - cells[:, 2] == hl).all() and (cells[:, 5] - cells[:, 4] == hl).all()):
            fail("stage1 level %d: cell sizes" % lev); return None
        got = np.sort(code(cells[:, 0], cells[:, 2], cells[:, 4]))
        if len(got) != len(expect) or not np.array_equal(got, expect):
            fail("stage1 level %d: cell set differs" % lev); return None
        if not set(np.unique(st).tolist()) <= ({0, 1, 3} if lev == L else {0, 1, 2, 3}):
            fail("stage1 level %d: bad status" % lev); return None
        idx = np.nonzero(st == 0)[0]
        idx = idx[idx % PART[1] == PART[0]]
        for n in idx:
            w = int(wit[n]); c = cells[n]
            ok = container_out(c) if w == 100 else (w in COREBOX and overlap_sub(cellbox(c), COREBOX[w]))
            nex += 1
            if not ok:
                fail("stage1: exclusion not re-verified (vertex form): level %d cell %s witness %d" % (lev, c.tolist(), w))
                if len(FAIL) > 10: return None
        kept.append(cells[(st == 1) | (st == 3)])
        sp = cells[st == 2]; hh = hl // 2
        ch = [code(sp[:, 0] + a * hh, sp[:, 2] + b * hh, sp[:, 4] + e * hh) for a in (0, 1) for b in (0, 1) for e in (0, 1)]
        expect = np.sort(np.concatenate(ch)) if len(sp) else np.zeros(0, np.int64)
        print("  stage1 level %d ok, exclusions re-verified %d, subdivisions %d (%.1fs)" % (lev, nex, NSUB[0], time.time() - t00), flush=True)
    REP["stage1"] = dict(exclusions_reverified=nex, subdivisions=NSUB[0])
    return np.concatenate(kept)


# ------------------------------------------------------------------ stages 2-3 (own implementation)
def stage23(K):
    cxs = K[:, 0] + K[:, 1]; cys = K[:, 2] + K[:, 3]
    # 4-region: 16 cx + 19 cy > 71 and cy > 27/20 with c the cell centre; cxs = 2 S cx (exact integers)
    m4 = (16 * cxs + 19 * cys > 142 * SU) & (cys * 20 > 54 * SU)
    K4 = K[m4]; KP = K[~m4]
    # exact diameter of the union of the closed centre boxes: the union lies in the convex hull of the box corners;
    # for every distinct x the hull uses only the lowest and highest corner; Jarvis march in Python integers.
    lo = {}; hi = {}
    for (x0, x1, y0, y1) in K4[:, :4].tolist():
        for xx in (x0, x1):
            if xx not in lo or y0 < lo[xx]:
                lo[xx] = y0
            if xx not in hi or y1 > hi[xx]:
                hi[xx] = y1
    pts = sorted(set([(xx, lo[xx]) for xx in lo] + [(xx, hi[xx]) for xx in hi]))
    start = pts[0]; hull = [start]; cur = start
    while True:
        cand = pts[0] if pts[0] != cur else pts[1]
        for p in pts:
            if p == cur:
                continue
            cr = (cand[0] - cur[0]) * (p[1] - cur[1]) - (cand[1] - cur[1]) * (p[0] - cur[0])
            if cr < 0 or (cr == 0 and (p[0] - cur[0]) ** 2 + (p[1] - cur[1]) ** 2 > (cand[0] - cur[0]) ** 2 + (cand[1] - cur[1]) ** 2):
                cand = p
        cur = cand
        if cur == start:
            break
        hull.append(cur)
        if len(hull) > len(pts):
            fail("stage2: hull construction did not terminate"); return None
    d2 = max((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 for a in hull for b in hull)
    # brute-force cross-check of the hull on the extreme points: every point is inside the hull (exact)
    for p in pts:
        for a, b in zip(hull, hull[1:] + hull[:1]):
            if (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) < 0:
                fail("stage2: point outside the computed hull"); return None
    if not d2 < SU * SU:
        fail("stage2: 4-region diameter %.5f >= 1" % ((d2 ** 0.5) / SU)); return None
    dx = dy = Fraction(0)
    g = SU // 64
    cover = {}
    for n, (x0, x1, y0, y1) in enumerate(KP[:, :4].tolist()):
        for i in range(x0 // g, x1 // g + 1):
            for j in range(y0 // g, y1 // g + 1):
                cover.setdefault((i, j), []).append(n)
    keys = list(cover); idx = {k: n for n, k in enumerate(keys)}
    adj = [0] * len(keys)
    for a, (i, j) in enumerate(keys):
        bits = 0
        for b, (k, l) in enumerate(keys):
            if (abs(i - k) + 1) ** 2 + (abs(j - l) + 1) ** 2 >= 64 * 64:
                bits |= 1 << b
        adj[a] = bits
    intri = [False] * len(keys)
    for a in range(len(keys)):
        m = adj[a]; b = m
        while b:
            low = b & -b; bi = low.bit_length() - 1; b ^= low
            if adj[bi] & m:
                intri[a] = True; break
    seen = [False] * len(keys); comps = []
    for a in range(len(keys)):
        if intri[a] and not seen[a]:
            comp = [a]; seen[a] = True; q = [a]
            while q:
                u = q.pop(); (i, j) = keys[u]
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        v = idx.get((i + di, j + dj))
                        if v is not None and intri[v] and not seen[v]:
                            seen[v] = True; comp.append(v); q.append(v)
            comps.append(comp)
    if len(comps) != 3:
        fail("stage3: %d components" % len(comps)); return None
    for comp in comps:
        mask = 0
        for a in comp:
            mask |= 1 << a
        if any(adj[a] & mask for a in comp):
            fail("stage3: edge inside a component"); return None
    comps.sort(key=lambda c: (min(keys[a][0] for a in c), min(keys[a][1] for a in c)))
    cand = {}
    for lab, comp in zip(("2", "9", "13"), comps):
        cells = set()
        for a in comp:
            cells.update(cover[keys[a]])
        cand[lab] = KP[sorted(cells)]
    cand["4"] = K4
    REP["stage23"] = dict(cells4=int(len(K4)), hull_vertices=len(hull), diam4=(d2 ** 0.5) / SU, cover=len(keys),
                          in_triangles=int(sum(intri)), comps=[len(c) for c in comps])
    print("  stage2/3 ok:", REP["stage23"], "(%.1fs)" % (time.time() - t00), flush=True)
    return cand


RES = {"2": 512, "13": 512, "4": 512, "9": 1024}


def bins_of(K, b):
    out = set()
    for (x0, x1, y0, y1, t0, t1) in K.tolist():
        for i in range(x0 // b, (x1 - 1) // b + 1):
            for j in range(y0 // b, (y1 - 1) // b + 1):
                for k in range((t0 + SU) // b, (t1 + SU - 1) // b + 1):
                    out.add((i, j, k))
    return out


def morton(i, j, k):
    r = 0
    for bit in range(12):
        r |= (((i >> bit) & 1) << (3 * bit + 2)) | (((j >> bit) & 1) << (3 * bit + 1)) | (((k >> bit) & 1) << (3 * bit))
    return r


def nodebox(l, key, b):
    s = (1 << l) * b
    i, j, k = key
    return ((fmpq(i * s, SU), fmpq((i + 1) * s, SU)), (fmpq(j * s, SU), fmpq((j + 1) * s, SU)),
            (fmpq(k * s - SU, SU), fmpq((k + 1) * s - SU, SU)))


def stage4(cand):
    cur = {s: bins_of(cand[s], RES[s]) for s in cand}
    c = np.load("cert_slot_%s.npz" % tag)
    rng = np.random.default_rng(12345)
    npairs = 0; ndisc = 0; nrem = 0
    for st in range(int(c["nsteps"])):
        a, b = str(c["a%d" % st]), str(c["b%d" % st])
        rem = [tuple(r) for r in c["rem%d" % st].tolist()]
        wa, wl, wk = c["wa%d" % st], c["wl%d" % st], c["wk%d" % st]
        if not set(rem) <= cur[a] or len(set(rem)) != len(rem):
            fail("stage4 step %d: removed bins not current" % st); return None
        # Morton-range coverage: each witness node = contiguous Morton range; ranges of one removed bin must be disjoint
        # and contain all current b-bins (count via binary search)
        mb = np.sort(np.array([morton(*t) for t in cur[b]], dtype=np.int64))
        lo = np.array([morton(*(int(v) << int(l) for v in k)) for l, k in zip(wl.tolist(), wk.tolist())], dtype=np.int64)
        hi = lo + (np.int64(1) << (3 * wl.astype(np.int64))) - 1
        cnt = np.searchsorted(mb, hi, side="right") - np.searchsorted(mb, lo, side="left")
        tot = np.bincount(wa, weights=cnt, minlength=len(rem))
        if not (tot == len(mb)).all():
            fail("stage4 step %d: coverage counts" % st); return None
        o = np.lexsort((lo, wa))
        same = wa[o][1:] == wa[o][:-1]
        if (same & (lo[o][1:] <= hi[o][:-1])).any():
            fail("stage4 step %d: overlapping witness ranges" % st); return None
        # arb re-verification of the certain overlaps (vertex form + subdivision)
        J = np.arange(len(wa))
        J = J[J % PART[1] == PART[0]]
        if SAMPLE and len(J) > SAMPLE:
            J = np.sort(rng.choice(J, SAMPLE, replace=False))
        for j in J.tolist():
            r = rem[int(wa[j])]
            qb = nodebox(0, r, RES[a]); nb = nodebox(int(wl[j]), tuple(int(v) for v in wk[j]), RES[b])
            if not overlap_sub(qb, nb):
                fail("stage4 step %d: pair not re-verified: %s bin %s vs %s node l=%d %s" % (st, a, r, b, int(wl[j]), wk[j].tolist()))
                return None
        npairs += len(J); nrem += len(rem)
        cur[a] -= set(rem)
        print("  stage4 step %d %s<-%s: removed %d, pairs re-verified %d/%d, subdivisions %d (%.1fs)" % (st, a, b, len(rem), len(J), len(wa), NSUB[0], time.time() - t00), flush=True)
    for s in cur:
        fin = {tuple(r) for r in c["final_" + s].tolist()}
        if fin != cur[s]:
            fail("stage4: final set of %s differs" % s)
    REP["stage4"] = dict(pairs_reverified=npairs, removed=nrem, final={s: len(v) for s, v in cur.items()})
    return cur


# ------------------------------------------------------------------ stage 5 (own formulas)
TB = E[0][2]
DESIG = {("2", 6): [("Q", PI / 2), ("C", -PI / 2)], ("13", 3): [("C", TB - PI / 2), ("Q", TB + PI / 2)],
         ("13", 12): [("Q", TB - PI / 2)], ("4", 8): [("C", TB - PI / 2), ("Q", TB + PI / 2)], ("4", 16): [("Q", TB - PI / 2)]}


def angd(a, b):
    d = (a - b) % (2 * np.pi)
    return min(d, 2 * np.pi - d)


def line_fails(qb, cb, owner, m, depth=0):
    """line m of owner ('Q' or 'C') certainly does not separate, for all poses in qb x cb"""
    Qx, Qy, Qt = (B(*v) for v in qb); Cx, Cy, Ct = (B(*v) for v in cb)
    if owner == "C":
        n = normals(Ct.cos(), Ct.sin())[m]; o = (Cx, Cy); V = verts(Qx, Qy, Qt.cos(), Qt.sin())
    else:
        n = normals(Qt.cos(), Qt.sin())[m]; o = (Qx, Qy); V = verts(Cx, Cy, Ct.cos(), Ct.sin())
    if any((n[0] * (P[0] - o[0]) + n[1] * (P[1] - o[1]) - HALF) < 0 for P in V):
        return True
    if depth >= 8:
        return False
    box = qb + cb
    k = max(range(6), key=lambda j: box[j][1] - box[j][0])
    b1, b2 = bisect(box, k)
    return line_fails(b1[:3], b1[3:], owner, m, depth + 1) and line_fails(b2[:3], b2[3:], owner, m, depth + 1)


CLAIM_SAT = {("2", 6), ("13", 3), ("13", 12), ("4", 8)}     # others reported only (square 4: p2-s12a-strut4)
CLAIM_STRUT = {"13"}


def stage5(cur):
    out = {}; ok = True
    for (s, i), des in DESIG.items():
        nb = 0
        thC = float(E[i][2].mid())
        for key in sorted(cur[s]):
            qb = nodebox(0, key, RES[s]); tcf = float((qb[2][0] + qb[2][1]) / 2)
            for owner in ("C", "Q"):
                for m in range(4):
                    ang = (thC if owner == "C" else tcf) + m * np.pi / 2
                    dd = [angd(ang, float(a.mid())) for (o, a) in des if o == owner]
                    if dd and min(dd) < np.pi / 4:
                        assert min(dd) < np.pi / 4 - 0.1
                        continue
                    assert not dd or min(dd) > np.pi / 4 + 0.1
                    if not line_fails(qb, COREBOX[i], owner, m):
                        nb += 1
        out["SAT_%s-%d" % (s, i)] = dict(bins=len(cur[s]), undecided=nb, claimed=(s, i) in CLAIM_SAT)
        if (s, i) in CLAIM_SAT:
            ok &= nb == 0
    # STRUT, natural extension with bin subdivision
    for s, H, Kq in (("4", 8, 16), ("13", 3, 12)):
        worst = None; nb = 0
        for key in sorted(cur[s]):
            def strut_ok(qb, depth=0):
                Qx, Qy, Qt = (B(*v) for v in qb)
                kk = round((float(TB.mid()) - float(Qt.mid())) / (np.pi / 2))
                thS = Qt + kk * PI / 2
                Hb = COREBOX[H]; Kb = COREBOX[Kq]
                phi = abs(thS - B(*Hb[2]))
                Kx, Ky, Kt = (B(*v) for v in Kb)
                cK, sK = Kt.cos(), Kt.sin()
                Px = Kx + (-cK - sK) / 2; Py = Ky + (-sK + cK) / 2
                beta = thS.cos() * (Px - Qx) + thS.sin() * (Py - Qy)
                sl = HALF - abs(beta) - (phi / 2).tan()
                if phi < PI / 4 and sl >= 0:
                    return True, sl
                if depth >= 6:
                    return False, sl
                kd = max(range(3), key=lambda j: qb[j][1] - qb[j][0])
                a1, a2 = bisect(qb, kd)
                r1 = strut_ok(a1, depth + 1); r2 = strut_ok(a2, depth + 1)
                return r1[0] and r2[0], (r1[1] if float(r1[1].mid()) < float(r2[1].mid()) else r2[1])
            good, sl = strut_ok(nodebox(0, key, RES[s]))
            nb += 0 if good else 1
            v = float(sl.mid() - sl.rad()); worst = v if worst is None else min(worst, v)
        # case-(B) prerequisites |f| <= 1/2, h >= 1/2 (own formula: f = u_H.(P - a_H), h = -v_H.(P - a_H), P = P_{K,1})
        Hx, Hy, Ht = (B(*v) for v in COREBOX[H]); Kx, Ky, Kt = (B(*v) for v in COREBOX[Kq])
        cK, sK = Kt.cos(), Kt.sin(); cH, sH = Ht.cos(), Ht.sin()
        Px = Kx + (-cK - sK) / 2; Py = Ky + (-sK + cK) / 2
        fB = cH * (Px - Hx) + sH * (Py - Hy); hB = sH * (Px - Hx) - cH * (Py - Hy)
        okB = bool(abs(fB) < HALF) and bool(hB > HALF)
        out["STRUT_%s" % s] = dict(bins=len(cur[s]), failing=nb, min_slack_lower_natural=worst, caseB_f=[float(fB.mid() - fB.rad()), float(fB.mid() + fB.rad())],
                                  caseB_h_lower=float(hB.mid() - hB.rad()), caseB_ok=okB, claimed=s in CLAIM_STRUT)
        if s in CLAIM_STRUT:
            ok &= (nb == 0) and okB
    # SHELF
    X6, Y6, T6 = (B(*v) for v in COREBOX[6])
    xm = X6 + T6.sin() / 2
    nb = 0; worst = None
    for key in sorted(cur["2"]):
        qb = nodebox(0, key, RES["2"])
        X2 = B(*qb[0]); T2 = B(*qb[2])
        mg = (T2.cos() - abs(T2.sin())) / 2 - abs(xm - X2)
        if not (abs(T2) < PI / 4 and mg >= 0):
            nb += 1
        v = float(mg.mid() - mg.rad()); worst = v if worst is None else min(worst, v)
    out["SHELF_2"] = dict(bins=len(cur["2"]), failing=nb, min_margin_lower_natural=worst)
    ok &= nb == 0
    REP["stage5"] = out
    for k, v in out.items():
        print("  stage5", k, v, flush=True)
    return ok


if __name__ == "__main__":
    K = stage1()
    ok = K is not None and not FAIL
    if ok and PART[0] == 0 or (ok and "--all-stages" in sys.argv):
        cand = stage23(K)
        ok = cand is not None and not FAIL
        if ok:
            cur = stage4(cand)
            ok = cur is not None and not FAIL
            if ok and PART[0] == 0:
                ok = stage5(cur) and not FAIL
    elif ok:
        cand = stage23(K)
        ok = cand is not None and not FAIL
        if ok:
            cur = stage4(cand)
            ok = cur is not None and not FAIL
    REP["FAIL"] = FAIL; REP["PASS"] = bool(ok); REP["seconds"] = round(time.time() - t00, 1)
    json.dump(REP, open("checkB_%s_part%d-%d%s.json" % (tag, PART[0], PART[1], "_sample%d" % SAMPLE if SAMPLE else ""), "w"), indent=1, default=str)
    print("RESULT", "PASS" if ok else "FAIL", "(%.1fs)" % (time.time() - t00))
    sys.exit(0 if ok else 1)
