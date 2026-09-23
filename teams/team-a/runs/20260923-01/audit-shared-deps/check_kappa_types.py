"""Task 2/3: exact counterexample search for the shared combinatorial lemmas of the two LP routes
(component lemma, T1 segment lemma, T2 boundary-column lemma, F3 domination) and for the
completeness of both class lists: JX's 9 column types x 4 rows (36 classes, R-mode component table
JX.md s.3.5) and joint-lp's 6 classes const(k,r), switch(r) reached through reflections (JOINT_BUDGET s.3).

Model: kappa is a nondecreasing step function on I = (d, s) with breakpoints d = a0 <= a1 <= a2 <= a3 <= a4 = s,
kappa = k on (a_k, a_{k+1}); column k is FULL at phase phi iff phi lies outside [a_k, a_{k+1}]
(open full pieces (ks+d, ks+a_k) and (ks+a_{k+1}, (k+1)s)).  This model is exhaustive for nondecreasing
kappa defined off finitely many phases (every such kappa is determined by a1, a2, a3).

Hosting criterion (a RELAXATION of 'A_j of some square lies in this component', so that the completeness test
covers more cases than can occur): component [alpha, beta] with beta - alpha > d (f > d, K1) and
beta >= 1 and alpha <= V - 1 (container: x +- f/2 reach at least (w+f)/2 >= 1 from the walls, T2 identity).

Part B: actual exact squares (Pythagorean frames, rational centres inside [0,V]^2): for every kappa of the grid,
if A_j (vertical chords > gamma) misses the open full set, check that A_j lies in the component of a nonempty
missing piece and that the boundary-column conclusion holds.

Replay: /opt/homebrew/bin/python3 check_kappa_types.py   (expected last line: KAPPA TYPES: ALL PASS)
Discovery-free: exhaustive over the stated rational grid; consistency test of the analytic lemmas, not their proof.
"""
import itertools
import json
import random
import sys
from fractions import Fraction as F

from asd_kernel import V, S, D_, GAM, H, SQ2_LO, frame, f_of

N = 12
GRID = sorted(set([D_ + H * i / N for i in range(N + 1)] + [D_ + H / 1000, S - H / 1000, D_ + H / 3, S - H / 7]))


def full_pieces(a):
    out = []
    for k in range(4):
        if a[k] > D_:
            out.append((k * S + D_, k * S + a[k]))
        if a[k + 1] < S:
            out.append((k * S + a[k + 1], (k + 1) * S))
    return sorted(out)


def complement_components(pieces):
    """closed components of [0, V] minus a finite union of open intervals (sorted, positive length)."""
    comps, cur = [], F(0)
    for lo, hi in pieces:
        if lo >= cur:
            comps.append((cur, lo))
        cur = max(cur, hi)
    comps.append((cur, V))
    return comps


def is_full_left_of(X, pieces):
    """(X - eta, X) inside the open full set for small eta > 0."""
    return any(lo < X <= hi for lo, hi in pieces)


def is_full_right_of(X, pieces):
    return any(lo <= X < hi for lo, hi in pieces)


def missing(a):
    return {k: (k * S + a[k], k * S + a[k + 1]) for k in range(4) if a[k] < a[k + 1]}


def lemma31_component(a, k):
    alpha = k * S + a[k] if a[k] > D_ else k * S
    beta = k * S + a[k + 1] if a[k + 1] < S else (k + 1) * S + D_
    return (alpha, beta)


def hosts_default(comp):
    lo, hi = comp
    return hi - lo > D_ and hi >= 1 and lo <= V - 1


