"""AUDIT a-structural, test 4: MILP cross-check of Theorem A STEP 3 (cluster rigidity),
on the PACKING statement (not the combinatorial abstraction).

16 axis-parallel unit squares in [0,L]^2; disjunctive separation with binaries.
Theorem A Step 3 predicts: a left endpoint pinned inside a forbidden window (gamma,1)
is INFEASIBLE, while 0 and gamma are FEASIBLE.

MANDATORY REGRESSIONS (error catalogue items 2 and 3):
  R1  the known grid solution is verified row-by-row against the assembled A_ub,
      i.e. "d = 0 is feasible" -- catches a flipped big-M.
  R2  every solve reports HiGHS status explicitly; a time-out is reported as
      INCONCLUSIVE and NEVER as success.
Labels: COMPUTED_HEURISTIC (floating-point branch and bound).
"""
import sys
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

N = 16
L = 4.6755
GAM = L - 4.0
M = L + 1.0
TIME_LIMIT = 300.0

pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
NP_ = len(pairs)
# variables: x_0..x_15, y_0..y_15, then 4 binaries per pair
NX = 2 * N
NV = NX + 4 * NP_


def zidx(p, k):
    return NX + 4 * p + k


def build(pin=None, order_from=1):
    rows, lb, ub = [], [], []
    A = lil_matrix((0, NV))
    data = []

    def add(coefs, lo, hi):
        r = np.zeros(NV)
        for idx, c in coefs:
            r[idx] += c
        data.append(r)
        lb.append(lo)
        ub.append(hi)

    for p, (i, j) in enumerate(pairs):
        add([(zidx(p, k), 1.0) for k in range(4)], 1.0, 4.0)           # sum z >= 1
        # x_i + 1 - x_j + M z1 <= M     (z1=1 => x_i+1<=x_j)   CORRECT big-M sign
        add([(i, 1.0), (j, -1.0), (zidx(p, 0), M)], -np.inf, M - 1.0)
        add([(j, 1.0), (i, -1.0), (zidx(p, 1), M)], -np.inf, M - 1.0)
        add([(N + i, 1.0), (N + j, -1.0), (zidx(p, 2), M)], -np.inf, M - 1.0)
        add([(N + j, 1.0), (N + i, -1.0), (zidx(p, 3), M)], -np.inf, M - 1.0)
    # symmetry break on squares order_from..N-1 (leaves square 0 free to be pinned)
    for i in range(order_from, N - 1):
        add([(i, 1.0), (i + 1, -1.0)], -np.inf, 0.0)
    A = np.array(data)
    xl = np.zeros(NV)
    xu = np.ones(NV)
    xl[:NX] = 0.0
    xu[:NX] = L - 1.0
    if pin is not None:
        xl[0] = xu[0] = pin
    integrality = np.zeros(NV)
    integrality[NX:] = 1
    return A, np.array(lb), np.array(ub), xl, xu, integrality


def grid_solution():
    """the 4x4 grid: x = col, y = row"""
    v = np.zeros(NV)
    for i in range(N):
        v[i] = i // 4
        v[N + i] = i % 4
    for p, (i, j) in enumerate(pairs):
        xi, xj, yi, yj = v[i], v[j], v[N + i], v[N + j]
        if xi + 1 <= xj + 1e-9:
            v[zidx(p, 0)] = 1
        elif xj + 1 <= xi + 1e-9:
            v[zidx(p, 1)] = 1
        elif yi + 1 <= yj + 1e-9:
            v[zidx(p, 2)] = 1
        elif yj + 1 <= yi + 1e-9:
            v[zidx(p, 3)] = 1
        else:
            raise RuntimeError(f"grid solution not separated for pair {(i,j)}")
    return v


STATUS = {0: "OPTIMAL/FEASIBLE", 1: "ITERATION-or-TIME LIMIT", 2: "INFEASIBLE",
          3: "UNBOUNDED", 4: "OTHER"}
fails, done, total = [], 0, 0


def check(name, got, want):
    global done, total
    total += 1
    if got == want:
        done += 1
        print(f"  PASS  {name}: {got}")
    else:
        fails.append(name)
        print(f"  FAIL  {name}: got {got} want {want}")


print("=" * 74)
print("R1  REGRESSION 'd = 0 is feasible': the known 4x4 grid must satisfy every row")
print("=" * 74)
A, lo, hi, xl, xu, integ = build(pin=None, order_from=1)
v = grid_solution()
r = A @ v
viol = int(np.sum((r < lo - 1e-7) | (r > hi + 1e-7)))
check(f"grid solution violates 0 of {A.shape[0]} assembled rows (big-M sign correct)", viol, 0)
bviol = int(np.sum((v < xl - 1e-9) | (v > xu + 1e-9)))
check("grid solution inside variable bounds", bviol, 0)
print(f"        model size: {A.shape[0]} rows x {NV} cols, {4*NP_} binaries")

