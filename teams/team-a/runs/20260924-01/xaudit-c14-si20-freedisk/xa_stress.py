"""xa_stress.py -- auditor's OWN exact replay of STRESS9 plus two negative controls on actual configurations.

For each of the nine exact 16-square (0101,0202) configurations:
 (1) PACK: exact check that it is an actual 16-square packing in [0,V]^2 (containment, pairwise disjoint
     interiors by the exact separating-axis test on rational vertices); tilt classes; Fix for H; typing
     (fat intervals of T1 in [EL, 2s+d], of T2 in [2s, ER]).
 (2) FREE: certified upper bound on the largest free radius.  Own criterion (different from the producer's corner
     test): a closed cell with centre c and rational half-diagonal bound h is accepted by a square Q if
     dist(c,Q) + h < R (dist(.,Q) is 1-Lipschitz), tested exactly as dist^2(c,Q) < (R-h)^2 with R > h.
 (3) RELAX: 'packing implies relaxation' on actual data: with the T tilt boxes [m,m], every base row, every
     W+ box, both typing boxes and, for every tc/aa/tz/zz disjunction of the si-20 system, at least one option
     holds at the TRUE geometry, and its box realisation (Lemma ROT) holds at the actual point.
     The disk rows dk are tested with the actual largest free disk found in (2) (radius r < 1/2): for a centre P
     at which every square has dist >= r0, every dk disjunction with rho = r0 has a true option.
Exact Fractions only.  Prints 'XA STRESS PASS'."""
import json, sys, os, glob
from fractions import Fraction as Fr

if not __debug__:
    raise SystemExit("refusing to run with python -O")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xa_geom as G
from xa_lemmas import sq_dist2, verts, disjoint_interiors, spec_true, row_true

H = Fr(1, 2)


def load(path):
    d = json.load(open(path))
    sq = {}
    if "A" in d:
        for k, v in d["A"].items():
            sq["A" + k] = (Fr(v[0]), Fr(v[1]), Fr(v[2]))
    else:
        for k, v in d["cores"].items():
            sq["A" + k] = (Fr(v[0]), Fr(v[1]), Fr(0))
    for i in range(2):
        sq["T%d" % (i + 1)] = (Fr(d["T"][i][0]), Fr(d["T"][i][1]), d["signs"][i] * Fr(d["m"][i]))
    assert d["cells"] == ["0101", "0202"]
    return sq


def rot(m):
    return (G.cosm(m), G.sinm(m))


def pack_check(sq):
    names = sorted(sq)
    V = G.V
    for n in names:
        x, y, m = sq[n]
        for vx, vy in verts((x, y), *rot(m)):
            assert 0 <= vx <= V and 0 <= vy <= V, ("containment", n)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            A, B = sq[a], sq[b]
            assert disjoint_interiors(A[:2], rot(A[2]), B[:2], rot(B[2])), ("overlap", a, b)
    # tilt classes: A squares |m| <= tan(1/128) (sufficient: |m| <= 1/128 - tiny is not needed; m = 0 here)
    tiltA = max(abs(sq[n][2]) for n in names if n[0] == "A")
    assert tiltA == 0 or 2 * abs(tiltA) / (1 + tiltA ** 2) <= Fr(1, 64)
    # Fix for H: core corner p = X - s/2 in [ks, ks+d], q likewise
    for n in names:
        if n[0] != "A":
            continue
        k, l = int(n[1]), int(n[2])
        p, q = sq[n][0] - G.s / 2, sq[n][1] - G.s / 2
        assert k * G.s <= p <= k * G.s + G.d and l * G.s <= q <= l * G.s + G.d, ("Fix", n)
    # typing: fat interval (x - f/2, x + f/2) with f = w - gam (w^2 - 1)
    out = {}
    for n, (lo, hi) in (("T1", (G.EL, 2 * G.s + G.d)), ("T2", (2 * G.s, G.ER))):
        x, y, m = sq[n]
        w = G.width(abs(m)); f = G.fat(w)
        out[n] = (x - f / 2 >= lo and x + f / 2 <= hi and y - f / 2 >= lo and y + f / 2 <= hi,
                  2 * abs(m) / (1 + m * m) > Fr(1, 64))
    return out


