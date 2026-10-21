"""Auditor's own exact replay of TEAM-A-R02-CORE-FACTS (F1-F7) and of the producer's r = 0 control witnesses.

Usage (from this directory): /opt/homebrew/bin/python3 xfacts.py out/xfacts.json
Inputs (read only): ../core-plus-x/run01_copy/cands/*.json (verbatim copies of the run-01 candidate files; their
sha256 is compared with the run-01 originals), ../core-plus-x/controls/ctl_r0_0{1,2}_plus.json,
../../../../../archive/legacy_workspace/candidate_data.json (E1).  Own code only (xk.py, xpoint.py).
Expected last line: XFACTS: ALL CONFIRMED
"""
import hashlib
import json
import os
import sys
from decimal import Decimal
from fractions import Fraction as Fr

import xk
import xpoint as xp
from xk import V, G, S, D_, DB, C, B

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, "..", "core-plus-x")
RUN01 = os.path.join(HERE, "..", "..", "20260922-01", "core-row-geometry", "cands")
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))


def load(path):
    return json.load(open(path))


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def Ksq(c, k):
    return xp.sq(c[k]["z"], c[k]["u"])


def main():
    out, ok = {}, True
    # provenance: copies equal the run-01 originals
    same = {}
    for fn in sorted(os.listdir(os.path.join(PROD, "run01_copy", "cands"))):
        a = os.path.join(PROD, "run01_copy", "cands", fn)
        b = os.path.join(RUN01, fn)
        same[fn] = os.path.exists(b) and sha(a) == sha(b)
    out["provenance run01_copy == run-01 originals"] = {"ok": all(same.values()), "files": same}
    ok &= all(same.values())

    # F1 / F2: PAIR-WITNESS (r = 3), p = (0, 7/4, 92/25)
    pw = load(os.path.join(PROD, "run01_copy", "cands", "PAIRW_p.json"))
    K1, K2 = Ksq(pw, "Q1"), Ksq(pw, "Q2")
    p = [Fr(t) for t in pw["p"]]
    r = pw["r"]
    at0 = xp.atoms_rcore(r, K1, K2, p, jb=False, an=True)
    bad0 = [(n, e) for n, e in at0 if e > 0]
    at1 = xp.atoms_rcore(r, K1, K2, p, jb=True, an=True)
    bad1 = [(n, e) for n, e in at1 if e > 0]
    f1 = (not bad0 and len(bad1) == 1 and bad1[0][0] == "JB row C2" and bad1[0][1] == Fr(5157563, 8400000))
    out["F1 PAIR-WITNESS: R_core^0 (+SC, +AN) holds; with JB only row C2 fails, excess 5157563/8400000"] = {
        "ok": f1, "atoms_noJB": len(at0), "violated_noJB": [(n, str(e)) for n, e in bad0],
        "violated_JB": [(n, str(e)) for n, e in bad1]}
    ok &= f1
    b = [3 * S + D_] * 3
    at2 = xp.atoms_rcore(r, K1, K2, p, b=b, jb=False, an=True)
    bad2 = [(n, e) for n, e in at2 if e > 0]
    f2 = not bad2 and b[0] == Fr(73827, 20000)
    out["F2 PAIR-WITNESS with b = 3s+d = 73827/20000 satisfies R_core+^0"] = {"ok": f2, "atoms": len(at2),
                                                                             "violated": [(n, str(e)) for n, e in bad2]}
    ok &= f2

    # F3: N1 (official s) and the s'-witness (own scale s' = 12303/12500): at most 2 cores outside G_1 u G_2
    for name, s_used in (("N1_nop.json", S), ("ALT_nop.json", Fr(12303, 12500))):
        c = load(os.path.join(PROD, "run01_copy", "cands", name))
        assert Fr(c["scale_s"]) == s_used
        rr = int(c["r"])
        d_used = V - 4 * s_used
        band = (rr * s_used + d_used, (rr + 1) * s_used)
        shs = [xk.hshadow(Ksq(c, k), band) for k in ("Q1", "Q2")]
        forb = [z for z in shs if z is not None]
        comps = xk.free_components(forb)
        cnt = sum(int((v - u) // s_used) for u, v in comps)
        good = cnt <= 2
        out["F3 %s: max number of disjoint open s-intervals outside G_x(Q1) u G_x(Q2)" % name] = {
            "ok": good, "count": cnt, "s": str(s_used), "components": [(str(u), str(v)) for u, v in comps]}
        ok &= good

    # F4: NCORE_r1
    nc = load(os.path.join(PROD, "run01_copy", "cands", "NCORE_r1.json"))
    N1, N2 = Ksq(nc, "Q1"), Ksq(nc, "Q2")
    pn = [Fr(t) for t in nc["p"]]
    at4 = xp.atoms_rcore(1, N1, N2, pn, jb=True, an=False)
    bad4 = [(n, e) for n, e in at4 if e > 0]
    mx = max(e for n, e in bad4)
    f4 = len(bad4) == 9 and mx == Fr(2236627, 164795400000)
    out["F4 NCORE_r1 violates R_core in 9 atoms, max excess 2236627/164795400000"] = {
        "ok": f4, "n_violated": len(bad4), "max": str(mx), "violated": [(n, str(e)) for n, e in bad4],
        "SC": str(xp.f_of(N1) + xp.f_of(N2) - DB)}
    ok &= f4

    # F5: core 3 of NCORE_r1 has no vertical position b in [s, s+d]: the set of b for which the open core
    # (p3, p3+s) x (b, b+s) meets int Q_j is the open interval (lo_j - s, hi_j), (lo_j, hi_j) = y-projection of
    # int Q_j cap {p3 < x < p3+s}; check [s, s+d] inside the union of the two open intervals.
    strip = (pn[2], pn[2] + S)
    ivs = []
    for K in (N1, N2):
        vs = xp.vshadow(K, strip)
        if vs is not None:
            ivs.append((vs[0] - S, vs[1]))
    f5 = xk.covers(ivs, S, S + D_)
    out["F5 NCORE_r1: every b in [s, s+d] makes core 3 meet int Q1 or int Q2"] = {
        "ok": f5, "open b-intervals": [(str(a), str(bb)) for a, bb in ivs], "range": [str(S), str(S + D_)]}
    ok &= f5

    # F6: NCORE_r1's Q1 satisfies (H1)-(H4) of Lemma 6 and core 2 covers x = 2s from the left
    X, Y = 2 * S, 2 * S + D_
    hyp = xp.lemma6star_point(N1, 1, 1, X, Y, Fr(2), 2 + G)
    wb = (N1[2] * (2 + G - X) + N1[3] * (Y - 2))
    f6 = hyp and pn[1] < X <= pn[1] + S and wb == Fr(57409449, 57410000)
    out["F6 NCORE_r1 Q1 satisfies Lemma 6 hypotheses; core 2 covers 2s from the left"] = {
        "ok": f6, "width_bound": str(wb)}
    ok &= f6

    # F7: E1 has at most 10 unsigned tilts <= 1/64.  Own test: tilt <= 1/64 implies tan(tilt) <= tan(1/64) < 1/63.99;
    # we count squares with min(|c|,|s|)/max(|c|,|s|) <= 1/63.99 (an over-count of the small tilts).
    e1 = load(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json"))
    sqs = e1["squares"]
    ratios = []
    for q in sqs:
        cc, ss = abs(Fr(Decimal(q["cos"]))), abs(Fr(Decimal(q["sin"])))
        ratios.append(min(cc, ss) / max(cc, ss))
    # tan(1/64) <= 1/64 + (1/64)^3/3 * 1.01 (tan x <= x + x^3/3 + x^5/7.. ; for x <= 1/64 the tail is tiny)
    tan_up = Fr(1, 64) + Fr(1, 64) ** 3 / 3 + Fr(1, 64) ** 5   # tan x < x + x^3/3 + x^5 for 0 < x < 1/2
    thr = Fr(100, 6399)
    assert tan_up < thr
    small = sum(1 for q in ratios if q <= thr)
    big_margin = min(abs(q - thr) for q in ratios)
    f7 = len(sqs) == 17 and small <= 10
    out["F7 E1 (17 squares) has at most 10 tilts <= 1/64"] = {"ok": f7, "n_squares": len(sqs), "count_leq": small,
                                                            "min |ratio - 1/63.99|": float(big_margin)}
    ok &= f7

    # producer's r = 0 controls: exact R_core+^0 (+SC +AN) witnesses failing only JB row C1
    for fn in ("ctl_r0_01_plus.json", "ctl_r0_02_plus.json"):
        c = load(os.path.join(PROD, "controls", fn))
        Q1, Q2 = Ksq(c, "Q1"), Ksq(c, "Q2")
        pc = [Fr(t) for t in c["p"]]
        bc = [Fr(t) for t in c["b"]]
        a0 = xp.atoms_rcore(0, Q1, Q2, pc, b=bc, jb=False, an=True)
        v0 = [(n, e) for n, e in a0 if e > 0]
        a1 = xp.atoms_rcore(0, Q1, Q2, pc, b=bc, jb=True, an=True)
        v1 = [(n, e) for n, e in a1 if e > 0 and n.startswith("JB row")]
        # the p-free point relaxation R_cert without JB must hold (the certificate engine must not kill it with JB off)
        feas_nojb, why_nojb = xp.point_rcert(0, Q1, Q2, jb=False)
        feas_jb, why_jb = xp.point_rcert(0, Q1, Q2, jb=True)
        good = not v0 and feas_nojb and not feas_jb
        out["control %s" % fn] = {"ok": good, "atoms": len(a0), "violated_noJB": [(n, str(e)) for n, e in v0],
                                  "JB rows violated": [(n, float(e)) for n, e in v1],
                                  "R_cert(noJB) feasible": feas_nojb, "R_cert(JB) violations": why_jb}
        ok &= good
    # PAIR-WITNESS is also R_cert(noJB)-feasible at r = 3
    fe, why = xp.point_rcert(3, K1, K2, jb=False)
    fe2, why2 = xp.point_rcert(3, K1, K2, jb=True)
    out["control PAIR-WITNESS point R_cert(noJB) feasible, R_cert(JB) infeasible"] = {"ok": fe and not fe2,
                                                                                        "JB violations": why2}
    ok &= fe and not fe2
    for k, v in out.items():
        print(("OK   " if v["ok"] else "FAIL ") + k)
    if len(sys.argv) > 1:
        json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
    print("XFACTS: ALL CONFIRMED" if ok else "XFACTS: SOME CHECK FAILED")


if __name__ == "__main__":
    main()
