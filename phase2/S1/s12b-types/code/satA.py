"""p2-s12b-types  SAT-branch validity for the 15 core contact pairs at radius r (item (a)) and the line inventory for
branch completion (item (b)).  Implementation A: python-flint arb (prec 200), SUPPORT form of SAT, first-order box
enclosure, 6-D bisection.  Produces a certificate (leaf boxes) that implementation B (satB.py, mpmath.iv, vertex form)
re-verifies independently.

Geometry (local_e1_v2.tex Lemma satw, BEWIESEN): for owner o, edge m, other square q,
    G_{o,m} = n_{o,m}(th_o) . (a_q - a_o) - 1/2 - w(th_q - th_o),   w(phi) = (|cos phi| + |sin phi|)/2,
equals min_k g_{o,m,q,k}; the line (o,m) separates the pair iff G_{o,m} >= 0.
Box enclosure (Lemma encl (ii),(iii)): over a product box with centre c and half-widths (hx_o,hy_o,ht_o,hx_q,hy_q,ht_q),
d = a_q - a_o in d_c +- (r_x, r_y) (r_x = hx_o + hx_q, ...), D = sqrt((|d_cx|+r_x)^2 + (|d_cy|+r_y)^2):
    G <= n(t_oc).d_c + |n_x| r_x + |n_y| r_y + ht_o D - 1/2 - w(t_qc - t_oc) + (sqrt2/2)(ht_o + ht_q).
A non-tight line is EXCLUDED on the r-box if this bound is < 0 on every leaf of a bisection tree.

Poses: both squares within r of their E1 poses (sup norm on centres, angle representative within r of the E1 value).
Line labels use that representative (edge m has outer normal (cos(th+m pi/2), sin(th+m pi/2))).
Classification at E1 (arb): tight if |G| < 1e-40, non-tight if G < 0 (anything else = failure).

Usage: satA.py <r e.g. 3/100> <outtag> [--maxdepth N] [--pairs core|all]
Exit 0 iff every non-tight line other than the three designated alternative lines is excluded and no tight line is
excluded.  The alternative lines 6:0|3, 15:0|3, 7:3|8 are attempted and reported (expected: NOT excluded at r=3/100)."""
import sys, os, json, time, hashlib
from fractions import Fraction
from flint import arb, fmpq, ctx

ctx.prec = 200
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "inputs"))
import e1arb
from e1arb import SQ

r_s = sys.argv[1]; outtag = sys.argv[2]
MAXDEPTH = int(sys.argv[sys.argv.index("--maxdepth") + 1]) if "--maxdepth" in sys.argv else 18
ALTDEPTH = 10          # alternative lines are only reported; shallow search
WHICH = sys.argv[sys.argv.index("--pairs") + 1] if "--pairs" in sys.argv else "core"
RF = Fraction(r_s); RQ = fmpq(RF.numerator, RF.denominator)
PI = arb.pi(); HALF = arb(fmpq(1, 2)); SQ2H = arb(2).sqrt() / 2
CORE = {0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16}
# the 22 E1 contact pairs (Prop. e1(d) of local_e1_v2.tex); tight lines are recomputed below, not read from a file
PAIRS = [(0, 5), (0, 8), (3, 8), (11, 12), (11, 16), (12, 16), (0, 10), (0, 14), (1, 7), (3, 6), (3, 15), (5, 16),
         (7, 8), (7, 10), (7, 15), (2, 6), (2, 9), (6, 9), (3, 13), (4, 8), (4, 16), (12, 13)]
ALT = {(3, 6): (6, 0), (3, 15): (15, 0), (7, 8): (7, 3)}      # alternative (non-tight) lines: owner, edge


def G_point(o, m, q):
    """G_{o,m} at the exact E1 poses (arb ball)"""
    A, B = SQ[o], SQ[q]
    ang = A["th"] + m * PI / 2
    n = (ang.cos(), ang.sin())
    ph = B["th"] - A["th"]
    w = (abs(ph.cos()) + abs(ph.sin())) / 2
    return n[0] * (B["x"] - A["x"]) + n[1] * (B["y"] - A["y"]) - HALF - w


def G_ub(o, m, q, box):
    """rigorous upper bound (arb ball, use .upper()) of G_{o,m} over box = ((c, h) x 6) in the order
    x_o, y_o, t_o, x_q, y_q, t_q, where c are offsets from the E1 pose and h half-widths (fmpq)"""
    (cxo, hxo), (cyo, hyo), (cto, hto), (cxq, hxq), (cyq, hyq), (ctq, htq) = box
    A, B = SQ[o], SQ[q]
    to = A["th"] + cto; tq = B["th"] + ctq
    dcx = (B["x"] + cxq) - (A["x"] + cxo); dcy = (B["y"] + cyq) - (A["y"] + cyo)
    rx = arb(hxo + hxq); ry = arb(hyo + hyq)
    D = ((abs(dcx) + rx) ** 2 + (abs(dcy) + ry) ** 2).sqrt()
    ang = to + m * PI / 2
    nx, ny = ang.cos(), ang.sin()
    ph = tq - to
    w = (abs(ph.cos()) + abs(ph.sin())) / 2
    return nx * dcx + ny * dcy + abs(nx) * rx + abs(ny) * ry + arb(hto) * D - HALF - w + SQ2H * arb(hto + htq)


