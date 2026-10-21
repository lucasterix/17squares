"""adv_row_eval.py -- adversary-rks1 (Team A run 20260924-01): my OWN exact evaluation of the rows of
the strengthened coupled relaxation R14X+ (C14X.md section 3 at f2ed548, ORBIT20.md section 3 of
c14-orbit20) at a point: fixed tilt pair (point tilts), T-square centres and 14 core centres.

Written from the written DEFINITIONS only.  It imports nothing from the producer
(c14-rev5-lemmas) or from the kernels o20_verify.py / kc_strong.py / xa_lib.py; every quantity is
recomputed here with fractions.Fraction.  Explicit raises only (valid under python -O).

Definitions implemented (hole set H, occupied cells O = {0..3}^2 minus H, cell key "kl" = column k, row l):
  * W14 corner bounds (Fix, W1 walls, W2 chains sigma0) and, for 'wl', Lemma W+ (walls b, a; pairwise
    s + n), as longest paths on each row / column (a DAG ordered by index: one forward and one backward
    sweep -- a different algorithm from the kernels' Bellman-Ford iteration);
  * X4 / Y4 = {c_g >= 4} from the W14 (not W+) bounds; live components of [0,V] minus X4 (length >= sqrt2 - gamma,
    decided EXACTLY; the kernels use the rational under-approximation 141421356/10^8 -- both are reported);
  * the variable box Z: (B1) container, (B2) typing to the component, (B3) sub-label; core-centre boxes
    (W+ when 'wl');
  * rows as exact inequalities at the point tilt:
      pk:i:S  np | m0..m4 with rows p, lo, hi (+ lc for m >= 1, hc for m <= 3 when the 4 covering cores exist)
      tt:0:1  8 options;  tc:i:K 8 options (coupled);  ch:ax:a:b (base, whenever its hypotheses hold);
      aa:a:b  8 options (Lemma S1) for ALL core pairs;  ta:i:K 12 options (Lemma S2).
A point is IN the relaxation iff it lies in Z, every applicable ch row holds, and every disjunction has an
option all of whose rows hold.  This is a statement about the RELAXATION, never about packings.
Usage: python3 adv_row_eval.py POINT.json [...]     last line: ADV ROW EVAL PASS
"""
import itertools
import json
import os
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True

V = F(11689, 2500)
S = F(3937, 4000)
D = V - 4 * S
GAM = V - 4
IOTA = (1 - S) / 2
SIG0 = 1 - D / 64
EPS = F(1, 64)
HALF = F(1, 2)
SQ2LO = F(141421356, 10 ** 8)


class EvalError(Exception):
    pass


def need(c, msg):
    if not c:
        raise EvalError(msg)


# ------------------------------------------------------------------ structure
def corner_bounds(occ, axis, wl):
    """exact longest-path bounds of the core corner coordinate along `axis` (0: p, 1: q)."""
    lo = {c: max(c[axis] * S, IOTA) for c in occ}
    hi = {c: min(c[axis] * S + D, V - S - IOTA) for c in occ}
    for line in range(4):
        cells = sorted([c for c in occ if c[1 - axis] == line], key=lambda c: c[axis])
        r = len(cells)
        if wl:
            for j, c in enumerate(cells):                   # W+ walls: j cells before, r-1-j after
                lo[c] = max(lo[c], F(j))
                hi[c] = min(hi[c], V - S - (r - 1 - j))

        def gap(i, j):                                       # required difference cells[j] - cells[i], i < j
            g = SIG0 * (j - i)                               # W2 along the chain (sum of consecutive)
            if wl:
                g = max(g, S + (j - i - 1))                  # W+ pairwise with j-i-1 cells between
            return g
        for j in range(r):                                   # forward sweep (longest path from the left)
            for i in range(j):
                lo[cells[j]] = max(lo[cells[j]], lo[cells[i]] + gap(i, j))
        for i in reversed(range(r)):                         # backward sweep
            for j in range(i + 1, r):
                hi[cells[i]] = min(hi[cells[i]], hi[cells[j]] - gap(i, j))
    for c in occ:
        need(lo[c] <= hi[c], "empty corner bound")
    return lo, hi


