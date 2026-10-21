"""xa_ug.py -- auditor's independent replay of TEAM-A-R06-UG and UG-LIMIT (area-scope).  Own code only.
Corner phases {d', s'}^2 of period s' in [0,L]^2, d' = L - 4s', h' = s' - d'; probe set of p: (p + s'Z^2) n (0,L)^2.
Exact parts: admissibility, 16 probes per corner phase, 64 distinct; the count arithmetic of Theorem UG; the
corollary-(ii) proof step (counterexample to the written choice of s' for L <= 5/sqrt2, and the exact repair
interval); UG-LIMIT (L-a)..(L-d) placements; reflection symmetry of the corner phases.
Sanity parts (exact arithmetic on random instances; NOT proofs): UG1 and UG2 on random squares.
Extension (sample evidence beyond the claim, labelled COMPUTED on samples): corner counts at other admissible s'."""
import random, sys
from fractions import Fraction as Fr
from xa_kernel import V, IR2LO, IR2HI, R2LO, R2HI, w_rad
from xa_geom import sq, inside_open, in_box, width, in_diamond, diamond_in_box


def par(L, sp):
    dp = L - 4 * sp
    return dp, sp - dp


def admissible(L, sp):
    """exact; uses 2x^2 < 1 directly (no sqrt)."""
    dp, hp = par(L, sp)
    return dp > 0 and 2 * dp * dp < 1 and hp > 0 and 2 * hp * hp < 1 and 5 * sp > L


def corner_sets(L, sp):
    dp, _ = par(L, sp)
    out = {}
    for px in (dp, sp):
        for py in (dp, sp):
            xs = [px + k * sp for k in range(-3, 9) if 0 < px + k * sp < L]
            ys = [py + k * sp for k in range(-3, 9) if 0 < py + k * sp < L]
            out[(px, py)] = [(x, y) for x in xs for y in ys]
    return out


def counts_sq(Q, cs):
    return [sum(1 for P in pts if inside_open(Q, P)) for pts in cs.values()]


def counts_dia(g, cs):
    return [sum(1 for P in pts if in_diamond(g, P)) for pts in cs.values()]