def excluded_tree(o, m, q, maxdepth):
    """bisection over the 6-D r-box; returns (ok, leaves, nodes).  A leaf is a path string over 'dimension+side',
    e.g. '2L0R' = split dim 2 take lower half, then split dim 0 take upper half.  Splits always halve the widest
    dimension (ties: lowest index), so the path determines the box; the path is stored anyway."""
    leaves = []; nodes = [0]; worst = [None]

    def rec(box, path, depth):
        nodes[0] += 1
        ub = G_ub(o, m, q, box)
        if ub < 0:
            leaves.append(path)
            v = float(ub.upper()) if hasattr(ub, "upper") else float(ub.mid() + ub.rad())
            worst[0] = v if worst[0] is None else max(worst[0], v)
            return True
        if depth >= maxdepth:
            return False
        k = max(range(6), key=lambda j: (box[j][1], -j))
        c, h = box[k]
        h2 = h / 2
        lo = list(box); hi = list(box)
        lo[k] = (c - h2, h2); hi[k] = (c + h2, h2)
        return rec(tuple(lo), path + "%dL" % k, depth + 1) and rec(tuple(hi), path + "%dR" % k, depth + 1)

    root = tuple((fmpq(0), RQ) for _ in range(6))
    ok = rec(root, "", 0)
    return ok, leaves, nodes[0], worst[0]


if __name__ == "__main__":
    t0 = time.time()
    raw = open(e1arb.E1PATH, "rb").read()
    rep = dict(r=r_s, maxdepth=MAXDEPTH, pairs=WHICH, e1_sha256=hashlib.sha256(raw).hexdigest(), lines=[])
    cert = dict(r=r_s, lines=[])
    nN = nNex = nT = nTex = 0; fails = []
    for (i, j) in PAIRS:
        if WHICH == "core" and not ({i, j} <= CORE):
            continue
        for (o, q) in ((i, j), (j, i)):
            for m in range(4):
                G0 = G_point(o, m, q)
                if abs(G0) < fmpq(1, 10 ** 40):
                    kind = "T"
                elif G0 < 0:
                    kind = "A" if ALT.get((i, j)) == (o, m) else "N"
                else:
                    kind = "?"
                    fails.append("line %d:%d|%d has G > 0 or undecided at E1" % (o, m, q))
                rec = dict(pair=[i, j], owner=o, edge=m, other=q, kind=kind, G_E1=float(G0.mid()))
                if kind == "T":
                    nT += 1
                    ub = G_ub(o, m, q, tuple((fmpq(0), RQ) for _ in range(6)))
                    rec["full_box_ub"] = float(ub.mid())
                    if ub < 0:
                        nTex += 1; fails.append("tight line %d:%d|%d excluded (impossible)" % (o, m, q))
                    rep["lines"].append(rec); continue
                ok, leaves, nodes, worst = excluded_tree(o, m, q, ALTDEPTH if kind == "A" else MAXDEPTH)
                rec.update(excluded=ok, leaves=len(leaves) if ok else None, nodes=nodes, worst_leaf_ub=worst)
                if kind == "N":
                    nN += 1
                    if ok:
                        nNex += 1
                        cert["lines"].append(dict(pair=[i, j], owner=o, edge=m, other=q, leaves=leaves))
                    else:
                        fails.append("non-tight line %d:%d|%d NOT excluded at r=%s" % (o, m, q, r_s))
                else:
                    rec["expected"] = "alternative line (reported only)"
                    if ok:
                        cert["lines"].append(dict(pair=[i, j], owner=o, edge=m, other=q, leaves=leaves, alternative=True))
                rep["lines"].append(rec)
                print("pair (%d,%d) line %d:%d|%d kind %s G(E1) %+.5f -> %s (nodes %d, leaves %s, worst leaf ub %s) %.1fs" % (
                    i, j, o, m, q, kind, float(G0.mid()), "EXCLUDED" if ok else "not excluded", nodes,
                    len(leaves) if ok else "-", "%.5f" % worst if worst is not None else "-", time.time() - t0), flush=True)
    rep.update(nontight=nN, nontight_excluded=nNex, tight=nT, tight_excluded=nTex, fails=fails,
               PASS=(nN == nNex and nTex == 0 and not any("E1" in f for f in fails)), seconds=round(time.time() - t0, 1))
    json.dump(cert, open(os.path.join(HERE, "..", "data", "satA_cert_%s.json" % outtag), "w"))
    json.dump(rep, open(os.path.join(HERE, "..", "data", "satA_report_%s.json" % outtag), "w"), indent=1)
    print("SUMMARY r=%s: non-tight (excluding the 3 alternatives) %d, excluded %d; tight %d, wrongly excluded %d; alternatives: %s" % (
        r_s, nN, nNex, nT, nTex, [(l["owner"], l["edge"], l["other"], l["excluded"]) for l in rep["lines"] if l["kind"] == "A"]))
    for f in fails:
        print("  FAIL:", f)
    print("RESULT", "PASS" if rep["PASS"] else "FAIL", "(%.1fs)" % (time.time() - t0))
    sys.exit(0 if rep["PASS"] else 1)
