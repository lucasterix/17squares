"""(2b) Rigorous second-order bounds for every row of charts A and B over the box B(r_cap).

For each row g_r (C^infinity, g_r(0) = 0) we certify rational numbers
    Hd_r[a]   >= sup_{B(r_cap)} max(H_r[a,a], 0)              (diagonal, positive part)
    Ho_r[a,b] >= sup_{B(r_cap)} |H_r[a,b]|     (a < b)          (off-diagonal)
so that for every z in B(r_cap) with |z_a| <= beta_a * delta:
    g_r(z) - grad g_r(0).z  <=  (delta^2 / 2) * q_r(beta),
    q_r(beta) = sum_a Hd_r[a] beta_a^2 + 2 sum_{a<b} Ho_r[a,b] beta_a beta_b
(Taylor with integral remainder along the segment [0,z], which lies in the convex box).
K_r := q_r(1) is the scalar constant.  Row side variable dL enters linearly (no Hessian).
Also checks: at r = 0 the arb Hessian encloses the exact Hessian of rows_exact.json (a1), same sparsity.
Usage: hessbox.py r_num r_den  -> hess_bounds.json
"""
import sys, json, time
from fractions import Fraction
from a2common import *

t0 = time.time()
r = Fraction(int(sys.argv[1]), int(sys.argv[2]))
RE = json.load(open(A1 + "/rows_exact.json"))["rows"]
specs = set()
for name in ("A", "B"):
    for sel, rows in CH.selections(CH.chart_def(name)):
        specs.update(rows)
specs = sorted(specs, key=CH.spec_str)
out = dict(r_cap=fstr(r), description=__doc__, rows={})
nchk = 0
for sp in specs:
    sid = CH.spec_str(sp)
    # consistency with a1's exact Hessian at E1
    H0 = row_hess_arb(sp, Fraction(0))
    ex = RE[sid]["hess"]
    keys0 = {"%s|%s" % (vname(a), vname(b)) for (a, b), v in H0.items() if not v.contains(0) or not (v.mid() == 0 and v.rad() == 0)}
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
    Hb = row_hess_arb(sp, r)
    ents = []
    Ksum = Fraction(0)
    for (a, b), v in sorted(Hb.items(), key=lambda kv: (vkey(kv[0][0]), vkey(kv[0][1]))):
        if a == b:
            bd = max(q_up(v, 48), Fraction(0))
            Ksum += bd
        else:
            bd = q_up(v.abs_upper() if hasattr(v, "abs_upper") else v, 48)
            bd = q_up(arb(v.abs_upper()), 48)
            Ksum += 2 * bd
        ents.append([vname(a), vname(b), fstr(bd)])
    grad, dL = CH.row_grad(sp)
    out["rows"][sid] = dict(entries=ents, K=fstr(Ksum), K_float=float(Ksum), dL=dL)
kmax = max(v["K_float"] for v in out["rows"].values())
out["n_rows"] = len(out["rows"])
out["n_checked_vs_rows_exact"] = nchk
blob = json.dumps(out, indent=0).encode()
open("hess_bounds.json", "wb").write(blob)
for sid, v in sorted(out["rows"].items(), key=lambda kv: -kv[1]["K_float"])[:8]:
    print("  K=%.6f  %s" % (v["K_float"], sid))
print("hess_bounds.json: r_cap=%s rows=%d, %d exact-Hessian entries enclosed at E1, max K_r = %.6f, sha256 %s, %.1fs" % (
    fstr(r), len(out["rows"]), nchk, kmax, hashlib.sha256(blob).hexdigest(), time.time() - t0))
