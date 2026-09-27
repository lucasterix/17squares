"""p2-s13-semi CHECKER A (exact; python-flint arb, 128 bits; exact Fractions for beta and Hessian weights).

Verifies stored node certificates from scratch.  It uses only: the chart definition (chart.py/inventory.json of
a1b), exact E1 (kfield.py of a1b, K = Q[t]/(P_t)), the certificate files (lambda numerators) and systems.json
(validated here against chart.py).  It does NOT use the producer's float values or Hessian file.

HARD-CODED domain and hypotheses (a certificate claiming anything else is rejected):
  pose set P13 = (phi0, phi3, phi8, phi7); pose domain [-3/100, 3/100]^4; fibre radius D = 3/100;
  level-1 cuts at -9/1000, 9/1000 (3^4 boxes), central cube [-9/1000, 9/1000]^4 = box 40;
  Hessian bounds over B(3/100) inflated by HINF = 21/20 (5 % reserve);
  lambda = num / 2^48 (num >= 0), beta rounded UP to the grid 2^-40;
  alternative relaxations: TIGHT3 dropped, 4 vertex rows of the alternative line added (s12b T2).
Certificate semantics: see producer.py docstring.  A node system is CLOSED iff the exact replay ends with a
closure value < 0 (upper bound) or a target with both one-sided bounds < 0.

Usage:
  checkA.py leaves <run dir> <DL fraction> [--no-tiling]      exit 0 iff all leaves verify and tile the annulus
  checkA.py central <shard base> <DL fraction> <fibre bound fraction>
                                                              exit 0 iff central box verifies: all 'alt' systems
                                                              closed, all 'cls' systems final fibre bound <= target
Prints integer counts; writes a JSON summary next to the run dir (../logs/checkA_<name>.json).
"""
import os, sys, json, time, hashlib
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fractions import Fraction
import numpy as np
from flint import arb, fmpq, ctx
import kfield as KF
from chart import chart_def, selections, spec_str

ctx.prec = 128
# ---------------- hard-coded constants ----------------
D = Fraction(3, 100)
HC = Fraction(9, 1000)
HINF = Fraction(21, 20)
RHESS = Fraction(3, 100)
LDEN = 2 ** 48
BDEN = 2 ** 40
# hard-coded domain profiles (the certificate header must match the selected profile); default D03 = SEMI-E1
PROFILES = {"D03": (Fraction(3, 100), Fraction(3, 100)), "D05": (Fraction(1, 20), Fraction(1, 20))}
if "--profile" in sys.argv:
    _i = sys.argv.index("--profile"); PROFILE = sys.argv[_i + 1]; del sys.argv[_i:_i + 2]
else:
    PROFILE = "D03"
D, RHESS = PROFILES[PROFILE]
CUTS = [(-D, -HC), (-HC, HC), (HC, D)]
POSE = ["0:t", "3:t", "8:t", "7:t"]
POSE_SQ = [0, 3, 8, 7]
TIGHT3 = ["pair:3:2:6:0", "pair:3:1:15:3", "pair:8:1:7:3"]
ALT = {"6:0:3": ["pair:6:0:3:%d" % k for k in range(4)],
       "15:0:3": ["pair:15:0:3:%d" % k for k in range(4)],
       "7:3:8": ["pair:7:3:8:%d" % k for k in range(4)]}

CH = chart_def("Bp")
VAR = ["%d:%s" % tuple(v) for v in CH["var"]]
VIDX = {n: k for k, n in enumerate(VAR)}
NV = len(VAR)
assert NV == 39
PID = [VIDX[n] for n in POSE]
FIB = [k for k in range(NV) if k not in PID]
CORE = list(CH["squares"])
BR = [[spec_str(r) for r in rows] for sel, rows in selections(CH)]
assert len(BR) == 128


def A(q):
    q = Fraction(q)
    return arb(fmpq(q.numerator, q.denominator))


def up_frac(x):
    """exact Fraction >= every point of arb x"""
    m, e = x.upper().man_exp()
    return Fraction(int(m)) * Fraction(2) ** int(e)


def e1(i):
    return tuple(KF.enclose(v) for v in KF.SQ[i])