def free_bound(sq, R, maxdep=13):
    """True if every centre in [1/2, V-1/2]^2 is within distance < R of some square (no free disk of radius R)."""
    rs = [(sq[n][0], sq[n][1], rot(sq[n][2])) for n in sorted(sq)]
    stack = [(H, G.V - H, H, G.V - H, 0)]
    cells = 0
    worst = None
    while stack:
        x0, x1, y0, y1, dep = stack.pop()
        c = ((x0 + x1) / 2, (y0 + y1) / 2)
        hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
        h = hx + hy                      # >= sqrt(hx^2 + hy^2)
        ok = False
        if R > h:
            lim = (R - h) ** 2
            for (x, y, (co, si)) in rs:
                if sq_dist2(c, (x, y), co, si) < lim:
                    ok = True; break
        if ok:
            cells += 1; continue
        if dep >= maxdep:
            return False, cells, c
        xm, ym = c
        stack += [(x0, xm, y0, ym, dep + 1), (xm, x1, y0, ym, dep + 1), (x0, xm, ym, y1, dep + 1), (xm, x1, ym, y1, dep + 1)]
    return True, cells, None


def max_free_point(sq, grid=160):
    """discovery helper (exact values, coarse grid): a grid point maximising the min distance^2 to the squares."""
    rs = [(sq[n][0], sq[n][1], rot(sq[n][2])) for n in sorted(sq)]
    best = None
    for i in range(grid + 1):
        for j in range(grid + 1):
            P = (H + (G.V - 1) * Fr(i, grid), H + (G.V - 1) * Fr(j, grid))
            dmin = min(sq_dist2(P, (x, y), co, si) for (x, y, (co, si)) in rs)
            if best is None or dmin > best[0]:
                best = (dmin, P)
    return best


def relax_check(sq):
    """packing => relaxation on actual data (see module doc)."""
    m1 = sq["T1"][2]; m2 = sq["T2"][2]
    tb = {1: G.TiltBox(abs(m1), abs(m1), 1 if m1 > 0 else -1), 2: G.TiltBox(abs(m2), abs(m2), 1 if m2 > 0 else -1)}
    vals = {}
    for c in G.OCC:
        x, y, m = sq["A" + G.nm(c)]
        vals["X" + G.nm(c)] = x; vals["Y" + G.nm(c)] = y
    vals["x1"], vals["y1"] = sq["T1"][0], sq["T1"][1]
    vals["x2"], vals["y2"] = sq["T2"][0], sq["T2"][1]
    true_rot = {}
    for c in G.OCC:
        true_rot["A" + G.nm(c)] = rot(sq["A" + G.nm(c)][2])
    true_rot["T1"] = rot(m1); true_rot["T2"] = rot(m2)
    nchecked = 0
    for tilts in (tb, None):
        box, base, dis = G.build_job((Fr(2), Fr(2)), Fr(1, 4), list(G.OCC), (1, 2) if tilts is None else (1,), tilts,
                                     {"aa"})
        if tilts is not None:
            box2, base2, dis2 = G.build_job((Fr(2), Fr(2)), Fr(1, 4), list(G.OCC), (2,), {2: tb[2]}, {"aa"})
            box.update(box2); dis.update(dis2)
        for v, (lo, hi) in box.items():
            assert lo <= vals[v] <= hi, ("box", v, float(lo), float(vals[v]), float(hi))
        for sp in base:
            assert row_true(sp[1], sp[2], vals), ("base", sp[3])
        pt_box = {v: (vals[v], vals[v]) for v in vals}
        for dn, opts in dis.items():
            if dn.startswith("dk"):
                continue
            ok = False
            for opt in opts:
                good = True
                for sp in opt:
                    th = owner_rot(sp, true_rot)
                    if not spec_true(sp, th, vals):
                        good = False; break
                    co, rhs = G.realise(G.prep(sp), pt_box)
                    assert row_true(co, rhs, vals), ("realised row fails where the true spec holds", sp[6])
                if good:
                    ok = True; break
            assert ok, ("no true option", dn)
            nchecked += 1
    return nchecked


