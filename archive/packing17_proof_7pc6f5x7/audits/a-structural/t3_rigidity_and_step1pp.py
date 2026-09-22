"""AUDIT a-structural, test 3.
(A) EXACT (not sampled) test of the Step-3 rigidity equivalence claimed in REPORT S10(2).
    max over alpha is computed from BREAKPOINTS with Fraction arithmetic, so each instance
    is decided exactly; only the choice of instances is random.
(B) EXACT counterexample to REPORT Theorem A'' STEP 1''  ("x in C_i for k indices => k<=4")
    and to the pointwise budget inequality proposed in REPORT S11.
Exit 0 only if every stated expectation is met and coverage is complete.
"""
import sys
import random
from fractions import Fraction as F
from exact_q2 import q2, axis_square, interiors_disjoint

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


# ---------------------------------------------------------------- (A) rigidity
def max_n_exact(xs, gamma):
    """EXACT max over generic alpha in (gamma,1) of max_i n_i(alpha),
    n_i(alpha) = #{m : alpha+i-1 < x_m < alpha+i}.  Breakpoints only, no sampling."""
    bps = set([gamma, F(1)])
    for x in xs:
        for i in range(4):
            for c in (x - i + 1, x - i):
                if gamma < c < 1:
                    bps.add(F(c))
    b = sorted(bps)
    best = 0
    witnesses = []
    for a1, a2 in zip(b, b[1:]):
        al = (a1 + a2) / 2                       # generic alpha, exact rational
        for i in range(4):
            lo, hi = al + i - 1, al + i
            n = sum(1 for x in xs if lo < x < hi)
            if n > best:
                best, witnesses = n, [(al, i, n)]
    return best, witnesses


def in_clusters(xs, gamma):
    """all x_m in [k,k+gamma], k=0..3, with exactly 4 in each"""
    cnt = [0, 0, 0, 0]
    for x in xs:
        placed = False
        for k in range(4):
            if k <= x <= k + gamma:
                cnt[k] += 1
                placed = True
                break
        if not placed:
            return False
    return cnt == [4, 4, 4, 4]


print("=" * 74)
print("(A) STEP-3 RIGIDITY:  'max_i n_i(alpha) <= 4 for all generic alpha in (gamma,1)'")
print("    <=>  'the 16 x_m lie in the 4 clusters [k,k+gamma], 4 in each'   (REPORT S10(2))")
print("=" * 74)
L = F(46755, 10000)          # 4.6755, just under U
gamma = L - 4                # 0.6755
print(f"    L = {float(L)}   gamma = {float(gamma)}   window (gamma,1) = ({float(gamma)},1)")

# targeted instances
grid = [F(0), F(1), F(2), F(3)] * 4
m, wts = max_n_exact(grid, gamma)
check("perfect grid {0,1,2,3}x4: in clusters", in_clusters(grid, gamma), True)
check("perfect grid: max_i n_i", m, 4)

spread = [F(0), F(1, 10), F(1, 2), gamma,
          F(1), F(11, 10), F(3, 2), 1 + gamma,
          F(2), F(21, 10), F(5, 2), 2 + gamma,
          F(3), F(31, 10), F(7, 2), 3 + gamma]
m, _ = max_n_exact(spread, gamma)
check("in-cluster spread incl. both endpoints: in clusters", in_clusters(spread, gamma), True)
check("in-cluster spread: max_i n_i", m, 4)

bad = list(grid)
bad[0] = F(85, 100)          # 0.85, inside the forbidden window (0.6755, 1)
m, wts = max_n_exact(bad, gamma)
check("one endpoint at 0.85 (forbidden window): in clusters", in_clusters(bad, gamma), False)
check("one endpoint at 0.85: max_i n_i (proof predicts 5)", m, 5)
print(f"        witness alpha = {float(wts[0][0]):.6f}, i = {wts[0][1]}")

# also test the OTHER two windows explicitly (report only checked one)
for wlo, whi, tag in [(1 + gamma, 2, "(1+gamma,2)"), (2 + gamma, 3, "(2+gamma,3)")]:
    bad2 = list(grid)
    bad2[0] = (wlo + whi) / 2
    m2, _ = max_n_exact(bad2, gamma)
    check(f"one endpoint inside window {tag}: max_i n_i = 5", m2, 5)

# Boundary values of each cluster must be ALLOWED.  NB: the perturbed multiset must keep
# FOUR members per cluster -- moving a 0 to 1 gives cluster sizes 3,5,4,4 and legitimately
# yields max n_i = 5.  (My first version of this test had that wrong expectation; the
# report's claim was right and my expectation was wrong.  Recorded, not hidden.)
mis = list(grid)
mis[0] = F(1)                      # cluster sizes 3,5,4,4 -- NOT 4 in each
m_mis, _ = max_n_exact(mis, gamma)
check("control: moving 0 -> 1 breaks 4-per-cluster, so max_i n_i = 5 (expected)", m_mis, 5)
check("control: and in_clusters() correctly rejects it", in_clusters(mis, gamma), False)

for k in range(4):
    for v, tag in [(F(k), f"x = {k} (LEFT edge of cluster {k})"),
                   (k + gamma, f"x = {k}+gamma (RIGHT edge of cluster {k})")]:
        bnd = list(grid)
        idx = [i for i, xx in enumerate(grid) if xx == F(k)][0]
        bnd[idx] = v               # stays inside cluster k, sizes remain 4,4,4,4
        m3, _ = max_n_exact(bnd, gamma)
        check(f"boundary {tag}: in clusters", in_clusters(bnd, gamma), True)
        check(f"boundary {tag}: max_i n_i <= 4 (must stay allowed)", m3 <= 4, True)