def jx_type_default(a, k1, k2):
    """JX s.3.3 type and R-mode component(s) (s.3.5) for column indices k1 <= k2."""
    if k1 < k2:
        if (k1, k2) == (1, 2) and a[1] == D_ and a[3] == S and D_ < a[2] < S:
            b = a[2]
            return "SW", [(S, S + b), (2 * S + b, 3 * S + D_)]
        return None, None
    k = k1
    lo_w = (k == 0)
    hi_w = (k == 3)
    L = F(0) if lo_w else k * S
    R = V if hi_w else (k + 1) * S + D_
    if a[k] == D_ and a[k + 1] == S:
        return f"C{k}c", [(L, R), (L, R)]
    if a[k] == D_ and a[k + 1] < S and k in (1, 2):
        b = a[k + 1]
        return f"C{k}i", [(L, k * S + b)] * 2
    if a[k] > D_ and a[k + 1] == S and k in (1, 2):
        b = a[k]
        return f"C{k}f", [(k * S + b, R)] * 2
    return None, None


def reflect_x(a):
    """x -> V - x: kappa~(phi) = 3 - kappa(s + d - phi); breakpoints a~_j = s + d - a_{4-j}."""
    return tuple(S + D_ - a[4 - j] for j in range(5))


def jlp_class_default(a, k1, k2):
    """Map to joint-lp classes; returns (name, kappa used, boundaries per square) or None."""
    if k1 != k2:
        if (k1, k2) == (1, 2) and D_ < a[2] < S:
            aa = a[2]
            return "switch", a, [(S, S + aa), (2 * S + aa, 3 * S + D_)], (1, 2)
        return None
    k = k1
    aa = a
    if k >= 2:
        aa = reflect_x(a)
        k = 3 - k
    L = F(0) if k == 0 else k * S
    R = (k + 1) * S + D_
    return f"const{k}", aa, [(L, R), (L, R)], (k, k)