E1 = {i: e1(i) for i in range(17)}
UA = KF.enclose(KF.L)


# ---------------- validation of systems.json ----------------
def load_systems():
    S = json.load(open(os.path.join(HERE, "..", "data", "systems.json")))
    assert S["var"] == VAR and S["pose"] == POSE and S["tight3"] == TIGHT3 and S["alt"] == ALT, "systems header"
    assert S["branch_rows"] == BR, "branch rows differ from chart.py"
    syst = S["systems"]
    assert len(syst) == 128
    cover = {None: [], "6:0:3": [], "15:0:3": [], "7:3:8": []}
    for si, s in enumerate(syst):
        assert s["si"] == si
        alt = s["alt"] if s["kind"] == "alt" else None
        assert (s["kind"] == "cls" and alt is None) or (s["kind"] == "alt" and alt in ALT)
        mem = s["members"]
        cover[alt] += mem

        def rows_of(b):
            if alt is None:
                return list(BR[b])
            return [r for r in BR[b] if r not in TIGHT3] + ALT[alt]
        assert s["rep"] == rows_of(mem[0]), "rep rows"
        assert len(s["aligned"]) == len(mem)
        for b, al in zip(mem, s["aligned"]):
            assert sorted(al) == sorted(rows_of(b)), "aligned rows are not a permutation of the member rows"
            assert len(al) == len(s["rep"])
    for k, v in cover.items():
        assert sorted(v) == list(range(128)), "raw branches not partitioned for alt=%s" % k
    return syst


# ---------------- rows: value / gradient enclosure at z0, Hessian bounds over B(3/100) ----------------
def poses_at(p0):
    """arb (x, y, cos, sin) of the 13 core squares at z0: fibre 0, pose angles p0 (Fractions)"""
    P = {}
    for i in CORE:
        x, y, c, s = E1[i]
        if i in POSE_SQ:
            ph = A(p0[POSE_SQ.index(i)])
            cp, sp = ph.cos(), ph.sin()
            c, s = c * cp - s * sp, s * cp + c * sp
        P[i] = (x, y, c, s)
    return P


EK = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
HALF = A(Fraction(1, 2))


def row_enc(rid, P):
    """(value at side U, aL, {var index: arb gradient})"""
    f = rid.split(":")
    if f[0] == "wall":
        i, k, w = int(f[1]), int(f[2]), f[3]
        x, y, c, s = P[i]
        e1_, e2_ = EK[k]
        rx, ry = (c * e1_ - s * e2_) * HALF, (s * e1_ + c * e2_) * HALF
        ix, iy, it = VIDX["%d:x" % i], VIDX["%d:y" % i], VIDX["%d:t" % i]
        if w == "x>=0":
            return x + rx, 0, {ix: arb(1), it: -ry}
        if w == "y>=0":
            return y + ry, 0, {iy: arb(1), it: rx}
        if w == "x<=L":
            return UA - x - rx, 1, {ix: arb(-1), it: ry}
        if w == "y<=L":
            return UA - y - ry, 1, {iy: arb(-1), it: -rx}
        raise ValueError(rid)
    if f[0] in ("pair", "strut"):
        o, m, q, k = int(f[1]), int(f[2]), int(f[3]), int(f[4])
        off = HALF if f[0] == "pair" else A(Fraction(3, 2))
        xo, yo, co, so = P[o]
        xq, yq, cq, sq = P[q]
        nx, ny = [(co, so), (-so, co), (-co, -so), (so, -co)][m]
        e1_, e2_ = EK[k]
        rx, ry = (cq * e1_ - sq * e2_) * HALF, (sq * e1_ + cq * e2_) * HALF
        dx, dy = xq + rx - xo, yq + ry - yo
        val = nx * dx + ny * dy - off
        g = {}
        for key, v in (("%d:x" % q, nx), ("%d:y" % q, ny), ("%d:x" % o, -nx), ("%d:y" % o, -ny),
                       ("%d:t" % q, ny * rx - nx * ry), ("%d:t" % o, nx * dy - ny * dx)):
            kk = VIDX[key]
            g[kk] = g[kk] + v if kk in g else v
        return val, 0, g
    if f[0] == "shelfmid" and f[1] == "6":
        x, y, c, s = P[6]
        return y - c * HALF - 1, 0, {VIDX["6:y"]: arb(1), VIDX["6:t"]: s * HALF}
    raise ValueError(rid)


