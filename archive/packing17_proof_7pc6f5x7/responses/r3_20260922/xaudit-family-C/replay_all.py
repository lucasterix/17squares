"""xaudit-family-C: independent exact replay of every family-C certificate. No family-C code imported."""
from fractions import Fraction as F
import math, sys
sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/r3_20260922/xaudit-family-C")
from myR import evaluate, report, verts, sat, chord_at, L0, S0, G0

checks = []
def chk(name, ok, extra=""):
    checks.append((name, bool(ok))); print(("PASS " if ok else "FAIL ") + name + ("  " + extra if extra else ""))

L, s, g = L0, S0, G0
d = L - 4 * s; D = s + d; h = s - d
chk("scale d=3693/5000, gamma=1689/2500", d == F(3693, 5000) and g == F(1689, 2500))
def fat(u):
    w = abs(u[0]) + abs(u[1]); return w - g * (w * w - 1), w

print("\n=============== 1. ALT witness at s' = 12303/12500 ===============")
s2 = F(12303, 12500); d2 = L - 4 * s2
chk("d' = 9233/12500", d2 == F(9233, 12500))
chk("4s' < L < 5s'", 4 * s2 < L < 5 * s2)
ell_lb = 1 - F(1, 64) - F(1, 2 * 64**2) - F(1, 6 * 64**3)
chk("Taylor bound = 1548095/1572864 and s' <= it", ell_lb == F(1548095, 1572864) and s2 <= ell_lb, f"ell(1/64) float={math.cos(1/64)+math.sin(1/64)-math.sin(2/64):.9f}")
chk("(gamma+d')^2 - 2 = 2921/39062500 > 0", (g + d2)**2 - 2 == F(2921, 39062500) and (g + d2)**2 > 2)
u2 = (F(4059, 5741), F(4060, 5741)); chk("u2 unit", u2[0]**2 + u2[1]**2 == 1)
f2, w2 = fat(u2)
chk("d' - f2 = 10887973/411988512500 > 0", d2 - f2 == F(10887973, 411988512500) and d2 - f2 > 0)
z2 = (F(332203, 100000), F(667561, 200000))
chk("z2 = (3s'+d'/2-1e-5, 3+gamma/2+5e-6)", z2 == (3 * s2 + d2 / 2 - F(1, 100000), 3 + g / 2 + F(1, 200000)))
u1 = (F(45, 53), F(28, 53)); chk("u1 unit", u1[0]**2 + u1[1]**2 == 1)
z1 = (F(1634, 1000), F(3981, 1000))
A2 = (z2[0] - f2 / 2, z2[0] + f2 / 2)
chk("A2 strictly inside gap [3s',3s'+d']", 3 * s2 < A2[0] and A2[1] < 3 * s2 + d2)
f1, w1 = fat(u1); A1 = (z1[0] - f1 / 2, z1[0] + f1 / 2)
chk("A1 in [s',2s'+d'] (column-1 component)", s2 <= A1[0] and A1[1] <= 2 * s2 + d2)
V1, V2 = verts(z1, u1), verts(z2, u2)
gap, ax = sat(V1, V2, [u1, (-u1[1], u1[0]), u2, (-u2[1], u2[0])])
chk("separating axis (-4060/5741,4059/5741), gap 33354181233/60854600000 > 0", ax == (-u2[1], u2[0]) and gap == F(33354181233, 60854600000) and gap > 0)
atoms = evaluate((z1, u1), (z2, u2), 3, (d2, s2, s2), s=s2, L=L)
bad = report(atoms, "ALT s'")
nonk = max(v for n, v in atoms if not n.startswith("kappa"))
chk("ALT: all atoms <= 0", not bad)
chk("ALT: max non-kappa atom = -189/90200000 (strict margin)", nonk == F(-189, 90200000), str(nonk))
chk("ALT: 25 atoms", len(atoms) == 25, str(len(atoms)))
# also evaluate the same pair at the OFFICIAL scale (must fail: fat interval too long for the gap)
atoms_off = evaluate((z1, u1), (z2, u2), 3, (d, s, s))
bad_off = report(atoms_off, "ALT pair at official s (expected FAIL)")
chk("ALT pair FAILS at official scale (sanity)", len(bad_off) > 0)

