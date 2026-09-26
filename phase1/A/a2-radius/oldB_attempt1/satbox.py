"""(2a) SAT-branch validity and inactive-constraint persistence over the box B(r) = {|z|_inf <= r}
for the squares of chart B (and of chart A), certified with arb interval arithmetic.

For a contact pair {i,j} of E1 (both in the chart), the 8 candidate separating lines are the edge lines
(o, m), o in {i,j}, m = 0..3 (for closed convex polygons with disjoint interiors some edge line of one of
them weakly separates; line (o,m) separates iff n_{o,m}.(P_{q,k} - a_o) - 1/2 >= 0 for k = 0..3).
Certificate: for every candidate line that is NOT E1-tight, a vertex k with sup_{B(r)} g_{o,m,q,k} < 0.
Then on B(r) every separating line of the pair is E1-tight, so the rows of that tight line (its E1-zero
vertices) hold: z satisfies all rows of the branch that picks, for each multi-line pair, a separating
tight line.
Inactive pairs: a candidate line (o,m) with inf_{B(r)} g_{o,m,q,k} > 0 for all k (stays strictly separated).
Walls not in the E1 wall-zero list: inf_{B(r)} > 0 at L = U.
Usage: satbox.py r_num r_den [chart]  -> prints result; with --write writes sat_validity.json
"""
import sys, json, time
from fractions import Fraction
from a2common import *

INV = CH.INV


def certify(r, chart="B", verbose=False):
    ch = CH.chart_def(chart)
    S = set(ch["squares"])
    res = dict(chart=chart, r=fstr(r), contact_pairs=[], inactive_pairs=[], walls=None, ok=True)
    worst_nt = None
    for p in INV["contact_pairs"]:
        i, j = p["pair"]
        if i not in S or j not in S:
            continue
        tight = {(tl["owner"], tl["edge"]) for tl in p["tight_lines"]}
        ent = dict(pair=[i, j], tight=sorted([list(x) for x in tight]), nontight=[])
        for o in (i, j):
            q = j if o == i else i
            for m in range(4):
                if (o, m) in tight:
                    continue
                best = None
                for k in range(4):
                    v = row_value_arb(("pair", o, m, q, k), r)
                    up = q_up(v, 48)
                    if best is None or up < best[1]:
                        best = (k, up)
                ok = best[1] < 0
                ent["nontight"].append(dict(owner=o, edge=m, other=q, witness_vertex=best[0], sup_upper=fstr(best[1]), ok=ok))
                if not ok:
                    res["ok"] = False
                if worst_nt is None or best[1] > worst_nt[0]:
                    worst_nt = (best[1], (i, j, o, m, best[0]))
        res["contact_pairs"].append(ent)
    contact = {tuple(sorted(p["pair"])) for p in INV["contact_pairs"]}
    worst_in = None
    sq = sorted(S)
    for a in range(len(sq)):
        for b in range(a + 1, len(sq)):
            i, j = sq[a], sq[b]
            if (i, j) in contact:
                continue
            best = None
            for o in (i, j):
                q = j if o == i else i
                for m in range(4):
                    lows = [q_low(row_value_arb(("pair", o, m, q, k), r), 48) for k in range(4)]
                    mn = min(lows)
                    if best is None or mn > best[0]:
                        best = (mn, o, m)
            ok = best[0] > 0
            res["inactive_pairs"].append(dict(pair=[i, j], owner=best[1], edge=best[2], inf_lower=fstr(best[0]), ok=ok))
            if not ok:
                res["ok"] = False
            if worst_in is None or best[0] < worst_in[0]:
                worst_in = (best[0], (i, j, best[1], best[2]))
    wz = {(w[0], w[1], w[2]) for w in INV["wall_zeros"]}
    wmin = None
    nw = 0
    for i in sq:
        for k in range(4):
            for w in ("x>=0", "y>=0", "x<=L", "y<=L"):
                if (i, k, w) in wz:
                    continue
                lo = q_low(row_value_arb(("wall", i, k, w), r), 48)
                nw += 1
                if wmin is None or lo < wmin[0]:
                    wmin = (lo, (i, k, w))
    res["walls"] = dict(n_inactive=nw, min_inf_lower=fstr(wmin[0]), at=list(wmin[1]), ok=wmin[0] > 0)
    if not wmin[0] > 0:
        res["ok"] = False
    res["worst_nontight"] = dict(sup_upper=fstr(worst_nt[0]), float=float(worst_nt[0]), at=list(worst_nt[1]))
    res["worst_inactive_pair"] = dict(inf_lower=fstr(worst_in[0]), float=float(worst_in[0]), at=list(worst_in[1]))
    res["n_contact_pairs"] = len(res["contact_pairs"])
    res["n_nontight_lines"] = sum(len(e["nontight"]) for e in res["contact_pairs"])
    res["n_inactive_pairs"] = len(res["inactive_pairs"])
    if verbose:
        print("chart %s r=%s ok=%s  pairs=%d nontight=%d worst_nt=%.6f at %s  inactive=%d worst_gap=%.6f at %s  walls min %.4f" % (
            chart, float(r), res["ok"], res["n_contact_pairs"], res["n_nontight_lines"], float(worst_nt[0]), worst_nt[1],
            res["n_inactive_pairs"], float(worst_in[0]), worst_in[1], float(wmin[0])), flush=True)
    return res


if __name__ == "__main__":
    t0 = time.time()
    if len(sys.argv) > 1 and sys.argv[1] == "--scan":
        for r in [Fraction(0), Fraction(1, 200), Fraction(1, 125), Fraction(1, 100), Fraction(3, 250), Fraction(1, 80), Fraction(1, 64), Fraction(1, 50)]:
            certify(r, "B", verbose=True)
        print("time %.1fs" % (time.time() - t0))
    else:
        r = Fraction(int(sys.argv[1]), int(sys.argv[2]))
        out = {}
        for chname in ("B", "A"):
            out[chname] = certify(r, chname, verbose=True)
        out["r_cap"] = fstr(r)
        out["all_ok"] = all(out[c]["ok"] for c in ("B", "A"))
        blob = json.dumps(out, indent=1).encode()
        open("sat_validity.json", "wb").write(blob)
        print("sat_validity.json all_ok=%s sha256 %s time %.1fs" % (out["all_ok"], hashlib.sha256(blob).hexdigest(), time.time() - t0))