def hess_bounds(rid):
    """{(a, b): Fraction} with a <= b (VIDX order): diag -> bound of positive part, offdiag -> bound of |.|,
    over B(3/100), NOT yet inflated"""
    r = A(RHESS)
    rb = arb(0, fmpq(RHESS.numerator, RHESS.denominator))
    cp, sp = rb.cos(), rb.sin()

    def pb(i):
        x, y, c, s = E1[i]
        return x + rb, y + rb, c * cp - s * sp, s * cp + c * sp
    f = rid.split(":")
    H = {}
    if f[0] in ("wall", "shelfmid"):
        if f[0] == "wall":
            i, k, w = int(f[1]), int(f[2]), f[3]
            e1_, e2_ = EK[k]
            X, Y, c, s = pb(i)
            rx, ry = (c * e1_ - s * e2_) * HALF, (s * e1_ + c * e2_) * HALF
            v = {"x>=0": -rx, "y>=0": -ry, "x<=L": rx, "y<=L": ry}[w]
        else:
            i = 6
            X, Y, c, s = pb(6)
            v = c * HALF          # d2/dphi2 of (y - cos/2 - 1) = cos/2
        H[("%d:t" % i, "%d:t" % i)] = v
    else:
        o, m, q, k = int(f[1]), int(f[2]), int(f[3]), int(f[4])
        xo, yo, co, so = pb(o)
        xq, yq, cq, sq = pb(q)
        nx, ny = [(co, so), (-so, co), (-co, -so), (so, -co)][m]
        e1_, e2_ = EK[k]
        rx, ry = (cq * e1_ - sq * e2_) * HALF, (sq * e1_ + cq * e2_) * HALF
        dx, dy = xq + rx - xo, yq + ry - yo
        to, tq = "%d:t" % o, "%d:t" % q
        # second derivatives of n(theta_o) . (a_q + R(theta_q) r - a_o)
        H[(to, to)] = -(nx * dx + ny * dy)
        H[(to, "%d:x" % o)] = ny
        H[(to, "%d:y" % o)] = -nx
        H[(to, "%d:x" % q)] = -ny
        H[(to, "%d:y" % q)] = nx
        H[(to, tq)] = nx * rx + ny * ry
        H[(tq, tq)] = -(nx * rx + ny * ry)
    out = {}
    for (a, b), v in H.items():
        ia, ib = VIDX[a], VIDX[b]
        key = (min(ia, ib), max(ia, ib))
        out[key] = out[key] + v if key in out else v
    res = {}
    for (a, b), v in out.items():
        if a == b:
            res[(a, b)] = max(up_frac(v), Fraction(0))
        else:
            res[(a, b)] = up_frac(arb(v.abs_upper()))
    return res


HB = {}


def hess(rid):
    if rid not in HB:
        HB[rid] = hess_bounds(rid)
    return HB[rid]