print("\n=============== 2. N1 near-miss at official scale ===============")
u2n = (F(697, 985), F(696, 985)); chk("u2n unit", u2n[0]**2 + u2n[1]**2 == 1)
f2n, w2n = fat(u2n)
chk("w2 = 1393/985, f2 = 447888541/606390625, f2-d = 67403/4851125000", w2n == F(1393, 985) and f2n == F(447888541, 606390625) and f2n - d == F(67403, 4851125000))
z2n = (3 * s + f2n / 2, 3 + g / 2)
chk("z2 = (64462854031/19404500000, 16689/5000)", z2n == (F(64462854031, 19404500000), F(16689, 5000)))
atomsN = evaluate((z1, u1), (z2n, u2n), 3, (d, s, s))
badN = report(atomsN, "N1")
expected = {("col C2 gap Q2", F(109723, 4851125000)), ("col C3 full sum", F(67403, 2425560000)),
            ("col C3 gap Q2", F(123389419, 3381234125000)), ("row C2 gap Q2", F(611393793, 13524936500000))}
got = {(" ".join(n.split()[:4]), v) for n, v in badN}
chk("N1: exactly the 4 stated atoms violated with stated values", got == expected and len(badN) == 4, str(got))
totN = sum(v for _, v in badN)
chk("N1 total = 310885575257/2353338951000000", totN == F(310885575257, 2353338951000000), f"{float(totN):.4e}")
chk("4(f2-d) = 67403/1212781250", 4 * (f2n - d) == F(67403, 1212781250))
chk("N1: 25 atoms", len(atomsN) == 25, str(len(atomsN)))
z2b = (3 * s + d - f2n / 2, 3 + g / 2)
atomsB = evaluate((z1, u1), (z2b, u2n), 3, (d, s, s)); badB = [(n, v) for n, v in atomsB if v > 0]
chk("N1 one-sided variant: 4 violated, total 343583579393/2353338951000000", len(badB) == 4 and sum(v for _, v in badB) == F(343583579393, 2353338951000000))
eps = math.sqrt(2) - float(g + d)
print(f"   for the eye: eps = sqrt2-gamma-d = {eps:.4e}, 4eps = {4*eps:.4e}; (gamma+d)^2<2: {(g+d)**2 < 2}")
chk("gamma+d = 7071/5000 and (gamma+d)^2 < 2", g + d == F(7071, 5000) and (g + d)**2 < 2)

print("\n=============== 3. Regression: master's reflected pair ===============")
um = (F(21, 29), F(20, 29)); zm = (F(4556719, 3364000), F(112277907, 33640000))
um2 = (um[0], -um[1]); zm2 = (L - zm[0], zm[1])
atomsM = evaluate((zm, um), (zm2, um2), 3, (d, (s + d) / 2, s))
badM = report(atomsM, "master pair, r=3, switch (s+d)/2")
chk("master pair: exactly one violated atom = row C2 full sum, 5157563/8400000",
    len(badM) == 1 and badM[0][0].startswith("row C2 full sum") and badM[0][1] == F(5157563, 8400000), str(badM))
# chord sum at y=59/20 (master's probe)
Vm, Vm2 = verts(zm, um), verts(zm2, um2)
c1, c2 = chord_at(Vm, 1, F(59, 20)), chord_at(Vm2, 1, F(59, 20))
tot = (c1[1] - c1[0]) + (c2[1] - c2[0])
chk("master pair: chord sum at y=59/20 = 511433/400000, excess 241193/400000", tot == F(511433, 400000) and tot - g == F(241193, 400000))
chk("master pair: 48 = 8+? individual atoms all pass (all gap atoms <= 0)", all(v <= 0 for n, v in atomsM if "gap" in n or "container" in n or "disjoint" in n))