def main():
    ok = True
    rnd = random.Random(424242)
    # ---------------- admissibility and probe sets at L = V
    for sp in (Fr(99213, 100000), Fr(993, 1000)):
        cs = corner_sets(V, sp)
        sizes = [len(v) for v in cs.values()]
        uni = len(set(P for v in cs.values() for P in v))
        a = admissible(V, sp)
        print(f"(U0) L=V, s'={sp}: admissible {a}; probes per corner phase {sizes}; distinct {uni}")
        ok &= a and sizes == [16] * 4 and uni == 64
    # ---------------- Theorem UG arithmetic: 64 >= 4a + (17 - a)  =>  a <= 15, and a = 16 impossible
    ug = all((64 >= 17 + 3 * a) == (a <= 15) for a in range(0, 18))
    print(f"(UG) 64 >= 17 + 3a  <=>  a <= 15 (a = 0..17): {ug}; corollary (i) threshold 1/s' = {Fr(100000, 99213)}")
    ok &= ug
    # ---------------- sanity: UG1 and UG2 on random exact squares (not a proof)
    for sp in (Fr(99213, 100000), Fr(993, 1000)):
        cs = corner_sets(V, sp)
        bad1 = bad2 = n2 = 0
        for _ in range(1500):
            m = Fr(rnd.randrange(0, 41422), 100000)
            Q0 = sq(0, 0, m); hw = width(Q0) / 2
            cx = hw + Fr(rnd.randrange(0, 10 ** 6), 10 ** 6) * (V - 2 * hw)
            cy = hw + Fr(rnd.randrange(0, 10 ** 6), 10 ** 6) * (V - 2 * hw)
            Q = sq(cx, cy, m)
            assert in_box(Q, V)
            c = counts_sq(Q, cs)
            bad1 += sum(c) < 1
            if width(Q) * sp < 1:
                n2 += 1
                bad2 += min(c) < 1
        # targeted: centres at the centres of the largest cells (d' x d'), all tilts
        dp, hp = par(V, sp)
        for i in (1, 2, 3):
            for j in (1, 2, 3):
                for m in (0, Fr(1, 10), Fr(1, 5), Fr(3, 10), Fr(41421, 100000)):
                    Q = sq(i * sp + dp / 2, j * sp + dp / 2, m)     # centre of a d' x d' cell of X x X
                    if in_box(Q, V):
                        bad1 += sum(counts_sq(Q, cs)) < 1
        print(f"(S) s'={sp}: random UG1 violations {bad1} / 1500+targeted; UG2 violations {bad2} / {n2} squares with s'w < 1")
        ok &= bad1 == 0 and bad2 == 0
    # ---------------- corollary (ii): the written choice of s' fails for L <= 5/sqrt2; exact repair interval
    L3 = Fr(3); sp3 = Fr(3, 5)                       # 3/5 > (3 - 1/sqrt2)/4 ~ 0.5732 ("slightly above")
    fail_written = (sp3 > (L3 - IR2LO) / 4) and not admissible(L3, sp3) and par(L3, sp3)[1] <= 0
    print(f"(C2) written proof step: L=3, s'=3/5 (just above (L-1/sqrt2)/4): admissible {admissible(L3, sp3)} "
          f"(h' = {par(L3, sp3)[1]}) -> the prescription fails for L <= 5/sqrt2: {fail_written}")
    # repair: s' in (max((L - r)/4, L/5), min(L/4, (L + r)/5, 1)) with r = 1/sqrt2; nonempty iff L < 4 + r (and L < 9r, L < 5)
    rep_ok = True
    for L in (Fr(1, 2), Fr(3), Fr(7, 2), Fr(4), Fr(4123, 1000), Fr(9, 2), V, Fr(47, 10), Fr(4707, 1000), 4 + IR2LO - Fr(1, 10 ** 12)):
        # safe brackets: lower end uses 1/sqrt2 >= IR2LO, upper end uses 1/sqrt2 >= IR2LO (so hi is an inner bound);
        # admissibility of the chosen s' is then re-checked exactly (2x^2 < 1, no sqrt)
        lo = max((L - IR2LO) / 4, L / 5); hi = min(L / 4, (L + IR2LO) / 5, Fr(1))
        sp = (lo + hi) / 2
        good = lo < hi and admissible(L, sp) and sp < 1
        rep_ok &= good
    # analytic nonemptiness: the six pairwise comparisons, valid for all 0 < L < 4 + r
    Ls = 4 + IR2HI
    ana = (9 * IR2LO > Ls) and (Ls < 5)          # L < 4 + r implies L < 9r and L < 5
    at_crit = True                               # at L = 4 + r: (L - r)/4 = 1, no admissible s' < 1 (analytic)
    print(f"(C2) repair interval nonempty and admissible s' < 1 at 10 sample L incl. L = 1/2, 3, 7/2 and near 4+1/sqrt2: {rep_ok}; "
          f"side conditions 4 + 1/sqrt2 < 9/sqrt2 and < 5: {ana}")
    ok &= fail_written and rep_ok and ana
    # ---------------- UG-LIMIT
    wl, _ = w_rad(Fr(1, 64))
    la = wl * (V - IR2HI) > 4
    print(f"(L-a) w(1/64 rad) >= {float(wl):.10f}; w(1/64)(V - 1/sqrt2) > 4: {la}")
    ok &= la
    sp = Fr(993, 1000); dp, hp = par(V, sp); cs = corner_sets(V, sp)
    Qn = sq(Fr(21954, 10000), Fr(21906, 10000), Fr(1, 128))
    cn = counts_sq(Qn, cs)
    # 2 atan(1/128) < 1/64: atan x < x for x > 0 (analytic)
    Q6 = sq(3 * sp / 2, 3 * sp / 2, Fr(13, 250))
    c6 = counts_sq(Q6, cs)
    g0 = (sp + dp / 2, sp + dp / 2); g1 = (sp + dp / 2 + Fr(1, 20), sp + dp / 2)
    e0 = counts_dia(g0, cs); e1 = counts_dia(g1, cs)
    lb = sum(cn) == 3 and min(cn) == 0 and in_box(Qn, V) and sum(c6) == 3 and min(c6) == 0 and in_box(Q6, V)
    lc = sum(e0) == 4 and sum(e1) == 2 and diamond_in_box(g1, V)
    print(f"(L-b) tilt 2atan(1/128) at (2.1954,2.1906): counts {cn} total {sum(cn)}, in box {in_box(Qn, V)}; "
          f"tilt 2atan(13/250) at (3s'/2,3s'/2): counts {c6} total {sum(c6)}, in box {in_box(Q6, V)}: {lb}")
    print(f"(L-c) E45 at gap-cell centre: counts {e0} total {sum(e0)}; shifted (1/20,0): {e1} total {sum(e1)}, in box: {lc}")
    ld = 16 * 3 + 2 <= 64
    print(f"(L-d) 16*3 + 2 = 50 <= 64: {ld}")
    ok &= lb and lc and ld
    # reflection x -> L - x maps the d'-coset {d' + k s'} (k = 0..3) onto the s'-coset {s', .., 4s'} and back:
    refl = sorted(V - (dp + k * sp) for k in range(4)) == [sp * (k + 1) for k in range(4)]
    print(f"(R) reflection x -> L - x swaps the corner x-phases d' <-> s' (so the missed corner can be moved to any "
          f"corner; weighted corner atoms give <= 16(1 - max mu) + 2 max mu <= 16): {refl}")
    ok &= refl
    # ---------------- extension beyond the claim (sample evidence): other admissible s' at L = V
    #   admissible s' at L = V: ((V - 1/sqrt2)/4, (V + 1/sqrt2)/5) = (0.99212.., 1.07654..)
    ext = []
    for sp in (Fr(99213, 100000), Fr(995, 1000), Fr(1), Fr(103, 100), Fr(1076, 1000)):
        if not admissible(V, sp):
            ext.append((float(sp), 'not admissible')); continue
        dp, hp = par(V, sp); cs = corner_sets(V, sp)
        # E45: shift delta in [1/sqrt2 - d', s' - 1/sqrt2] (analytic count 2); take the midpoint
        dl, dh = IR2HI - dp, sp - IR2HI
        delta = (max(dl, Fr(0)) + dh) / 2
        g = (sp + dp / 2 + delta, sp + dp / 2)
        ce = sum(counts_dia(g, cs)) if diamond_in_box(g, V) and dl < dh else None
        # near-axis tilt 2atan(1/128): exact grid search of centres over one period cell near the middle
        best = None
        N = 24
        # exact 24x24 grid plus one float-discovered hint centre (disc/flt_nearaxis_min.log), verified exactly here
        cands = [(2 * sp + sp * Fr(i, N), 2 * sp + sp * Fr(j, N)) for i in range(N) for j in range(N)]
        cands.append((Fr(21926, 10000), Fr(24770, 10000)))
        for (ccx, ccy) in cands:
            if True:
                Q = sq(ccx, ccy, Fr(1, 128))
                if not in_box(Q, V):
                    continue
                t = sum(counts_sq(Q, cs))
                best = t if best is None else min(best, t)
        ext.append((float(sp), ce, best))
    print(f"(X) extension (sample, not a proof): s' -> (E45 count at shifted gap centre, min corner count of a "
          f"2atan(1/128) square on a 24x24 exact centre grid): {ext}")
    print('XA UG CHECK PASS' if ok else 'XA UG CHECK FAIL')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
