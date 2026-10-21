"""TEAM-A-R02-CORE-FACTS: exact replay of the run-01 facts with the OWN kernel (cpx_exact.py), plus two new exact facts.

Usage: /opt/homebrew/bin/python3 facts_replay.py [out/facts.json]
Inputs (read-only): run-01 candidate files (teams/team-a/runs/20260922-01/core-row-geometry/cands/*.json, copied
verbatim into run01_copy/cands/), archive/legacy_workspace/candidate_data.json (E1).
Expected final line: ALL FACTS CONFIRMED.
"""
import json
import os
import sys
from decimal import Decimal
from fractions import Fraction as Fr

from cpx_exact import V, GAMMA, S, DD, DBIG, C, Sq, gap_sq_rect, band_shadow, corner_lemma_left
from rcoreplus_check import evaluate

HERE = os.path.dirname(os.path.abspath(__file__))
CANDS = os.path.join(HERE, "run01_copy", "cands")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))


def cand(name):
    c = json.load(open(os.path.join(CANDS, name)))
    return {"r": c["r"], "Q1": c["Q1"], "Q2": c["Q2"], **({"p": c["p"]} if "p" in c else {})}


def vertical_kill_certificate(q_list, xint, r, max_pieces=200):
    """Certificate that NO b in [rs, rs+d] makes the open core xint x (b, b+s) disjoint from int Q_1 and int Q_2.
    For fixed xint the separating-axis gap g_j(b) is a maximum of affine functions of b, hence convex; a convex
    function that is < 0 at both ends of an interval is < 0 on it.  Pieces [c_t, c_t+1] with a killer j having
    g_j(c_t) < 0 and g_j(c_t+1) < 0 are produced greedily by exact rational bisection (dyadic cut points)."""
    lo, hi = r * S, r * S + DD
    g = lambda j, bb: gap_sq_rect(q_list[j], xint, (bb, bb + S))
    pieces = []
    c = lo
    while True:
        best = None
        for j in range(len(q_list)):
            if g(j, c) >= 0:
                continue
            if g(j, hi) < 0:
                e = hi
            else:
                a, e2 = c, hi
                for _ in range(40):
                    m = (a + e2) / 2
                    if g(j, m) < 0:
                        a = m
                    else:
                        e2 = m
                e = a
            if e > c and (best is None or e > best[1]):
                best = (j, e)
        if best is None:
            return None, pieces
        j, e = best
        assert g(j, c) < 0 and g(j, e) < 0
        pieces.append({"from": str(c), "to": str(e), "killer": "Q%d" % (j + 1),
                       "gap_from": str(g(j, c)), "gap_to": str(g(j, e))})
        if e == hi:
            return True, pieces
        c = e
        if len(pieces) > max_pieces:
            return None, pieces


def admissible_b(q_list, xint, r, steps=4000):
    """Find an explicit b in [rs, rs+d] with the full open core disjoint from both squares (exact check), or None."""
    lo, hi = r * S, r * S + DD
    best = None
    for t in range(steps + 1):
        bb = lo + (hi - lo) * Fr(t, steps)
        m = min(gap_sq_rect(q, xint, (bb, bb + S)) for q in q_list)
        if best is None or m > best[0]:
            best = (m, bb)
    return best if best[0] >= 0 else None