# all 16 simultaneously at cluster right edges (the S6 sharpness pattern shape)
edgecfg = [F(k) + gamma for k in range(4) for _ in range(4)]
m4, _ = max_n_exact(edgecfg, gamma)
check("all 16 at cluster RIGHT edges: in clusters", in_clusters(edgecfg, gamma), True)
check("all 16 at cluster RIGHT edges: max_i n_i <= 4", m4 <= 4, True)

# randomized exact sweep over adversarial distributions
random.seed(20260920)
DEN = 10000
N_INST = 40000
viol = 0
checked = 0
for it in range(N_INST):
    mode = it % 4
    xs = []
    if mode == 0:                                    # uniform
        xs = [F(random.randrange(0, int(3 * DEN + gamma * DEN) + 1), DEN) for _ in range(16)]
    elif mode == 1:                                  # clusters + one outlier
        for k in range(4):
            for _ in range(4):
                xs.append(k + F(random.randrange(0, int(gamma * DEN) + 1), DEN))
        xs[random.randrange(16)] = F(random.randrange(0, int((3 + gamma) * DEN) + 1), DEN)
    elif mode == 2:                                  # one endpoint forced into a window
        for k in range(4):
            for _ in range(4):
                xs.append(k + F(random.randrange(0, int(gamma * DEN) + 1), DEN))
        wk = random.randrange(3)
        lo, hi = wk + gamma, F(wk + 1)
        xs[random.randrange(16)] = lo + F(random.randrange(1, int((hi - lo) * DEN)), DEN)
    else:                                            # unequal cluster sizes
        sizes = [5, 4, 4, 3]
        random.shuffle(sizes)
        for k, sz in enumerate(sizes):
            for _ in range(sz):
                xs.append(k + F(random.randrange(0, int(gamma * DEN) + 1), DEN))
    xs = [x for x in xs if 0 <= x <= 3 + gamma][:16]
    while len(xs) < 16:
        xs.append(F(random.randrange(0, int((3 + gamma) * DEN) + 1), DEN))
    checked += 1
    m, _ = max_n_exact(xs, gamma)
    lhs = (m <= 4)
    rhs = in_clusters(xs, gamma)
    if lhs != rhs:
        viol += 1
        if viol <= 3:
            print(f"  COUNTEREXAMPLE  max_n={m} in_clusters={rhs}  xs={[float(x) for x in xs]}")
print(f"    randomized exact sweep: {checked}/{N_INST} instances decided exactly")
check("counterexamples to the Step-3 equivalence found", viol, 0)
print("    LABEL: COMPUTED_RIGOROUS per instance (exact rational breakpoint max, no sampling in alpha);")
print("           COMPUTED_HEURISTIC as a universal statement (finitely many instances).")

# ------------------------------------------------- (B) Step 1'' / S11 counterexample
print()
print("=" * 74)
print("(B) COUNTEREXAMPLE TO THEOREM A'' STEP 1''  and to the S11 budget inequality")
print("=" * 74)
Lb = F(46, 10)
sq, lab = [], []
for col in range(4):
    for row in range(4):
        sq.append(axis_square(col, row))
        lab.append(f"col{col}row{row}")
print(f"    16 axis-parallel unit squares, columns x in [k,k+1], rows y in [j,j+1], L = {float(Lb)}")
ov = [(lab[i], lab[j]) for i in range(16) for j in range(i + 1, 16)
      if not interiors_disjoint(sq[i], sq[j])]
check("all 120 pairs interior-disjoint (exact SAT) -> a legal sub-packing", len(ov), 0)
inside = all(0 <= v[0].a <= Lb and 0 <= v[1].a <= Lb for P in sq for v in P)
check("all 16 inside [0,L]^2 with L=4.6", inside, True)
print("    tilt 0 for all 16, so ALL of them are in the set A = {i : t_i <= delta}, any delta >= 0.")
print("    C_i = {x : vertical chord of Q_i at x has length >= 1} = [x_m, x_m+1]  (ell(0)=1).")
x = F(1)
k = sum(1 for col in range(4) for row in range(4) if col <= x <= col + 1)
check("number of indices i with x=1 in C_i  (Step 1'' claims <= 4)", k, 8)
print("    The 8 closed chords at x=1 are  {1}x[j,j+1] for j=0..3, EACH TAKEN TWICE")
print("    (col0 contributes its RIGHT edge, col1 its LEFT edge).  They are NOT pairwise")
print("    interior-disjoint: chord(col0row0) = chord(col1row0) = {1}x[0,1] exactly.")
check("Step 1'' inference 'k pairwise interior-disjoint chords' is FALSE here", k > 4, True)
print(f"    S11 budget inequality 'N(x) + c_1(x) + c_2(x) <= L' at x=1:  N(1) = {k} > L = {float(Lb)}")
check("S11 pointwise budget inequality VIOLATED at x=1", k > Lb, True)
print("    Root cause (same family as catalogue items 4 and 5): col0 and col1 are separated")
print("    by the X-branch, which is TIGHT (gap 0) at x=1; the argument nevertheless treats")
print("    their Y-chords on that line as if the pair also separated in Y.  OR used as AND.")

print()
print("=" * 74)
print(f"COVERAGE: {done}/{total} checks passed; failures: {fails if fails else 'none'}")
print("=" * 74)
if fails or done != total:
    print("RESULT: NOT VERIFIED")
    sys.exit(1)
print("RESULT: all expectations met")
sys.exit(0)