def part_a(hosts=None, jx=None, jlp=None):
    """Exhaustive grid test; returns (failures, stats). Arguments allow mutation controls."""
    hosts = hosts or hosts_default
    jx_type = jx or jx_type_default
    jlp_class = jlp or jlp_class_default
    failures = []
    stats = {"kappa": 0, "host_pairs": 0, "jx_types": {}, "jlp_classes": {}}

    def fail(msg, a):
        failures.append({"msg": msg, "a": [str(x) for x in a]})

    for a1, a2, a3 in itertools.combinations_with_replacement(GRID, 3):
        a = (D_, a1, a2, a3, S)
        stats["kappa"] += 1
        P = full_pieces(a)
        comps = complement_components(P)
        M = missing(a)
        # Lemma 3.1: component of each missing piece
        for k, (mlo, mhi) in M.items():
            c31 = lemma31_component(a, k)
            cs = [c for c in comps if c[0] <= mlo and mhi <= c[1]]
            if len(cs) != 1 or cs[0] != c31:
                fail(f"Lemma 3.1 component of M_{k}: found {cs}, claimed {c31}", a)
            others = [kk for kk, (l2, h2) in M.items() if kk != k and c31[0] <= l2 and h2 <= c31[1]]
            if others:
                fail(f"component of M_{k} contains other missing pieces {others}", a)
            if not (k * S <= c31[0] and c31[1] <= (k + 1) * S + D_):
                fail(f"K_{k} not inside [ks, (k+1)s+d]", a)
        for c in comps:
            if not any(c[0] <= mlo and mhi <= c[1] for (mlo, mhi) in M.values()):
                if c[1] - c[0] > D_:
                    fail(f"component {c} without missing piece longer than d", a)
                if hosts(c):
                    fail(f"untyped hosting: component {c} without missing piece can host a fat interval", a)
        # T1 and T2 via hosting
        hosting = {}
        for k, (mlo, mhi) in M.items():
            c = lemma31_component(a, k)
            if c[1] - c[0] > D_:
                if not (a[k] == D_ or a[k + 1] == S):
                    fail(f"T1 violated: long interior component for column {k}", a)
            if hosts(c):
                hosting[k] = c
        if 0 in hosting and a[1] != S:
            fail("T2 violated: column 0 hosts but kappa != 0", a)
        if 3 in hosting and a[3] != D_:
            fail("T2 violated: column 3 hosts but kappa != 3", a)
        # classes for every pair of hosting components
        for k1, k2 in itertools.combinations_with_replacement(sorted(hosting), 2):
            stats["host_pairs"] += 1
            # JX
            t, comps_jx = jx_type(a, k1, k2)
            if t is None:
                fail(f"JX: no type for columns ({k1},{k2})", a)
            else:
                stats["jx_types"][t] = stats["jx_types"].get(t, 0) + 1
                for idx, kk in enumerate((k1, k2)):
                    K = hosting[kk]
                    cl, cr = comps_jx[idx]
                    if not (cl <= K[0] and K[1] <= cr):
                        fail(f"JX {t}: actual component {K} not inside stated [{cl},{cr}]", a)
                    if cl != 0 and not is_full_left_of(cl, P):
                        fail(f"JX {t}: left end {cl} has no adjacent full piece", a)
                    if cr != V and not is_full_right_of(cr, P):
                        fail(f"JX {t}: right end {cr} has no adjacent full piece", a)
            # joint-lp
            jc = jlp_class(a, k1, k2)
            if jc is None:
                fail(f"joint-lp: no class for columns ({k1},{k2})", a)
                continue
            name, aa, bounds, kk_used = jc
            stats["jlp_classes"][name] = stats["jlp_classes"].get(name, 0) + 1
            P2 = full_pieces(aa)
            comps2 = {k: lemma31_component(aa, k) for k in missing(aa)}
            for idx, kk in enumerate(kk_used):
                if kk not in comps2:
                    fail(f"joint-lp {name}: reflected column {kk} has no missing piece", a)
                    continue
                K = comps2[kk]
                cl, cr = bounds[idx]
                if not (cl <= K[0] and K[1] <= cr):
                    fail(f"joint-lp {name}: component {K} not inside [{cl},{cr}]", a)
                if cl != 0 and not is_full_left_of(cl, P2):
                    fail(f"joint-lp {name}: left boundary {cl} not adjacent to a full piece", a)
                if cr != V and not is_full_right_of(cr, P2):
                    fail(f"joint-lp {name}: right boundary {cr} not adjacent to a full piece", a)
            # F3 domination (same column): the other columns' missing pieces are farther than gamma/2
            if k1 == k2:
                k = k1
                K = hosting[k]
                for j, (mlo, mhi) in M.items():
                    if j == k:
                        continue
                    dist = (mlo - K[1]) if j > k else (K[0] - mhi)
                    if not dist > GAM / 2:
                        fail(f"F3: missing piece of column {j} within gamma/2 of K_{k}", a)


    return failures, stats


failures, stats = part_a()


def fail(msg, a):
    failures.append({"msg": msg, "a": [str(x) for x in a]})


# ---- Part B: actual exact squares -----------------------------------------------------------------
rng = random.Random(20260923)
sq_tested, sq_hits = 0, 0
for trial in range(1500):
    m = F(rng.randint(0, 4142), 10000)
    c, s_ = frame(m)
    w = c + s_
    f = f_of(w)
    # centre x: bias toward the walls to stress the boundary-column lemma
    if trial % 3 == 0:
        x = w / 2 + F(rng.randint(0, 2000), 10000)
    elif trial % 3 == 1:
        x = V - w / 2 - F(rng.randint(0, 2000), 10000)
    else:
        x = w / 2 + (V - w) * F(rng.randint(0, 10000), 10000)
    A = (x - f / 2, x + f / 2)
    sq_tested += 1
    for a1, a2, a3 in itertools.combinations_with_replacement(GRID[::2], 3):
        a = (D_, a1, a2, a3, S)
        P = full_pieces(a)
        if any(lo < A[1] and A[0] < hi for lo, hi in P):
            continue          # A_j meets the open full set: impossible for a packing; nothing to test
        sq_hits += 1
        M = missing(a)
        inside = [k for k in M if lemma31_component(a, k)[0] <= A[0] and A[1] <= lemma31_component(a, k)[1]]
        if len(inside) != 1:
            fail(f"Part B: A_j={tuple(map(float, A))} not in exactly one missing-piece component ({inside})", a)
            continue
        k = inside[0]
        if k == 0 and a[1] != S:
            fail("Part B: T2 column 0", a)
        if k == 3 and a[3] != D_:
            fail("Part B: T2 column 3", a)
        if not (a[k] == D_ or a[k + 1] == S):
            fail("Part B: T1", a)

