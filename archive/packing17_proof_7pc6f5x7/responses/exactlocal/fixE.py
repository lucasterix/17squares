"""REGRESSION (ii), done BRANCHWISE (the disjunction, not the conjunction)."""
import sys, json, itertools
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal')
import kexact as K
from kexact import ksign, kc, ZERO, ONE, NV
from setup import ROWS, CONTACTS, BAD, rowinfo, A
import numpy as np
from lpdisc import solve_I2, solve_I1

d = [ZERO]*NV
d[27] = kc(K.fmpq(1,2)); d[28] = kc(K.fmpq(1,2)); d[29] = ONE      # square 9: a9'=(1/2,1/2), theta9'=1
WALLS = [k for k,r in enumerate(ROWS) if r[0].startswith("wall")]
BROWS = {}
for k,(nm,gr,tag) in enumerate(ROWS):
    if tag[0]=="wall" or k in BAD: continue
    p,om = rowinfo(k)
    if p in CONTACTS and om in CONTACTS[p]: BROWS.setdefault((p,om), []).append(k)

def dd(k):
    acc = ZERO
    for i,v in ROWS[k][1].items():
        if not d[i].is_zero(): acc = acc + v*d[i]
    return ksign(acc)

print("wall atoms: directional derivative signs (all must be >= 0):")
wbad = [(k,ROWS[k][0],dd(k)) for k in WALLS if dd(k) < 0]
print("   violations:", wbad)
ok_branches = {}
for p, ts in CONTACTS.items():
    good = [om for om in ts if all(dd(k) >= 0 for k in BROWS[(p,om)])]
    ok_branches[p] = good
    print(f"   pair {p}: tight branches {ts} -> admissible for d: {good}")
witness = {p: g[0] for p,g in ok_branches.items() if g}
missing = [p for p,g in ok_branches.items() if not g]
print("pairs with NO branch admitting d:", missing)
assert not missing and not wbad, "square-9 direction is not in ANY branchwise tangent cone"
rs = sorted(set(WALLS + [k for p,om in witness.items() for k in BROWS[(p,om)]]))
print(f"\nWITNESSING assignment uses {len(rs)} genuine atoms (17 squares, one branch per contact).")
print("EXACT: grad g_k . d >= 0 for every one of them:",
      all(dd(k) >= 0 for k in rs), " and d_theta9 = 1 != 0  => square 9 ROTATES.")
for s in (1,-1):
    ok,mu,rho,sup,r = solve_I2(rs, 9, s)
    print(f"  I2 for j=9 s={s:+d} on the WITNESSING branch set: feasible={ok} status={r.status} ({r.message[:40]})")
ok,lam,sup,r = solve_I1(rs)
print(f"  I1 on the WITNESSING branch set: feasible={ok} status={r.status} support={len(sup) if ok else None}")
json.dump({"witness_branches": {str(k):list(v) for k,v in witness.items()},
           "n_atoms": len(rs), "wall_violations": wbad,
           "ok_branches": {str(k):[list(x) for x in v] for k,v in ok_branches.items()}},
          open("regression_square9.json","w"), indent=1)