# ---------------- tiling ----------------
def box_of(path):
    parts = path.split("/")
    t = int(parts[0])
    assert 0 <= t < 81 and str(t) == parts[0]
    lo, hi = [], []
    for i in range(4):
        d = (t // 3 ** i) % 3
        lo.append(CUTS[d][0]); hi.append(CUTS[d][1])
    for s in parts[1:]:
        assert len(s) == 2 and s[0] in "0123" and s[1] in "+-", path
        d, side = int(s[0]), s[1]
        mid = (lo[d] + hi[d]) / 2
        if side == "-":
            hi[d] = mid
        else:
            lo[d] = mid
    return lo, hi


def check_tiling(paths, with_central=False):
    """leaves (+ central box 40 unless with_central) partition [-3/100, 3/100]^4 (tree check + exact volume)"""
    S = set(paths)
    assert len(S) == len(paths), "duplicate leaves"
    if not with_central:
        assert "40" not in S and not any(p.startswith("40/") for p in S), "central box must not be a leaf here"
    kids = {}
    for p in S:
        parts = p.split("/")
        for n in range(1, len(parts)):
            pre = "/".join(parts[:n])
            kids.setdefault(pre, set()).add(parts[n])
    visited = [0]

    def cover(p):
        if p in S:
            assert p not in kids, "leaf has descendants: %s" % p
            visited[0] += 1
            return
        ks = kids.get(p)
        assert ks, "uncovered box %s" % p
        dims = {k[0] for k in ks}
        assert len(dims) == 1 and len(ks) == 2, "bad split at %s: %s" % (p, ks)
        for k in sorted(ks):
            cover(p + "/" + k)
    for t in range(81):
        if t != 40 or with_central:
            cover(str(t))
    assert visited[0] == len(S), "leaves outside the tree"
    vol = Fraction(0)
    for p in S:
        lo, hi = box_of(p)
        v = Fraction(1)
        for a, b in zip(lo, hi):
            v *= (b - a)
        vol += v
    assert vol == (2 * D) ** 4 - (0 if with_central else (2 * HC) ** 4), "volume mismatch"
    return len(S)


# ---------------- replay ----------------
def qvals(Hs, beta):
    """q_p(beta) as Fractions (Hs: per position dict (a, b) -> inflated bound)"""
    out = []
    for H in Hs:
        q = Fraction(0)
        for (a, b), v in H.items():
            q += v * beta[a] * beta[a] if a == b else 2 * v * beta[a] * beta[b]
        out.append(q)
    return out


def verify_system(recs, lamidx, lamnum, g0, aL, G, Hs, beta0, DL, mode):
    """recs: list of (kind, sweep, j, sigma, off, nnz).  Returns (closed, final beta, n_lambda)."""
    m = len(g0)
    DA = A(D)
    g0L = [g0[p] + A(DL) * aL[p] for p in range(m)]
    sweeps = {}
    closure = None
    for kind, sw, j, s, off, nnz in recs:
        idx = lamidx[off:off + nnz]
        num = lamnum[off:off + nnz]
        assert nnz >= 1 and int(idx.max()) < m and int(num.min()) >= 0, "bad lambda"
        assert len(set(idx.tolist())) == nnz, "repeated index"
        lam = [(int(i), A(Fraction(int(n), LDEN))) for i, n in zip(idx, num)]
        if kind == 0:
            assert j in FIB and s in (1, -1), "bad target"
            d = sweeps.setdefault(sw, {})
            assert (j, s) not in d, "duplicate target"
            d[(j, s)] = lam
        else:
            assert kind == 1 and closure is None, "bad closure record"
            closure = (sw, lam)
    nsw = len(sweeps)
    assert sorted(sweeps) == list(range(nsw)), "sweep numbering"
    if closure is not None:
        assert closure[0] == nsw, "closure must follow the last sweep"
    beta = list(beta0)
    nlam = 0

    def combo(lam, sigma_j):
        E = {}
        S1 = arb(0)
        for p, lv in lam:
            S1 += lv * g0L[p]
            for k, gv in G[p].items():
                E[k] = E[k] + lv * gv if k in E else lv * gv
        if sigma_j is not None:
            j, s = sigma_j
            E[j] = E[j] + s if j in E else arb(s)
        return S1, E

    for sw in range(nsw):
        q = qvals(Hs, beta)
        qa = [A(x) for x in q]
        new = list(beta)
        tg = {}
        for (j, s) in sweeps[sw]:
            tg.setdefault(j, []).append(s)
        for j, ss in tg.items():
            assert sorted(ss) == [-1, 1], "target needs both signs"
            bmax = None
            for s in (1, -1):
                lam = sweeps[sw][(j, s)]
                nlam += 1
                S1, E = combo(lam, (j, s))
                S2 = arb(0)
                for k, ev in E.items():
                    S2 += arb(ev.abs_upper()) * A(beta[k])
                S3 = arb(0)
                for p, lv in lam:
                    S3 += lv * qa[p]
                b = up_frac(S1 / DA + S2 + DA / 2 * S3)
                bmax = b if bmax is None else max(bmax, b)
            if bmax < 0:
                return True, beta, nlam
            bn = Fraction(-((-bmax.numerator * BDEN) // bmax.denominator), BDEN)
            if bn < new[j]:
                new[j] = bn
        beta = new
    if closure is not None:
        lam = closure[1]
        nlam += 1
        q = qvals(Hs, beta)
        S1, E = combo(lam, None)
        S2 = arb(0)
        for k, ev in E.items():
            S2 += arb(ev.abs_upper()) * A(beta[k])
        S3 = arb(0)
        for p, lv in lam:
            S3 += lv * A(q[p])
        v = up_frac(S1 + DA * S2 + DA * DA / 2 * S3)
        if v < 0:
            return True, beta, nlam
    return False, beta, nlam


def leaf_data(p0, syst):
    """per system: g0 hull, aL, G hull, inflated Hessian max per position"""
    P = poses_at(p0)
    cache = {}

    def enc(rid):
        if rid not in cache:
            cache[rid] = row_enc(rid, P)
        return cache[rid]
    out = []
    for s in syst:
        m = len(s["rep"])
        g0, aL, G, Hs = [], [], [], []
        for p in range(m):
            rows = sorted({al[p] for al in s["aligned"]})
            vals = [enc(r) for r in rows]
            aLs = {v[1] for v in vals}
            assert len(aLs) == 1, "side coefficient differs within a position"
            gv = vals[0][0]
            for v in vals[1:]:
                gv = gv.union(v[0])
            keys = set()
            for v in vals:
                keys |= set(v[2])
            gd = {}
            for k in keys:
                e = None
                for v in vals:
                    x = v[2].get(k, arb(0))
                    e = x if e is None else e.union(x)
                gd[k] = e
            H = {}
            for r in rows:
                for key, bd in hess(r).items():
                    if bd > H.get(key, Fraction(-1)):
                        H[key] = bd
            H = {k: HINF * v for k, v in H.items() if v != 0}
            g0.append(gv); aL.append(aLs.pop()); G.append(gd); Hs.append(H)
        out.append((g0, aL, G, Hs))
    return out


def load_shards(base_list):
    items = []
    for base in base_list:
        meta = json.load(open(base + ".json"))
        z = np.load(base + ".npz")
        assert meta.get("lgrid_log2") == 48 and meta.get("bgrid_log2") == 40, "grid tamper"
        assert Fraction(meta.get("hinf")) == HINF and Fraction(meta.get("D")) == D, "domain/hypothesis tamper"
        items.append((meta, z["rec"], z["idx"], z["num"]))
    return items


def main():
    mode = sys.argv[1]
    t0 = time.process_time()
    syst = load_systems()
    if mode in ("leaves", "nodes", "level"):
        rdir, DL = sys.argv[2], Fraction(sys.argv[3])
        dk = Fraction(sys.argv[4]) if mode == "level" else None
        ninner = 0
        notiling = "--no-tiling" in sys.argv or mode == "nodes"
        bases = sorted(os.path.join(rdir, f[:-5]) for f in os.listdir(rdir) if f.startswith("shard_") and f.endswith(".json"))
        items = load_shards(bases)
        paths = []
        nleaf = nsys = nlam = 0
        fails = []
        for meta, rec, idx, num in items:
            for li, lf in enumerate(meta["leaves"]):
                path = lf["path"]
                if mode == "nodes":          # explicit boxes (negative controls): only containment in the domain
                    lo, hi = [Fraction(x) for x in lf["lo"]], [Fraction(x) for x in lf["hi"]]
                    assert all(-D <= a <= b <= D for a, b in zip(lo, hi)), "box outside domain"
                else:
                    lo, hi = box_of(path)
                    assert [str(x) for x in lo] == lf["lo"] and [str(x) for x in hi] == lf["hi"], "box tamper " + path
                assert Fraction(lf["DL"]) == DL, "DL tamper " + path
                paths.append(path)
                p0 = [(a + b) / 2 for a, b in zip(lo, hi)]
                h = [(b - a) / 2 for a, b in zip(lo, hi)]
                beta0 = [Fraction(1)] * NV
                for i, k in enumerate(PID):
                    beta0[k] = h[i] / D
                data = leaf_data(p0, syst)
                sel = rec[rec[:, 0] == li]
                ok_leaf = True
                for si in range(128):
                    rs = sel[sel[:, 1] == si]
                    recs = [(int(r[2]), int(r[3]), int(r[4]), int(r[5]), int(r[6]), int(r[7])) for r in rs]
                    if not recs:
                        ok_leaf = False; fails.append((path, si, "missing")); break
                    g0, aL, G, Hs = data[si]
                    closed, beta, nl = verify_system(recs, idx, num, g0, aL, G, Hs, beta0, DL, "leaf")
                    nlam += nl; nsys += 1
                    if not closed and dk is not None and all(max(abs(a), abs(b)) < dk for a, b in zip(lo, hi)) \
                            and max(beta[k] for k in FIB) * D < dk:
                        ninner += 1          # INNER: every z of the node with L <= U + G has |z|_inf < delta_k
                        continue
                    if not closed:
                        ok_leaf = False; fails.append((path, si, "not closed")); break
                nleaf += ok_leaf
                if (nleaf + len(fails)) % 50 == 0:
                    print("  leaves checked %d (fails %d) cpu %.0fs" % (nleaf + len(fails), len(fails),
                          time.process_time() - t0), flush=True)
        ntile = None
        tiling_ok = True
        if not notiling:
            try:
                ntile = check_tiling(paths, with_central=(mode == "level"))
            except AssertionError as e:
                tiling_ok = False
                print("TILING FAIL:", e)
        ok = (not fails) and tiling_ok and nleaf == len(paths) and nleaf > 0
        res = dict(checker="A", mode=mode, run=rdir, DL=str(DL), delta_k=None if dk is None else str(dk),
                   inner_systems=ninner, leaves=len(paths), leaves_ok=nleaf,
                   systems_verified=nsys, lambdas=nlam, tiling=ntile if not notiling else "skipped",
                   fails=fails[:20], nfails=len(fails), ok=ok, cpu_s=round(time.process_time() - t0, 1))
    elif mode == "central":
        base, DL, target = sys.argv[2], Fraction(sys.argv[3]), Fraction(sys.argv[4])
        (meta, rec, idx, num), = load_shards([base])
        assert len(meta["leaves"]) == 1
        lf = meta["leaves"][0]
        assert lf["path"] == "C" and Fraction(lf["DL"]) == DL, "central meta tamper"
        lo, hi = [-HC] * 4, [HC] * 4
        assert [str(x) for x in lo] == lf["lo"] and [str(x) for x in hi] == lf["hi"], "central box tamper"
        p0 = [Fraction(0)] * 4
        beta0 = [Fraction(1)] * NV
        for k in PID:
            beta0[k] = HC / D
        data = leaf_data(p0, syst)
        nsys = nlam = 0
        fails = []
        worst = Fraction(0)
        for si in range(128):
            rs = rec[rec[:, 1] == si]
            recs = [(int(r[2]), int(r[3]), int(r[4]), int(r[5]), int(r[6]), int(r[7])) for r in rs]
            g0, aL, G, Hs = data[si]
            closed, beta, nl = verify_system(recs, idx, num, g0, aL, G, Hs, beta0, DL, "central")
            nlam += nl; nsys += 1
            if syst[si]["kind"] == "alt":
                if not closed:
                    fails.append((si, "alt not closed"))
            else:
                if closed:          # E1 (z = 0) lies in the central box and is feasible: must never close
                    fails.append((si, "cls system closed although E1 is feasible (soundness violation)"))
                    continue
                fb = max(beta[k] for k in FIB) * D
                worst = max(worst, fb)
                if fb > target:
                    fails.append((si, "fibre bound %s > %s" % (float(fb), float(target))))
        ok = not fails
        res = dict(checker="A", mode=mode, base=base, DL=str(DL), target=str(target), systems=nsys, lambdas=nlam,
                   worst_fibre_bound=str(worst), worst_float=float(worst), fails=fails, ok=ok,
                   cpu_s=round(time.process_time() - t0, 1))
    else:
        raise SystemExit("mode")
    name = os.path.basename(os.path.normpath(sys.argv[2]))
    outfn = os.path.join(HERE, "..", "logs", "checkA_%s_%s.json" % (mode, name))
    json.dump(res, open(outfn, "w"), indent=1)
    print("CHECK-A", json.dumps({k: v for k, v in res.items() if k != "fails"}), "fails:", res["fails"][:5])
    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