# ---- mutation controls: each deliberately wrong lemma/class list must be detected ------------------
def jx_no_sw(a, k1, k2):
    return (None, None) if k1 != k2 else jx_type_default(a, k1, k2)


def jx_short(a, k1, k2):          # claims Ck const component ends at (k+1)s instead of (k+1)s + d
    t, cs = jx_type_default(a, k1, k2)
    if t and t.endswith("c") and t != "C3c":
        k = int(t[1])
        cs = [(cs[0][0], (k + 1) * S)] * 2
    return t, cs


def jlp_no_reflect(a, k1, k2):    # forgets the x-reflection: const2/const3 kept with unreflected kappa
    if k1 != k2:
        return jlp_class_default(a, k1, k2)
    k = k1
    L = F(0) if k == 0 else k * S
    R = V if k == 3 else (k + 1) * S + D_
    return f"const{k}", a, [(L, R), (L, R)], (k, k)


def jlp_wrong_switch(a, k1, k2):  # switch boundary at s + d instead of s + a_2
    r = jlp_class_default(a, k1, k2)
    if r and r[0] == "switch":
        return ("switch", r[1], [(S, S + D_), r[2][1]], r[3])
    return r


mutations = {
    "no container constraint in hosting (T2 premise dropped)": dict(hosts=lambda c: c[1] - c[0] > D_),
    "hosting with length >= d (K1 dropped, as at scale s')": dict(hosts=lambda c: c[1] - c[0] >= D_ and c[1] >= 1 and c[0] <= V - 1),
    "JX type list without SW": dict(jx=jx_no_sw),
    "JX Ck const component truncated at (k+1)s": dict(jx=jx_short),
    "joint-lp switch boundary s + d": dict(jlp=jlp_wrong_switch),
}
mut_report = {}
for name, kw in mutations.items():
    fl, _ = part_a(**kw)
    mut_report[name] = len(fl)
    print(f"mutation control '{name}': {len(fl)} failures detected (must be > 0)")
mut_ok = all(v > 0 for v in mut_report.values())
fl, _ = part_a(jlp=jlp_no_reflect)
print(f"control 'joint-lp without x-reflection' (unreflected const2/const3 with walls): {len(fl)} failures "
      "(0 expected: the reflection is a convenience, the unreflected rows would also hold)")

ok = (not failures) and mut_ok
out = {"grid_points": len(GRID), "stats": stats, "squares_tested": sq_tested,
       "square_kappa_pairs_with_A_missing_full_set": sq_hits, "failures": failures[:20],
       "n_failures": len(failures), "mutation_controls": mut_report, "mutations_detected": mut_ok}
json.dump(out, open("out_kappa_types.json", "w"), indent=1)
print(f"kappa functions: {stats['kappa']}, hosting pairs: {stats['host_pairs']}")
print("JX types:", dict(sorted(stats["jx_types"].items())))
print("joint-lp classes:", dict(sorted(stats["jlp_classes"].items())))
print(f"Part B: {sq_tested} exact squares, {sq_hits} (square, kappa) pairs with A_j missing the full set")
print(f"failures: {len(failures)}")
for x in failures[:5]:
    print("  ", x)
print("KAPPA TYPES: ALL PASS" if ok else "KAPPA TYPES: FAILURES PRESENT")
sys.exit(0 if ok else 1)
