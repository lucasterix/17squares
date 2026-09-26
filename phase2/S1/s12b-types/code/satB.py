"""p2-s12b-types  SAT-branch validity, implementation B (independent of satA.py: different library, formula and data path).

* library: mpmath.iv (interval arithmetic of mpmath, 60 digits), NOT python-flint;
* E1 data: own loader of phase1/shared/e1_exact.json (sha256 checked): t0 as the exact isolating interval, every
  K-element by interval Horner; angles are never formed: a pose angle th_E1 + phi is represented by
  cos = c cos phi - s sin phi, sin = s cos phi + c sin phi with phi an interval;
* formula: VERTEX form of SAT (local_e1_v2.tex Lemma sat): line (o,m) separates iff g_{o,m,q,k} =
  n_{o,m}.(P_{q,k} - a_o) - 1/2 >= 0 for all four vertices k; a line is excluded on a box if some vertex has
  g < 0 on the whole box (natural interval extension; own bisection of undecided boxes up to depth 12);
* inventory: contact pairs and tight lines are re-derived from E1 (a pair is in contact iff the max over its 8
  lines of min_k g_k contains 0; a line is tight iff min_k g_k contains 0), not read from any file.
Modes:
  verify <cert.json> : re-verify satA's certificate: the leaf paths of every line must form a complete bisection tree
                       of the r-box, every leaf must be excluded, and the certified line set must equal the set of
                       non-tight lines of the 15 core contact pairs minus the 3 alternative lines.
  search <r>         : own search (root box + bisection), used for negative controls at radii where lines genuinely
                       separate.
Exit 0 iff everything verifies.  Usage: satB.py verify <cert.json> | satB.py search <r> [--pairs core|all]"""
import sys, os, json, hashlib, time
from fractions import Fraction
from mpmath import iv, mpf

iv.dps = 60
t00 = time.time()
E1PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
raw = open(E1PATH, "rb").read()
assert hashlib.sha256(raw).hexdigest() == "c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b"
DJ = json.loads(raw)


def ivq(fr):
    fr = Fraction(fr)
    return iv.mpf(fr.numerator) / iv.mpf(fr.denominator)


def hornerq(desc, x):
    r = Fraction(0)
    for c in desc:
        r = r * x + Fraction(c)
    return r


ta, tb = (Fraction(v) for v in DJ["t0_isolating_interval"])
assert hornerq(DJ["P_t_desc"], ta) * hornerq(DJ["P_t_desc"], tb) < 0
T0 = iv.mpf([ivq(ta).a, ivq(tb).b])


def kval(asc):
    r = iv.mpf(0)
    for c in reversed(asc):
        r = r * T0 + ivq(c)
    return r


POSE = {}
for rec in DJ["squares"]:
    POSE[rec["i"]] = (kval(rec["x"]), kval(rec["y"]), kval(rec["cos"]), kval(rec["sin"]))
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
ALT = {(3, 6): (6, 0), (3, 15): (15, 0), (7, 8): (7, 3)}
EPS = ((1, 1), (-1, 1), (-1, -1), (1, -1))
HALF = iv.mpf(1) / 2


def pose_box(i, b):
    """b = (dx, dy, dphi) intervals (offsets); returns x, y, cos, sin intervals"""
    x0, y0, c0, s0 = POSE[i]
    cp, sp = iv.cos(b[2]), iv.sin(b[2])
    return x0 + b[0], y0 + b[1], c0 * cp - s0 * sp, s0 * cp + c0 * sp


def normal(c, s, m):
    return [(c, s), (-s, c), (-c, -s), (s, -c)][m]


def gvals(o, m, q, bo, bq):
    xo, yo, co, so = pose_box(o, bo)
    xq, yq, cq, sq = pose_box(q, bq)
    nx, ny = normal(co, so, m)
    out = []
    for (e1, e2) in EPS:
        px = xq + (e1 * cq - e2 * sq) / 2
        py = yq + (e1 * sq + e2 * cq) / 2
        out.append(nx * (px - xo) + ny * (py - yo) - HALF)
    return out


def excluded_on(o, m, q, bo, bq):
    return any(g.b < 0 for g in gvals(o, m, q, bo, bq))


def excluded_bisect(o, m, q, box, depth=0, maxdepth=12):
    """box: list of 6 (lo, hi) Fractions (x_o,y_o,t_o,x_q,y_q,t_q offsets)"""
    I = [iv.mpf([ivq(lo).a, ivq(hi).b]) for (lo, hi) in box]
    if excluded_on(o, m, q, I[:3], I[3:]):
        return True
    if depth >= maxdepth:
        return False
    k = max(range(6), key=lambda j: (box[j][1] - box[j][0], -j))
    lo, hi = box[k]; mid = (lo + hi) / 2
    b1 = list(box); b2 = list(box); b1[k] = (lo, mid); b2[k] = (mid, hi)
    return excluded_bisect(o, m, q, b1, depth + 1, maxdepth) and excluded_bisect(o, m, q, b2, depth + 1, maxdepth)