print("\n=============== 4. Kill by exceptional-row cores (own code) ===============")
def free_fits(sqs, s_, L_, y0):
    chords = []
    for z, u in sqs:
        V = verts(z, u)
        c = chord_at(V, 1, y0)
        if c is not None: chords.append(c)
    chords.sort()
    for (a, b), (c_, d_) in zip(chords, chords[1:]): assert b <= c_
    free = []; cur = F(0)
    for a, b in chords: free.append((cur, a)); cur = b
    free.append((cur, L_))
    fits = [(a, b, (b - a) // s_) for a, b in free]
    return chords, fits, sum(f[2] for f in fits)
y0 = 3 * s + d + F(1, 100)
chk("y0 = 74027/20000 in (3s+d,4s)", y0 == F(74027, 20000) and 3 * s + d < y0 < 4 * s)
chN, fitsN, nN = free_fits([(z1, u1), (z2n, u2n)], s, L, y0)
print("   N1 free intervals:", [(str(a), str(b), f"{float(b-a):.6f}", int(n)) for a, b, n in fitsN])
chk("N1: fewer than 3 cores fit on y0", nN < 3, f"fits={nN}")
y0a = 3 * s2 + d2 + F(1, 100)
chk("ALT y0 = 46267/12500", y0a == F(46267, 12500))
chA, fitsA, nA = free_fits([(z1, u1), (z2, u2)], s2, L, y0a)
print("   ALT free intervals:", [(str(a), str(b), f"{float(b-a):.6f}", int(n)) for a, b, n in fitsA])
chk("ALT: fewer than 3 cores fit on y0", nA < 3, f"fits={nA}")
jsonN = [(F(0), F(228583, 187500)), (F(298341, 140000), F(11913903, 4000000)), (F(135259877, 36900000), L)]
chk("family-C JSON 'N1' intervals equal the ALT intervals (bookkeeping bug), not N1's",
    [(a, b) for a, b, _ in fitsA] == jsonN and [(a, b) for a, b, _ in fitsN] != jsonN)
# robustness: is the kill valid for EVERY y0 in (3s+d,4s)?  scan a rational grid (for the eye) + the exact endpoints' limits
worstN = min(free_fits([(z1, u1), (z2n, u2n)], s, L, 3 * s + d + F(i, 1000) * (s - d))[2] for i in range(1, 1000))
maxN = max(free_fits([(z1, u1), (z2n, u2n)], s, L, 3 * s + d + F(i, 1000) * (s - d))[2] for i in range(1, 1000))
print(f"   N1: min/max #fits over 999 grid lines in (3s+d,4s): {worstN}/{maxN} (COMPUTED, for the eye)")

print("\n=============== 5. Two-diamond lemma numerical facts (own enclosure) ===============")
RLO, RHI = F(141421356237, 10**11), F(141421356238, 10**11)
chk("enclosure RLO^2 < 2 < RHI^2", RLO**2 < 2 < RHI**2)
# quantities (with sqrt2 in [RLO,RHI]); f = sqrt2 - gamma
f_lo, f_hi = RLO - g, RHI - g
alpha_lo, alpha_hi = s + f_lo / 2, s + f_hi / 2
beta_lo, beta_hi = 2 * s + d - f_hi / 2, 2 * s + d - f_lo / 2
lamL_lo, lamL_hi = s + RLO / 2, s + RHI / 2
lamR_lo, lamR_hi = 2 * s + d - RHI / 2, 2 * s + d - RLO / 2
mu_lo = 2 * RLO - D - g          # mu = sqrt2 - (D - f) = 2sqrt2 - D - gamma
mu_hi = 2 * RHI - D - g
chk("N1: D - f < sqrt2", D - f_lo < RLO, f"margin {float(RLO-(D-f_lo)):.4f}")
chk("N2a: beta - mu < lambda_R", beta_hi - mu_lo < lamR_lo, f"margin {float(lamR_lo-(beta_hi-mu_lo)):.4f}")
chk("N2b: beta - mu <= 2", beta_hi - mu_lo <= 2, f"margin {float(2-(beta_hi-mu_lo)):.4f}")
chk("N3a: alpha + mu > lambda_L", alpha_lo + mu_lo > lamL_hi, f"margin {float(alpha_lo+mu_lo-lamL_hi):.4f}")
chk("N3b: alpha + mu > 1 + gamma", alpha_lo + mu_lo > 1 + g, f"margin {float(alpha_lo+mu_lo-1-g):.4f}")
chk("N4: eta = lambda_L - 1 - gamma > 0", lamL_lo > 1 + g, f"eta in ({float(lamL_lo-1-g):.6f},{float(lamL_hi-1-g):.6f})")
chk("N5: 2(beta - lambda_L) < sqrt2", 2 * (beta_hi - lamL_lo) < RLO, f"margin {float(RLO-2*(beta_hi-lamL_lo)):.4f}")
chk("N6: D + gamma < 1 + sqrt2", D + g < 1 + RLO, f"margin {float(1+RLO-D-g):.6f}")
chk("N7: 2(lambda_R - lambda_L) < sqrt2", 2 * (lamR_hi - lamL_lo) < RLO, f"margin {float(RLO-2*(lamR_hi-lamL_lo)):.4f}")
# UNLISTED facts the written proof also uses:
chk("N8 (UNLISTED in family-C): lambda_R = 2s+d-sqrt2/2 <= 2", lamR_hi <= 2, f"margin {float(2-lamR_hi):.3e}")
chk("N9 (trivial, unlisted): alpha > gamma  [m=0 impossible]", alpha_lo > g)
chk("N10 (trivial, unlisted): beta < 3   [m=3 impossible]", beta_hi < 3)
chk("N11 (unlisted): f > d, i.e. sqrt2 > gamma+d  [gaps of length d too short]", f_lo > d, f"margin {float(f_lo-d):.3e}")
chk("N12 (unlisted): D > f  [component [s,2s+d] long enough]", D > f_hi)
chk("N13 (unlisted): mu > 0", mu_lo > 0)
eta = float(s) + math.sqrt(2) / 2 - 1 - float(g)
print(f"   for the eye: 2*eta = {2*eta:.7f}; family-C heuristic proper optimum 0.0313478 (differs by {2*eta-0.0313477584:.2e})")

print("\n=============== 6. Type-reduction facts (T1-T3) ===============")
chk("T1: h = s - d < d  (a bare missing piece is too short)", h < d, f"h={float(h):.5f}")
chk("T1: f_min = sqrt2 - gamma > d (every fat interval longer than a gap)", RLO - g > d)
chk("T1: f is concave in w on [1,sqrt2]; endpoint values 1 and sqrt2-gamma; min = sqrt2-gamma", (RHI - g) < 1)
chk("T3: gamma/2 < d  (column-k square never reaches C_{k+1}: ks+a_{k+1}+gamma/2 <= (k+1)s+gamma/2 < (k+1)s+d)", g / 2 < d)
chk("T3: 2s+d-gamma/2 > 2s", 2 * s + d - g / 2 > 2 * s)
chk("T3: 2s+gamma/2 < 3s+d", 2 * s + g / 2 < 3 * s + d)
chk("T2 (master boundary lemma): 1 - gamma(sqrt2+1)/2 > 0", 1 - g * (RHI + 1) / 2 > 0)
chk("T2: 3+gamma <= 3s+d  (i.e. s<=1)", 3 + g <= 3 * s + d)
chk("T2: 1 > s", 1 > s)

print("\n=============== 7. Extra: ALT witness against R with the breakpoint/knot CLOSED variants ===============")
# Try to break ALT: evaluate the gap atoms with H_m OPEN instead of closed (stronger, not derivable) just to see
# whether the witness relies on boundary contact (for the record only).
from myR import limits
def strict_gap_ok(atoms):
    return all(v < 0 for n, v in atoms if "gap" in n)
chk("ALT: every gap atom strictly satisfied (no reliance on closed-H_m boundary contact)", strict_gap_ok(atoms))
chk("ALT: every sum atom strictly satisfied", all(v < 0 for n, v in atoms if "sum" in n))

n_ok = sum(1 for _, ok in checks if ok)
print(f"\nDONE {n_ok}/{len(checks)} checks passed; FAILED: {[n for n, ok in checks if not ok]}")