def components(occ, axis):
    """X4 (axis 0) / Y4 from the W14 bounds; closed components of [0,V] minus X4 with their
    liveness (exact and kernel-style) and hole bands."""
    lo, hi = corner_bounds(occ, axis, wl=False)
    ivs = [(hi[c], lo[c] + S) for c in occ]                 # guaranteed open core ranges
    pts = sorted(set([F(0), V] + [x for iv in ivs for x in iv if 0 < x < V]))

    def cnt(x):
        return sum(1 for a, b in ivs if a < x < b)
    # X4 is open; component pieces are the closures of maximal intervals where count < 4 (plus points)
    comps = []
    cur = F(0)
    inside = False     # currently inside X4?
    for a, b in zip(pts, pts[1:]):
        m = (a + b) / 2
        in4 = cnt(m) >= 4
        if in4 and not inside:
            comps.append((cur, a))
            inside = True
        elif (not in4) and inside:
            cur = a
            inside = False
        elif in4 and inside and cnt(a) < 4:                  # X4 interrupted at a single point a
            comps.append((a, a))
    if not inside:
        comps.append((cur, V))
    holes_axis = sorted(set(k for k in range(4) if sum(1 for c in occ if c[axis] == k) < 4))
    out = []
    for a, b in comps:
        L = b - a
        live_exact = (L + GAM) > 0 and (L + GAM) ** 2 >= 2
        live_kernel = L >= SQ2LO - GAM
        bands = [k for k in holes_axis if max(a, k * S + D) < min(b, (k + 1) * S)]
        out.append({"J": (a, b), "live_exact": live_exact, "live_kernel": live_kernel, "bands": bands})
    return out


def structure(holes, wl=True):
    holes = [tuple(h) for h in holes]
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
    st = {"occ": occ, "holes": holes}
    for axis in (0, 1):
        comps = components(occ, axis)
        amb = [c for c in comps if c["live_exact"] != c["live_kernel"]]
        need(not amb, "component liveness differs between exact sqrt2 and the kernels' rational bound")
        st["live%d" % axis] = [c for c in comps if c["live_exact"]]
    blo, bhi = corner_bounds(occ, 0, wl=wl)
    clo, chi = corner_bounds(occ, 1, wl=wl)
    st["cores"] = {f"{k}{l}": ((blo[(k, l)] + S / 2, bhi[(k, l)] + S / 2), (clo[(k, l)] + S / 2, chi[(k, l)] + S / 2))
                   for (k, l) in occ}
    return st


# ------------------------------------------------------------------ one T square at a point tilt
class TSq:
    def __init__(self, m, sg):
        m = F(m)
        need(0 < m and sg in (1, -1), "tilt/sign")
        self.c = (1 - m * m) / (1 + m * m)
        self.a = 2 * m / (1 + m * m)
        self.w = self.c + self.a
        self.f = self.w - GAM * (self.w * self.w - 1)
        self.sg = sg
        self.u = (self.c, sg * self.a)
        self.v = (-sg * self.a, self.c)
        # Lemma S2 lower width at a point tilt
        self.W = self.w * (1 - EPS * EPS / 2) - abs(self.c - self.a) * EPS

    def normals(self):
        u, v = self.u, self.v
        return [u, v, (-u[0], -u[1]), (-v[0], -v[1])]

    def extreme(self, side):
        """(n_lo, n_hi): outward normals of the two edges at the extreme vertex on `side`."""
        ns = self.normals()
        if side in "LR":
            sel = [n for n in ns if (n[0] < 0 if side == "L" else n[0] > 0)]
            lo = [n for n in sel if n[1] < 0]
            hi = [n for n in sel if n[1] > 0]
        else:
            sel = [n for n in ns if (n[1] < 0 if side == "B" else n[1] > 0)]
            lo = [n for n in sel if n[0] < 0]
            hi = [n for n in sel if n[0] > 0]
        need(len(sel) == 2 and len(lo) == 1 and len(hi) == 1, "extreme normals")
        return lo[0], hi[0]


def dot(n, p):
    return n[0] * p[0] + n[1] * p[1]


def parse_cell(code):
    need(len(code) == 4, "cell code")
    return int(code[0]), code[1], int(code[2]), code[3]


def tbox(st, code, T):
    """Z box of a T centre: ((xlo,xhi),(ylo,yhi)) and its components."""
    ix, lx, iy, ly = parse_cell(code)
    out, comps = [], []
    for axis, idx, lab in ((0, ix, lx), (1, iy, ly)):
        comp = st["live%d" % axis][idx]
        e0, e1 = comp["J"]
        L, H = T.w / 2, V - T.w / 2                               # B1
        if e0 > 0:
            L = max(L, e0 + T.f / 2)                               # B2
        if e1 < V:
            H = min(H, e1 - T.f / 2)
        if lab != "*":                                             # B3
            bands = comp["bands"]
            need(len(bands) == 2 and bands[1] == bands[0] + 1, "B3 needs two adjacent hole bands")
            g = (bands[0] + 1) * S
            if lab == str(bands[0]):
                H = min(H, g + D - T.f / 2)
            elif lab == str(bands[1]):
                L = max(L, g + T.f / 2)
            else:
                need(lab == "B", "label")
                H = min(H, g + T.f / 2)
                L = max(L, g + D - T.f / 2)
        out.append((L, H))
        comps.append((e0, e1))
    return out, comps