def inventory(which):
    """re-derive contact pairs and line kinds at E1 (point boxes)"""
    Z = [iv.mpf(0)] * 3
    ids = CORE if which == "core" else list(range(17))
    pairs = []
    kinds = {}
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            i, j = ids[a], ids[b]
            best = None; lk = {}
            for (o, q) in ((i, j), (j, i)):
                for m in range(4):
                    g = gvals(o, m, q, Z, Z)
                    mn = min(g, key=lambda v: v.b)   # interval with smallest upper end
                    lo = min(v.a for v in g); hi = min(v.b for v in g)   # enclosure of min_k g_k
                    lk[(o, m, q)] = (lo, hi)
                    best = hi if best is None else max(best, hi)
            # contact iff max_line min_k g_k = 0, i.e. some line has an enclosure containing 0 of tiny width
            tight = [key for key, (lo, hi) in lk.items() if lo <= 0 <= hi and hi - lo < mpf(10) ** -40]
            sep = [key for key, (lo, hi) in lk.items() if lo > 0]
            if tight and not sep:
                pairs.append((i, j))
                for key, (lo, hi) in lk.items():
                    if key in tight:
                        kinds[key] = "T"
                    elif hi < 0:
                        kinds[key] = "A" if ALT.get((i, j)) == (key[0], key[1]) else "N"
                    else:
                        raise RuntimeError("undecided line %s" % (key,))
            elif not tight and not sep:
                raise RuntimeError("pair %s: no separating line at E1 (overlap?)" % ((i, j),))
    return pairs, kinds


def build_box(path, r):
    box = [(-r, r)] * 6
    for t in range(0, len(path), 2):
        k = int(path[t]); side = path[t + 1]
        lo, hi = box[k]; mid = (lo + hi) / 2
        box = list(box); box[k] = (lo, mid) if side == "L" else (mid, hi)
    return box


def complete(paths):
    """exact check that the paths form a complete binary bisection tree (both children of every internal node,
    same split dimension for siblings, no leaf is a prefix of another)"""
    if paths == [""]:
        return True
    if "" in paths or not paths:
        return False
    dims = {p[0] for p in paths}
    if len(dims) != 1:
        return False
    L = [p[2:] for p in paths if p[1] == "L"]; R = [p[2:] for p in paths if p[1] == "R"]
    if len(L) + len(R) != len(paths):
        return False
    return complete(sorted(L)) and complete(sorted(R))


if __name__ == "__main__":
    mode = sys.argv[1]
    which = sys.argv[sys.argv.index("--pairs") + 1] if "--pairs" in sys.argv else "core"
    pairs, kinds = inventory(which)
    nT = sum(1 for v in kinds.values() if v == "T"); nN = sum(1 for v in kinds.values() if v == "N")
    print("inventory (%s): %d contact pairs %s; tight lines %d, non-tight %d, alternative %d (%.1fs)" % (
        which, len(pairs), pairs, nT, nN, sum(1 for v in kinds.values() if v == "A"), time.time() - t00), flush=True)
    ok = True
    rep = dict(mode=mode, pairs=[list(p) for p in pairs], n_tight=nT, n_nontight=nN)
    if mode == "verify":
        cert = json.load(open(sys.argv[2]))
        r = Fraction(cert["r"])
        rep["r"] = cert["r"]; rep["cert_sha256"] = hashlib.sha256(open(sys.argv[2], "rb").read()).hexdigest()
        certified = {}
        nleaf = 0
        for L in cert["lines"]:
            key = (L["owner"], L["edge"], L["other"])
            kd = kinds.get(key)
            if kd not in ("N",):
                print("REJECT: certificate line %s is of kind %s (only non-tight, non-alternative lines may be certified)" % (key, kd)); ok = False; continue
            if not complete(sorted(L["leaves"])):
                print("REJECT: leaves of line %s do not form a complete bisection tree" % (key,)); ok = False; continue
            good = True
            for p in L["leaves"]:
                nleaf += 1
                if not excluded_bisect(key[0], key[1], key[2], build_box(p, r)):
                    print("REJECT: leaf %r of line %s not verified in the vertex form" % (p, key)); good = False; ok = False; break
            if good:
                certified[key] = True
        need = {k for k, v in kinds.items() if v == "N"}
        missing = need - set(certified)
        if missing:
            print("REJECT: %d non-tight lines have no verified certificate: %s" % (len(missing), sorted(missing)[:10])); ok = False
        rep.update(certified=len(certified), needed=len(need), leaves_verified=nleaf)
        print("verify r=%s: certified %d of %d required non-tight lines, %d leaves (%.1fs)" % (cert["r"], len(certified), len(need), nleaf, time.time() - t00))
    else:
        r = Fraction(sys.argv[2])
        rep["r"] = sys.argv[2]
        notex = []
        for key, kd in sorted(kinds.items()):
            if kd == "T":
                continue
            ex = excluded_bisect(key[0], key[1], key[2], [(-r, r)] * 6, maxdepth=6 if kd == "A" else 12)
            if not ex:
                notex.append((key, kd))
        rep["not_excluded"] = [[list(k), kd] for k, kd in notex]
        ok = not any(kd == "N" for k, kd in notex)
        print("search r=%s: not excluded: %s (%.1fs)" % (sys.argv[2], notex, time.time() - t00))
    rep["PASS"] = ok
    tag = os.path.basename(sys.argv[2]).replace(".json", "").replace("/", "_")
    json.dump(rep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "satB_%s_%s.json" % (mode, tag)), "w"), indent=1)
    print("RESULT", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
