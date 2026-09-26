#!/usr/bin/env python3
"""g7-methods-lit: exact re-check of the few derived numbers used in RESULT.md.

Path A: exact rational/integer arithmetic (fractions, own binomial product).
Path B: independent code path (mpmath 50 digits, math.comb, float sums).
Negative controls: tampered inputs must be rejected.
Exit code 0 iff every check and every negative control behaves as expected.

No heavy computation (< 1 s CPU). Inputs:
  - U isolating interval from phase1/shared/e1_exact.json (read-only)
  - Markot 2021 (J Glob Optim 81:773-803) n=32 step table as reported on PMC8550790
"""
import json, math, sys
from fractions import Fraction as F

E1 = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
d = json.load(open(E1))
cU, dU = (F(s) for s in d["U_isolating_interval"])
assert cU < dU and dU - cU < F(1, 10**30)

fails = []
def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)

# ---------- (1) centre tiling: k x k grid on the centre domain [1/2, L-1/2]^2 ----------
# tile side a = (L-1)/k ; at most one centre per tile iff diameter a*sqrt2 < 1 iff 2a^2 < 1
def tile_ok_A(k, L):            # exact: 2((L-1)/k)^2 < 1
    return 2 * ((L - 1) / k) ** 2 < 1

def tile_ok_B(k, L):            # independent: mpmath
    import mpmath as mp
    mp.mp.dps = 50
    a = (mp.mpf(L.numerator) / L.denominator - 1) / k
    return a * mp.sqrt(2) < 1

T_kled = F(232001, 50000)       # Kleddamag v1.1.0 target
for L, tag in ((dU, "U_hi"), (cU, "U_lo"), (T_kled, "4.640020")):
    check(f"6x6 tiles valid at {tag} (A)", tile_ok_A(6, L))
    check(f"6x6 tiles valid at {tag} (B)", bool(tile_ok_B(6, L)))
    check(f"5x5 tiles INVALID at {tag} (A)", not tile_ok_A(5, L))
    check(f"5x5 tiles INVALID at {tag} (B)", not bool(tile_ok_B(5, L)))
# threshold where 5x5 becomes valid: L < 1 + 5/sqrt2  <=>  (L-1)^2 < 25/2
check("5x5 valid only below 1+5/sqrt2 < 4.640020 (A)", (T_kled - 1) ** 2 > F(25, 2))

# ---------- (2) raw occupancy patterns: C(36,17) and D4 classes lower bound ----------
def binom_A(n, k):
    num, den = 1, 1
    for i in range(1, k + 1):
        num *= n - k + i
        den *= i
    q, r = divmod(num, den)
    assert r == 0
    return q
CA = binom_A(36, 17)
CB = math.comb(36, 17)
check("C(36,17) path A == path B", CA == CB)
check("C(36,17) == 8597496600", CA == 8597496600)
check("D4 classes >= ceil(C/8) == 1074687075", -(-CA // 8) == 1074687075)

# ---------- (3) Markot 2021, n = 32: reported step table (filtered counts, minutes) ----------
steps32 = [  # (phase, filtered_count, minutes) as printed (PMC8550790, Table for n=32)
    (1, 5, F("0.0")), (1, 457340, F("380.8")), (1, 153593, F("165.3")),
    (1, 37825, F("36.7")), (1, 2935, F("2.2")),
    (2, 25818, F("1.5")), (2, 23108558, F("760.2")), (2, 61663679, F("1991.8")),
    (3, 12503, F("295.9")), (3, 3, F("10.4")),
]
tot_A = sum(m for _, _, m in steps32)
tot_B = round(sum(float(m) for _, _, m in steps32), 1)
check("n=32 step minutes sum to printed total 3644.8 (A)", tot_A == F("3644.8"))
check("n=32 step minutes sum to printed total 3644.8 (B)", abs(tot_B - 3644.8) < 1e-9)
glob = sum(m for p, _, m in steps32 if p in (1, 2))
share = glob / tot_A
check("n=32 global phases (1+2) share in [0.915,0.917]", F(915, 1000) <= share <= F(917, 1000))
units = sum(c for _, c, _ in steps32)
ms_per_unit = tot_A * 60 * 1000 / units
check("n=32 processed units == 85,462,259 (651,698 + 84,798,055 + 12,506)", units == 85462259 and 651698 + 84798055 + 12506 == 85462259)
check("n=32 ms per processed unit in [2.5,2.7]", F(25, 10) <= ms_per_unit <= F(27, 10))
raw_join = F(264, 100) * 10**11 + F(453, 100) * 10**11 + F(541, 100) * 10**11
check("n=32 raw phase-2 joins (1.258e12) / processed phase-2 units > 1e4",
      raw_join / sum(c for p, c, _ in steps32 if p == 2) > 10**4)
print(f"INFO n=32: units={units}, ms/unit={float(ms_per_unit):.3f}, global share={float(share):.4f}")

# ---------- (4) gaps to the best packing ----------
trump11 = F("3.877083590022814")   # decimal of Trump's s(11) upper bound (jlevy n-011.md), float-level
gap11 = trump11 - F(31, 8)
gap17_lo = cU - T_kled
check("gap n=11 (Trump - 31/8) in [0.0020835, 0.0020836]", F(20835, 10**7) <= gap11 <= F(20836, 10**7))
check("gap n=17 (U - 4.640020) in [0.0355100, 0.0355101]", F(355100, 10**7) <= gap17_lo <= F(355101, 10**7))
print(f"INFO relative gaps: n=11 {float(gap11/trump11):.3e}, n=17 {float(gap17_lo/cU):.3e}")

# ---------- (5) Stromquist constants ----------
import mpmath as mp
mp.mp.dps = 40
check("2+2*sqrt(4/5) == 2+4/sqrt5 (Stromquist s(11) bound) ~ 3.788854",
      abs(2 + 2 * mp.sqrt(mp.mpf(4) / 5) - (2 + 4 / mp.sqrt(5))) < mp.mpf(10) ** -35
      and abs(2 + 4 / mp.sqrt(5) - mp.mpf("3.788854382")) < mp.mpf(10) ** -9)
check("2+2*sqrt(8/9) == 2+(4/3)sqrt2 ~ 3.885618 (45-degree n=11)",
      abs(2 + 2 * mp.sqrt(mp.mpf(8) / 9) - (2 + mp.mpf(4) / 3 * mp.sqrt(2))) < mp.mpf(10) ** -35)

# ---------- negative controls (each must be REJECTED) ----------
neg = 0
if tile_ok_A(5, dU): fails.append("NEG: 5x5 accepted at U")
else: neg += 1
if binom_A(36, 17) + 1 == math.comb(36, 17): fails.append("NEG: tampered binomial accepted")
else: neg += 1
bad = list(steps32); bad[7] = (2, 61663679, F("1991.9"))
if sum(m for _, _, m in bad) == F("3644.8"): fails.append("NEG: tampered minutes accepted")
else: neg += 1
if tile_ok_A(5, F(45, 10)) is not True: fails.append("NEG: control L=4.5 should make 5x5 valid")
else: neg += 1   # sensitivity: at L=4.5 < 4.5355 the 5x5 grid IS valid
if F(20837, 10**7) <= gap11: fails.append("NEG: gap11 upper bound check vacuous")
else: neg += 1
print(f"negative controls behaving as expected: {neg}/5")
print("RESULT:", "ALL PASS" if not fails else f"{len(fails)} FAIL: {fails}")
sys.exit(0 if not fails else 1)