# ------------------------------------------------------------------ evaluation
def evaluate(pt, holes=((1, 1), (2, 2)), wl=True, fams=("pk", "tt", "tc", "aa", "ta")):
    st = structure(holes, wl)
    cells, signs = pt["cells"], pt["signs"]
    N = len(cells)
    m = [F(x) for x in pt["m"]]
    Ts = [TSq(m[i], signs[i]) for i in range(N)]
    z = [(F(p[0]), F(p[1])) for p in pt["T"]]
    src = pt["cores"] if "cores" in pt else {k: v[:2] for k, v in pt["A"].items()}   # format (b): A-square centres
    C = {k: (F(v[0]), F(v[1])) for k, v in src.items()}
    keys = sorted(st["cores"])
    need(sorted(C) == keys, "core keys")
    res = {"slacks": {}}
    # ---- Z box
    comps = []
    for i in range(N):
        bx, cp = tbox(st, cells[i], Ts[i])
        comps.append(cp)
        for ax in (0, 1):
            need(bx[ax][0] <= z[i][ax] <= bx[ax][1], "T centre outside Z (B1-B3)")
    for k in keys:
        for ax in (0, 1):
            need(st["cores"][k][ax][0] <= C[k][ax] <= st["cores"][k][ax][1], "core centre outside its W+ box " + k)
    # ---- base rows ch
    nch, chmin = 0, None
    for ax in (0, 1):
        o = 1 - ax
        for a in keys:
            for b in keys:
                if a == b:
                    continue
                A, B = st["cores"][a], st["cores"][b]
                if max(A[o][1], B[o][1]) - min(A[o][0], B[o][0]) <= D and A[ax][1] <= B[ax][0]:
                    v = C[b][ax] - C[a][ax] - SIG0
                    nch += 1
                    chmin = v if chmin is None else min(chmin, v)
                    need(v >= 0, "base row ch violated")
    res["ch_rows"], res["ch_min"] = nch, chmin

    def best(opts):
        """opts: {name: [slack,...]}; returns (best option, its min slack)."""
        b = None
        for on, sl in opts.items():
            v = min(sl)
            if b is None or v > b[1]:
                b = (on, v)
        return b

    dis = {}
    # ---- pk
    for i in (range(N) if "pk" in fams else []):
        T, (x, y) = Ts[i], z[i]
        for side in "LRBT":
            ax = 0 if side in "LR" else 1
            e0, e1 = comps[i][ax]
            E = e0 if side in "LB" else e1
            if not (0 < E < V):
                continue
            zc = x if ax == 0 else y
            if side in "LB":
                np_ = zc - T.w / 2 - E                         # no poke: z - w/2 >= E
                poke = E - (zc - T.w / 2)                      # poke:    z - w/2 <= E
            else:
                np_ = E - (zc + T.w / 2)
                poke = (zc + T.w / 2) - E
            nlo, nhi = T.extreme(side)
            # covering cores (W+ boxes): guaranteed to cover the lines just outside E
            cov = []
            for k in keys:
                (clo, chi) = st["cores"][k][ax]
                Pm, Pp = clo - S / 2, chi - S / 2
                ok = (Pp < E <= Pm + S) if side in "LB" else (Pp <= E < Pm + S)
                if ok:
                    cov.append(k)
            o = 1 - ax
            if len(cov) == 4:
                cov.sort(key=lambda k: st["cores"][k][o])
                if not all(st["cores"][p][o][1] <= st["cores"][q][o][0] for p, q in zip(cov, cov[1:])):
                    cov = None
            else:
                cov = None
            opts = {"np": [np_]}
            for mm in range(5):
                P_lo = (E, F(mm)) if ax == 0 else (F(mm), E)
                P_hi = (E, mm + GAM) if ax == 0 else (mm + GAM, E)
                sl = [poke, dot(nlo, (P_lo[0] - x, P_lo[1] - y)) - HALF, dot(nhi, (P_hi[0] - x, P_hi[1] - y)) - HALF]
                if cov is not None:
                    if mm >= 1:
                        Yc = C[cov[mm - 1]][o] + S / 2
                        P = (E, Yc) if ax == 0 else (Yc, E)
                        sl.append(dot(nlo, (P[0] - x, P[1] - y)) - HALF)
                    if mm <= 3:
                        Yc = C[cov[mm]][o] - S / 2
                        P = (E, Yc) if ax == 0 else (Yc, E)
                        sl.append(dot(nhi, (P[0] - x, P[1] - y)) - HALF)
                opts[f"m{mm}"] = sl
            dis[f"pk:{i}:{side}"] = best(opts)
    # ---- tt
    for i, j in (itertools.combinations(range(N), 2) if "tt" in fams else []):
        opts = {}
        for o in (i, j):
            q = j if o == i else i
            for kk in "uv":
                n = Ts[o].u if kk == "u" else Ts[o].v
                K = HALF + (abs(dot(n, Ts[q].u)) + abs(dot(n, Ts[q].v))) / 2
                for g in (1, -1):
                    opts[f"{o}{kk}{g:+d}"] = [g * dot(n, (z[j][0] - z[i][0], z[j][1] - z[i][1])) - K]
        dis[f"tt:{i}:{j}"] = best(opts)
    # ---- tc (coupled) and ta (Lemma S2)
    for i in range(N):
        T, (x, y) = Ts[i], z[i]
        for k in keys:
            X, Y = C[k]
            K1 = (T.w + S) / 2
            K = HALF + S * T.w / 2
            opts = {"xr": [x - X - K1], "xl": [X - x - K1], "yu": [y - Y - K1], "yd": [Y - y - K1]}
            for kk in "uv":
                n = T.u if kk == "u" else T.v
                opts[kk + "+"] = [dot(n, (X - x, Y - y)) - K]
                opts[kk + "-"] = [-dot(n, (X - x, Y - y)) - K]
            if "tc" in fams:
                dis[f"tc:{i}:{k}"] = best(opts)
            K2 = (1 + T.W) / 2
            opts = {}
            for kk in "uv":
                n = T.u if kk == "u" else T.v
                opts[kk + "+"] = [dot(n, (X - x, Y - y)) - K2]
                opts[kk + "-"] = [-dot(n, (X - x, Y - y)) - K2]
            for s1 in (1, -1):
                for s2 in (1, -1):
                    opts[f"x{s1:+d}{s2:+d}"] = [s1 * (X - x) + s2 * (Y - y) / 64 - K2]
                    opts[f"y{s1:+d}{s2:+d}"] = [s1 * (Y - y) + s2 * (X - x) / 64 - K2]
            if "ta" in fams:
                dis[f"ta:{i}:{k}"] = best(opts)
    # ---- aa (Lemma S1) for ALL pairs of cores
    for a, b in (itertools.combinations(keys, 2) if "aa" in fams else []):
        dX, dY = C[b][0] - C[a][0], C[b][1] - C[a][1]
        # the 8 options; the best one equals max(|dX| + |dY|/64, |dY| + |dX|/64) - 1
        opts = {}
        for s1 in (1, -1):
            for s2 in (1, -1):
                opts[f"x{s1:+d}{s2:+d}"] = [s1 * dX + s2 * dY / 64 - 1]
                opts[f"y{s1:+d}{s2:+d}"] = [s1 * dY + s2 * dX / 64 - 1]
        bb = best(opts)
        need(bb[1] == max(abs(dX) + abs(dY) / 64, abs(dY) + abs(dX) / 64) - 1, "aa best option identity")
        dis[f"aa:{a}:{b}"] = bb
    worst = min(dis.items(), key=lambda kv: kv[1][1])
    bad = [k for k, v in dis.items() if v[1] < 0]
    res["disjunctions"] = len(dis)
    res["violated"] = bad
    res["worst"] = (worst[0], worst[1][0], worst[1][1])
    res["counts"] = {t: sum(1 for k in dis if k.startswith(t + ":")) for t in ("pk", "tt", "tc", "aa", "ta")}
    return res, dis


def main():
    ok = True
    for path in sys.argv[1:]:
        pt = json.load(open(path))
        res, dis = evaluate(pt)
        print(os.path.basename(path), "cells", pt["cells"], "signs", pt["signs"], "m", pt["m"],
              "| Z ok | ch rows", res["ch_rows"], "min %.4g" % float(res["ch_min"]),
              "| disjunctions", res["disjunctions"], res["counts"],
              "| violated", len(res["violated"]),
              "| worst", res["worst"][0], res["worst"][1], "%.6f" % float(res["worst"][2]))
        if res["violated"]:
            ok = False
            print("  VIOLATED:", res["violated"][:10])
    if not ok:
        raise SystemExit("ADV ROW EVAL FAIL")
    print("ADV ROW EVAL PASS")


if __name__ == "__main__":
    main()