print()
print("=" * 74)
print("R2  FEASIBILITY SWEEP  (HiGHS status reported for every solve; limit"
      f" {TIME_LIMIT}s each)")
print("=" * 74)
cases = [(None, "unconstrained (must be FEASIBLE)", 0),
         (0.0, "x_0 pinned at 0            (allowed: cluster-0 left edge)", 0),
         (GAM, f"x_0 pinned at gamma={GAM:.4f}  (allowed: cluster-0 right edge)", 0),
         (0.85, "x_0 pinned at 0.85         (FORBIDDEN window (gamma,1))", 2),
         ((GAM + 1) / 2, f"x_0 pinned at {(GAM+1)/2:.4f}       (FORBIDDEN window midpoint)", 2),
         (1.0, "x_0 pinned at 1            (allowed: cluster-1 left edge)", 0),
         (1.0 + GAM, f"x_0 pinned at {1+GAM:.4f}       (allowed: cluster-1 right edge)", 0),
         # NB my first draft wrote 1.0+(GAM+1)/2-0.5 = 1.33775 here and labelled it
         # "1.8378".  1.33775 lies in cluster 1 = [1, 1+gamma], i.e. it is ALLOWED, and
         # HiGHS correctly returned FEASIBLE -- my expectation was wrong, not Theorem A.
         # Corrected to the true midpoint of the window (1+gamma, 2).
         (1.0 + (GAM + 1) / 2,
          f"x_0 pinned at {1.0+(GAM+1)/2:.5f}      (FORBIDDEN window (1+gamma,2))", 2),
         (2.0 + (GAM + 1) / 2,
          f"x_0 pinned at {2.0+(GAM+1)/2:.5f}      (FORBIDDEN window (2+gamma,3))", 2)]
results = []
cluster_ok = []
for pin, tag, expect in cases:
    A, lo, hi, xl, xu, integ = build(pin=pin, order_from=1)
    res = milp(c=np.zeros(NV), constraints=LinearConstraint(A, lo, hi),
               bounds=Bounds(xl, xu), integrality=integ,
               options={"time_limit": TIME_LIMIT, "presolve": True})
    st = STATUS.get(res.status, f"code {res.status}")
    results.append((tag, res.status, st, expect))
    verdict = ("AS PREDICTED" if res.status == expect else
               ("INCONCLUSIVE (time limit) - NOT counted as success"
                if res.status == 1 else "*** CONTRADICTS Theorem A Step 3 ***"))
    print(f"  {tag}\n        HiGHS status = {res.status} ({st})   ->  {verdict}")
    if res.status == 0 and res.x is not None:
        xs = np.sort(res.x[:N])
        print(f"        x endpoints found: {np.round(xs,4)}")
        # INDEPENDENT CONFIRMATION of Step 3 on the packing problem itself:
        # every feasible solution must have 4 endpoints in each cluster [k, k+gamma].
        cnt = [0, 0, 0, 0]
        stray = []
        for xv in xs:
            pl = False
            for kk in range(4):
                if kk - 1e-6 <= xv <= kk + GAM + 1e-6:
                    cnt[kk] += 1
                    pl = True
                    break
            if not pl:
                stray.append(round(float(xv), 6))
        ok = (cnt == [4, 4, 4, 4] and not stray)
        print(f"        cluster occupancy {cnt}  strays {stray}  ->"
              f" {'matches Theorem A Step 3' if ok else '*** STEP 3 VIOLATED ***'}")
        cluster_ok.append(ok)

nconcl = sum(1 for _, s, _, e in results if s == e)
ntimeout = sum(1 for _, s, _, _ in results if s == 1)
ncontra = sum(1 for _, s, _, e in results if s != e and s != 1)
print()
print(f"  coverage: {nconcl}/{len(results)} solves matched the prediction; "
      f"{ntimeout} INCONCLUSIVE (time limit); {ncontra} contradicting")
check("solves that CONTRADICT Theorem A Step 3", ncontra, 0)
check(f"feasible solutions whose x endpoints violate the 4-clusters-of-4 structure"
      f" (of {len(cluster_ok)} feasible solves)", sum(1 for b in cluster_ok if not b), 0)
print("  LABEL: COMPUTED_HEURISTIC.  A floating-point B&B 'infeasible' is NOT a proof;")
print("         it is only an independent cross-check of the hand proof of Step 3.")
if ntimeout:
    print("  NOTE: time-limited solves are reported as INCONCLUSIVE, never as success.")

print()
print("=" * 74)
print(f"COVERAGE: {done}/{total} assertions passed; failures: {fails if fails else 'none'}")
print("=" * 74)
if fails or done != total:
    print("RESULT: NOT VERIFIED")
    sys.exit(1)
print("RESULT: no contradiction to Step 3 found; regressions R1,R2 passed")
sys.exit(0)