def main():
    out = {}
    ok = True
    # F1: PAIR-WITNESS with cores p = (0, 7/4, 92/25), r = 3
    pw = cand("PAIRW_p.json")
    r0 = evaluate(dict(pw, jb=False))
    r1 = evaluate(dict(pw, jb=True))
    bad1 = [a for a in r1["atoms"] if not a["ok"]]
    f1 = (r0["status"] == "PASS" and len(bad1) == 1 and bad1[0]["atom"].startswith("JB row C2")
          and Fr(bad1[0]["excess"]) == Fr(5157563, 8400000))
    out["F1 PAIR-WITNESS in R_core^0, only JB row C2 fails"] = {"ok": f1, "R_core^0": r0["status"],
                                                               "R_core violated": [(a["atom"], a["excess"]) for a in bad1]}
    ok &= f1
    # F2: PAIR-WITNESS also admits vertical positions: explicit b for every core (R_core+^0 witness)
    Q = [Sq(pw["Q1"]["z"], pw["Q1"]["u"]), Sq(pw["Q2"]["z"], pw["Q2"]["u"])]
    p = [Fr(t) for t in pw["p"]]
    bs = []
    for i in range(3):
        res = admissible_b(Q, (p[i], p[i] + S), 3)
        bs.append(None if res is None else res[1])
    f2 = all(bb is not None for bb in bs)
    if f2:
        r2 = evaluate(dict(pw, jb=False, b=[str(bb) for bb in bs]))
        f2 = r2["status"] == "PASS"
        out["F2 PAIR-WITNESS in R_core+^0 (explicit b)"] = {"ok": f2, "b": [str(bb) for bb in bs],
                                                             "status": r2["status"], "atoms": r2["atoms_total"]}
    ok &= f2
    # F3: N1 and the s'-witness (p-free): the complement of G_x(Q1) u G_x(Q2) holds only 2 disjoint s-intervals.
    #     (N1 at the official scale; the s'-witness is evaluated at ITS scale s' = 12303/12500.)
    for name, s_used in (("N1_nop.json", S), ("ALT_nop.json", Fr(12303, 12500))):
        c = json.load(open(os.path.join(CANDS, name)))
        r = int(c["r"])
        qs = [Sq(c[k]["z"], c[k]["u"]) for k in ("Q1", "Q2")]
        d_used = V - 4 * s_used
        band = (r * s_used + d_used, (r + 1) * s_used)
        sh = sorted(band_shadow(q, 0, band) for q in qs)
        comps, cur = [], Fr(0)
        for a, bnd in sh:
            if a > cur:
                comps.append((cur, a))
            cur = max(cur, bnd)
        if cur < V:
            comps.append((cur, V))
        cnt = sum(((bnd - a) / s_used).__floor__() for a, bnd in comps)
        good = cnt == 2
        out["F3 %s: max disjoint open s-intervals outside the shadows" % name] = {
            "ok": good, "count": cnt, "components": [(str(a), str(bnd)) for a, bnd in comps], "s": str(s_used)}
        ok &= good
    # F4: NCORE_r1: every violated R_core atom is <= 2236627/164795400000 (eps level)
    nc = cand("NCORE_r1.json")
    r4 = evaluate(dict(nc, jb=True))
    bad4 = [a for a in r4["atoms"] if not a["ok"]]
    f4 = r4["status"] == "FAIL" and max(Fr(a["excess"]) for a in bad4) == Fr(2236627, 164795400000)
    out["F4 NCORE_r1 eps-level near-miss of R_core"] = {"ok": f4, "violated": [(a["atom"], a["excess"]) for a in bad4]}
    ok &= f4
    # F5: NCORE_r1: core 3 has no admissible vertical position (own convexity certificate)
    Qn = [Sq(nc["Q1"]["z"], nc["Q1"]["u"]), Sq(nc["Q2"]["z"], nc["Q2"]["u"])]
    pn = [Fr(t) for t in nc["p"]]
    kill, pieces = vertical_kill_certificate(Qn, (pn[2], pn[2] + S), 1)
    f5 = kill is True
    out["F5 NCORE_r1 killed by R_core+ (core 3)"] = {"ok": f5, "pieces": pieces}
    ok &= f5
    # F6 (new): the corner lemma applies to NCORE_r1's diamond (core 2 covers x = 2s from the left)
    applies, data = corner_lemma_left(Qn[0])
    f6 = applies and pn[1] < 2 * S <= pn[1] + S
    out["F6 corner lemma applies to NCORE_r1 Q1"] = {"ok": f6, "width_bound": str(data.get("width_bound")),
                                                     "violated line": data.get("violates")}
    ok &= f6
    # F7: E1 is outside the fifteen-core class: at most 10 unsigned tilts <= 1/64 (60-digit decimals as rationals)
    e1 = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    small = 0
    for sqd in e1["squares"]:
        c_, s_ = Fr(Decimal(sqd["cos"])), Fr(Decimal(sqd["sin"]))
        # unsigned tilt <= 1/64  <=>  min(|c|,|s|)/max(|c|,|s|) <= tan(1/64); tan(1/64) < 1/63.99
        ratio = min(abs(c_), abs(s_)) / max(abs(c_), abs(s_))
        if ratio <= Fr(1, 6399) * 100:
            small += 1
    f7 = small <= 10
    out["F7 E1 has at most 10 tilts <= 1/64 (not in the fifteen-core class)"] = {"ok": f7, "count_leq": small}
    ok &= f7
    out["ALL"] = ok
    for k, v in out.items():
        if k != "ALL":
            print(("OK   " if v["ok"] else "FAIL ") + k)
    if len(sys.argv) > 1:
        json.dump(out, open(sys.argv[1], "w"), indent=1)
    print("ALL FACTS CONFIRMED" if ok else "SOME FACT FAILED")


if __name__ == "__main__":
    main()
