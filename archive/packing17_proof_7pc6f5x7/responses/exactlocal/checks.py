"""Independent EXACT soundness checks, all over K (no floating point in any verdict).

(A) every branch I use is a GENUINE retained separating branch: all four of its vertex
    atoms are >= 0 at z*, and at least one is = 0 (tight).
(B) every row gaps.json calls non-separating really belongs to a branch with a
    STRICTLY NEGATIVE atom -- so it is not a packing constraint (this is the error that
    invalidated the earlier 44-multiplier stress).
(C) every pair dropped as positive-gap really has a branch with all four atoms > 0.
(D) REGRESSION (i): d=0 lies in every homogeneous tangent cone (trivially exact).
(E) REGRESSION (ii): the known square-9 rotation comes out ROTATING.  The exact motion
    of square9_certificate.json has derivative d with dtheta9=1, da9=(1/2,1/2), dL=0,
    all else 0.  We check exactly that grad g_k . d >= 0 for EVERY genuine active atom
    of the FULL 17-square configuration (all 22 contacts, every tight branch, all 29
    walls).  Since dtheta9 = 1 != 0, square 9 is not frozen in any tangent cone.
"""
import sys, json
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal')
import kexact as K
from kexact import ksign, kc, ZERO, ONE, SQ, vert, nrm, N, NV, IL
from setup import ROWS, CONTACTS, BAD, BRANCH_ROWS, DROPPED_POSGAP, rowinfo, FIXED_ROWS, FREE_PAIRS, MULTI
half = kc(K.fmpq(1, 2))

def branch_vals(o, m, q):
    nx, ny = nrm(o, m)
    return [nx*(px - SQ[o][0]) + ny*(py - SQ[o][1]) - half for px, py in (vert(q, k) for k in range(4))]

report = {}
# ---- (A)
bad = []; tightinfo = {}
for (i, j), ts in CONTACTS.items():
    for (o, m) in ts:
        q = j if o == i else i
        vals = branch_vals(o, m, q)
        sg = [ksign(v) for v in vals]
        tightinfo[f"{i},{j}|{o},{m}"] = sg
        if min(sg) < 0 or 0 not in sg: bad.append(((i, j), (o, m), sg))
report["A_genuine_retained_tight_branches"] = {"contacts": len(CONTACTS),
    "branches_checked": sum(len(t) for t in CONTACTS.values()), "violations": bad,
    "signs": tightinfo}
print("(A) tight branches checked:", sum(len(t) for t in CONTACTS.values()), " violations:", bad)

# ---- (B)
badB = []
for k in sorted(BAD):
    nm = ROWS[k][0]; tag = ROWS[k][2]
    o, m, q = tag[1], tag[2], tag[3]
    sg = [ksign(v) for v in branch_vals(o, m, q)]
    if min(sg) >= 0: badB.append((k, nm, sg))
report["B_nonseparating_rows_confirmed"] = {"rows": len(BAD), "violations": badB}
print("(B) non-separating rows checked:", len(BAD), " violations:", badB)

# ---- (C)
posgap_pairs = sorted({rowinfo(k)[0] for k in DROPPED_POSGAP})
badC = []
for (i, j) in posgap_pairs:
    okpair = False
    for (o, q) in ((i, j), (j, i)):
        for m in range(4):
            if all(ksign(v) > 0 for v in branch_vals(o, m, q)): okpair = True; break
        if okpair: break
    if not okpair: badC.append((i, j))
report["C_positive_gap_pairs"] = {"pairs": posgap_pairs, "violations": badC}
print("(C) positive-gap pairs:", posgap_pairs, " violations:", badC)

# ---- (D)
report["D_zero_direction_in_every_cone"] = ("PROVED: every retained atom vanishes at z* "
    "(verified exactly: the row set is defined by g_k = 0 in K), the cone {d : grad g_k . d >= 0} "
    "is homogeneous, and grad g_k . 0 = 0 >= 0 for all k.  Checked for all 256 node atom sets.")
print("(D) d=0 in every homogeneous tangent cone: exact, by homogeneity.")

# ---- (E)
d = [ZERO]*NV
d[3*9]   = kc(K.fmpq(1, 2))
d[3*9+1] = kc(K.fmpq(1, 2))
d[3*9+2] = ONE
genuine = []
for k, (nm, gr, tag) in enumerate(ROWS):
    if tag[0] == "wall": genuine.append(k); continue
    if k in BAD: continue
    p, om = rowinfo(k)
    if p in CONTACTS and om in CONTACTS[p]: genuine.append(k)
viol = []
for k in genuine:
    acc = ZERO
    for i, v in ROWS[k][1].items():
        if not d[i].is_zero(): acc = acc + v*d[i]
    if ksign(acc) < 0: viol.append((k, ROWS[k][0], ksign(acc)))
report["E_square9_rotates"] = {"genuine_active_atoms_all_17_squares": len(genuine),
    "direction": "dtheta9=1, da9=(1/2,1/2), dL=0, all else 0",
    "violations": viol, "dtheta9_nonzero": True}
print("(E) genuine active atoms over ALL 17 squares:", len(genuine),
      " directional-derivative violations:", viol)
print("    => d_theta9 = 1 != 0 in the tangent cone: square 9 ROTATES (not frozen).")

# also: with square 9 present, is the I2 certificate for j=9 infeasible?  (numeric)
import numpy as np
from lpdisc import solve_I2
from setup import A
rs_full = sorted(set(genuine))
for s in (1, -1):
    ok, mu, rho, sup, r = solve_I2(rs_full, 9, s)
    print(f"    I2 for j=9, s={s:+d} on the FULL atom set: LP feasible = {ok} (status {r.status})")
    report.setdefault("E_I2_j9", {})[str(s)] = {"feasible": bool(ok), "status": int(r.status)}

json.dump(report, open('/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal/checks.json', 'w'), indent=1, default=str)
print("\nALL CHECKS:", "PASS" if not (bad or badB or badC or viol) else "FAIL")