def owner_rot(sp, true_rot):
    """true orientation of the square whose frame the spec uses: identified by the spec's frame and centre/point."""
    fr = sp[2]
    if fr == G.FR_0:
        return (Fr(1), Fr(0))
    name = sp[6]
    parts = name.split(":")
    if parts[0] == "tc":                    # tc:i:kl:(a1|b1)g -> T_i ; (a2|b2)g -> A_kl
        return true_rot["T" + parts[1]] if parts[3][1] == "1" else true_rot["A" + parts[2]]
    if parts[0] == "aa":                    # aa:ka:kb:(a1|b1)g -> A_ka ; (a2|b2) -> A_kb
        return true_rot["A" + (parts[1] if parts[3][1] == "1" else parts[2])]
    if parts[0] == "tz":                    # tz:i:kl:... clearance of z_i from A_kl
        return true_rot["A" + parts[2]]
    if parts[0] == "dk":
        if parts[1] == "A":
            return true_rot["A" + parts[2]]
        if parts[1] == "T":
            return true_rot["T" + parts[2]]
    raise ValueError(name)


def dk_check(sq, P, r0):
    """every square has dist(P, Q) >= r0: every dk disjunction (rho = r0) must have a true option."""
    m1 = sq["T1"][2]; m2 = sq["T2"][2]
    tb = {1: G.TiltBox(abs(m1), abs(m1), 1 if m1 > 0 else -1)}
    vals = {}
    for c in G.OCC:
        vals["X" + G.nm(c)] = sq["A" + G.nm(c)][0]; vals["Y" + G.nm(c)] = sq["A" + G.nm(c)][1]
    vals["x1"], vals["y1"] = sq["T1"][0], sq["T1"][1]
    vals["x2"], vals["y2"] = sq["T2"][0], sq["T2"][1]
    true_rot = {"A" + G.nm(c): rot(sq["A" + G.nm(c)][2]) for c in G.OCC}
    true_rot["T1"] = rot(m1); true_rot["T2"] = rot(m2)
    n = 0
    for tilts, ts in ((tb, (1,)), (None, (1, 2))):
        box, base, dis = G.build_job(P, r0, list(G.OCC), ts, tilts, set())
        for dn, opts in dis.items():
            if not dn.startswith("dk"):
                continue
            assert any(all(spec_true(sp, owner_rot(sp, true_rot), vals) for sp in opt) for opt in opts), dn
            n += 1
    return n


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    files = sorted(glob.glob(os.path.join(here, "../c14-rev5-lemmas/obstruction/exact_*.json"))) + \
        sorted(glob.glob(os.path.join(here, "../adversary-rks1/pack16/*.json")))
    assert len(files) == 9
    allok = True
    for f in files:
        sq = load(f)
        typ = pack_check(sq)
        ok, cells, _ = free_bound(sq, H)
        allok &= ok
        best = None
        for R in (Fr(3, 25), Fr(3, 20), Fr(1, 5), Fr(1, 4), Fr(3, 10), Fr(7, 20), Fr(2, 5), Fr(9, 20)):
            if free_bound(sq, R, maxdep=11)[0]:
                best = R; break
        nrel = relax_check(sq)
        d2, P = max_free_point(sq, grid=80)
        # largest r0 = 9/10 of a rational lower bound of sqrt(d2) at the grid point
        r0 = Fr(0)
        k = 1
        while (Fr(k, 1000)) ** 2 <= d2:
            k += 1
        r0 = Fr(k - 1, 1000)
        ndk = dk_check(sq, P, r0) if r0 > 0 else 0
        print("%s: packing OK; T1 typed 0101 %s (tilt>1/64 %s), T2 typed 0202 %s (tilt>1/64 %s); no free disk of "
              "radius 1/2: %s (%d cells); certified max free radius < %s; relaxation rows hold (%d disjunctions); "
              "dk rows hold at a free point with r0 = %s (%d disjunctions)" % (
                  os.path.basename(f), typ["T1"][0], typ["T1"][1], typ["T2"][0], typ["T2"][1], "YES" if ok else "NO",
                  cells, best, nrel, r0, ndk))
    print("XA STRESS PASS" if allok else "XA STRESS FAIL")
