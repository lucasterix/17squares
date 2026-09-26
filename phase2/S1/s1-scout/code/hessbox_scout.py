"""p2-s1-scout copy of a2-radius/hessbox.py with r_cap up to 1/5 (FLOAT use in scouting; arb enclosures of row Hessians)."""
"""(1) Rigorous second-order bounds for every row of chart B' over the box B(r_cap) = {|z|_inf <= r_cap}.

For each row g_r (C^infinity, g_r(0) = 0) we certify rational numbers (denominators 2^48, rounded UP)
    Hd_r[a]   >= sup_{B(r_cap)} max(H_r[a,a], 0)              (diagonal, positive part)
    Ho_r[a,b] >= sup_{B(r_cap)} |H_r[a,b]|     (a < b)          (off-diagonal)
so that for every z in B(r_cap) with |z_a| <= beta_a * delta:
    R_r(z) := g_r(z) - grad g_r(0).z  <=  (delta^2 / 2) * q_r(beta),
    q_r(beta) = sum_a Hd_r[a] beta_a^2 + 2 sum_{a<b} Ho_r[a,b] beta_a beta_b
(Taylor with integral remainder along the segment [0,z], which lies in the convex box B(r_cap)).
K_r := q_r(1).  The side variable dL enters the rows linearly (no Hessian).
Checks: at r = 0 the arb Hessian encloses the EXACT Hessian of rows_exact_Bprime.json (a1b) entry by entry,
and every entry absent there contains 0 (same sparsity).
Usage: hessbox.py r_num r_den  -> hess_bounds_<r_num>_<r_den>.json
"""
import sys, json, time
from fractions import Fraction
from a2common import *

t0 = time.time()
r = Fraction(int(sys.argv[1]), int(sys.argv[2]))
assert 0 < r <= Fraction(1, 5)  # SCOUT: row-function Hessian enclosures only; SAT validity beyond 17/1000 NOT implied
RE = json.load(open(A1B + "/rows_exact_Bprime.json"))["rows"]
specs = sorted(SPEC.values(), key=CH.spec_str)
assert len(specs) == 63 and set(RE) == {CH.spec_str(s) for s in specs}, "row set differs from rows_exact_Bprime"
out = dict(chart=CHART, r_cap=fstr(r), description=__doc__,
           rows_exact_sha256=sha256_file(A1B + "/rows_exact_Bprime.json"), rows={})
nchk = 0
for sp in specs:
    sid = CH.spec_str(sp)
    H0 = row_hess_arb(sp, Fraction(0))
    ex = RE[sid]["hess"]
    for kk, lst in ex.items():
        va, vb = kk.split("|")
        a = (int(va.split(":")[0]), va.split(":")[1]); b = (int(vb.split(":")[0]), vb.split(":")[1])
        key = (a, b) if vkey(a) <= vkey(b) else (b, a)
        e = enclose(K.from_json(lst))
        assert key in H0, (sid, kk)
        assert H0[key].overlaps(e), (sid, kk, H0[key], e)
        nchk += 1
    for (a, b), v in H0.items():
        kk1 = "%s|%s" % (vname(a), vname(b)); kk2 = "%s|%s" % (vname(b), vname(a))
        if kk1 not in ex and kk2 not in ex:
            assert v.contains(0), ("entry nonzero in arb but absent in rows_exact", sid, kk1, v)
    # value at E1 is 0 (arb contains 0) and the box value enclosure (informational)
    assert row_value_arb(sp, Fraction(0)).contains(0), sid
    Hb = row_hess_arb(sp, r)
    ents = []
    Ksum = Fraction(0)
    for (a, b), v in sorted(Hb.items(), key=lambda kv: (vkey(kv[0][0]), vkey(kv[0][1]))):
        if a == b:
            bd = max(q_up(v, 48), Fraction(0))
            Ksum += bd
        else:
            bd = q_up(arb(v.abs_upper()), 48)
            Ksum += 2 * bd
        ents.append([vname(a), vname(b), fstr(bd)])
    grad, dL = CH.row_grad(sp)
    out["rows"][sid] = dict(entries=ents, K=fstr(Ksum), K_float=float(Ksum), dL=dL)
kmax = max(v["K_float"] for v in out["rows"].values())
out["n_rows"] = len(out["rows"])
out["n_checked_vs_rows_exact"] = nchk
out["K_max"] = max((Fraction(v["K"]) for v in out["rows"].values()))
out["K_max"] = fstr(out["K_max"])
blob = json.dumps(out, indent=0).encode()
fn = "../data/hess_bounds_%d_%d.json" % (r.numerator, r.denominator)
open(fn, "wb").write(blob)
for sid, v in sorted(out["rows"].items(), key=lambda kv: -kv[1]["K_float"])[:6]:
    print("  K=%.6f  %s" % (v["K_float"], sid))
print("  shelfmid:6 entries:", out["rows"]["shelfmid:6"]["entries"])
print("%s: r_cap=%s rows=%d, %d exact-Hessian entries enclosed at E1, max K_r = %.6f, sha256 %s, %.1fs" % (
    fn, fstr(r), len(out["rows"]), nchk, kmax, hashlib.sha256(blob).hexdigest(), time.time() - t0))
