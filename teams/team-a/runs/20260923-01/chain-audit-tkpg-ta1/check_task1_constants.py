"""Task 1: every constant of the token-structure / TA1 chain, in Fraction,
with the safe rounding direction.  Own code (kernel.py); nothing imported
from any producer.  Prints one line per check and a final PASS/FAIL count.

Replay:  /opt/homebrew/bin/python3 check_task1_constants.py
"""
import json
import sys
from fractions import Fraction as F

from kernel import (V, S, D_, GAMMA, DD, H, DELTA, SQRT2_LO, SQRT2_HI,
                    sin_encl, cos_encl, PI_LO, PI_HI, f_of_w)

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), str(detail)))
    print(("PASS " if cond else "FAIL ") + name + ("  " + str(detail) if detail else ""))


# ---- basic scale
check("d = V-4s = 3693/5000", D_ == F(3693, 5000), D_)
check("gamma = V-4 = 1689/2500", GAMMA == F(1689, 2500), GAMMA)
check("D = s+d = 34457/20000", DD == F(34457, 20000), DD)
check("h = s-d = 4913/20000", H == F(4913, 20000), H)
check("4 < V < 5", 4 < V < 5)
check("4s < V < 5s", 4 * S < V < 5 * S, (4 * S, 5 * S))
check("0 < gamma < d < s < 1", 0 < GAMMA < D_ < S < 1)
check("for a in (d,s): a+3s < V and a+4s > V (four probes exactly)",
      S + 3 * S <= V and D_ + 4 * S >= V)  # sup a + 3s = 4s < V, inf a+4s = V
check("complement of J in (0,V): five pieces of length exactly d",
      all(x == D_ for x in [D_ - 0, (S + D_) - S, (2 * S + D_) - 2 * S,
                             (3 * S + D_) - 3 * S, V - 4 * S]))
check("complement of B in (0,V): five pieces of length exactly gamma",
      all(x == GAMMA for x in [GAMMA - 0, (1 + GAMMA) - 1, (2 + GAMMA) - 2,
                                (3 + GAMMA) - 3, V - 4]))

# ---- C_j is a proper subinterval of B_j = (j+gamma, j+1)
for j in range(4):
    left = (j * S + D_) - (j + GAMMA)
    right = (j + 1) - (j + 1) * S
    check(f"C_{j} proper subset of B_{j}: margins", left > 0 and right > 0
          and left == (4 - j) * (1 - S) and right == (j + 1) * (1 - S),
          (left, right))

# ---- ell(1/64) >= s (Taylor, directions: cos x >= 1-x^2/2, sin x >= x-x^3/6,
#      sin 2x <= 2x for x >= 0), and an independent two-sided enclosure
x = DELTA
taylor = 1 - x - x * x / 2 - x ** 3 / 6
check("Taylor lower bound = 1548095/1572864", taylor == F(1548095, 1572864), taylor)
check("Taylor lower bound - s = 451/196608000 > 0",
      taylor - S == F(451, 196608000), taylor - S)
c_lo, c_hi = cos_encl(x)
s_lo, s_hi = sin_encl(x)
s2_lo, s2_hi = sin_encl(2 * x)
ell_lo = c_lo + s_lo - s2_hi
ell_hi = c_hi + s_hi - s2_lo
check("enclosure ell(1/64) in [lo,hi], lo > s, and Taylor bound <= lo",
      ell_lo > S and taylor <= ell_lo, (float(ell_lo), float(ell_hi)))
# the Taylor pieces individually (directions)
check("Taylor directions at x=1/64: cos>=1-x^2/2, sin>=x-x^3/6, sin2x<=2x",
      c_lo >= 1 - x * x / 2 and s_lo >= x - x ** 3 / 6 and s2_hi <= 2 * x)

# ---- window of admissible core sides: s* < s <= ell(1/64)
# gamma + d < sqrt2  <=>  s > s* = (2V - 4 - sqrt2)/4
sstar_hi = (2 * V - 4 - SQRT2_LO) / 4     # upper bound of s*
check("s > s* = (2V-4-sqrt2)/4 (upper enclosure of s*)", S > sstar_hi,
      float(S - sstar_hi))

# ---- gamma + d < sqrt2, eps
gd = GAMMA + D_
check("gamma + d = 7071/5000", gd == F(7071, 5000))
check("(gamma+d)^2 < 2 exactly: 7071^2 = 49999041 < 50000000",
      7071 ** 2 == 49999041 and gd * gd < 2)
eps_lo = SQRT2_LO - gd
check("eps = sqrt2 - gamma - d > 339/25000000 (safe lower rounding)",
      eps_lo > F(339, 25000000), float(eps_lo))

# ---- core inside the square: w*ell(w) = 1 - (w-1)^2 (w+1)  (polynomial identity)
# coefficients of w*(w - (w^2-1)) = -w^3 + w^2 + w  and 1 - (w-1)^2 (w+1)
def polymul(p, q):
    r = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            r[i + j] += a * b
    return r
lhs = [F(0), F(1), F(1), F(-1)]            # w + w^2 - w^3
rhs = polymul(polymul([F(-1), F(1)], [F(-1), F(1)]), [F(1), F(1)])
rhs = [-c for c in rhs]
rhs[0] += 1
check("identity w*ell = 1 - (w-1)^2 (w+1)", lhs == rhs, rhs)

# ---- f(w) = w - gamma (w^2-1) on [1, sqrt2]
check("f decreasing on [1,sqrt2]: 2*gamma > 1 (f' = 1 - 2 gamma w < 0)",
      2 * GAMMA > 1)
check("f(1) = 1", f_of_w(F(1)) == 1)
fmin_lo = SQRT2_LO - GAMMA
check("min f = sqrt2 - gamma > d (every tilt)", fmin_lo > D_,
      float(fmin_lo - D_))
check("f <= 1 < D (fat interval fits in a cell of length D)", 1 < DD)
check("sqrt2 - gamma < s (so f < s is possible; needed nowhere)", SQRT2_HI - GAMMA < S)

# ---- cor:thirteen constants
W = F(121, 100)
f0 = f_of_w(W)
check("f0 = W - gamma(W^2-1) = 22411351/25000000", f0 == F(22411351, 25000000), f0)
check("d < f0 < s < 1", D_ < f0 < S < 1)
check("2 f0 - D = 437863/6250000 > 0", 2 * f0 - DD == F(437863, 6250000))
check("1/W - (D - f0) = 152221/3025000000 > 0",
      1 / W - (DD - f0) == F(152221, 3025000000))
check("f0 - d < h (the binding branch of min(h, f-d) is f-d)", f0 - D_ < H)

# ---- threshold angle of cor:thirteen: w(t*) = 121/100 <=> sin 2t* = W^2 - 1.
sigma = W * W - 1          # 4641/10000
def sin2_encl(t):
    return sin_encl(2 * t)
lo, hi = F(0), F(1, 2)     # sin(2*0)=0 < sigma < sin(1) : check
assert sin_encl(F(1))[0] > sigma
for _ in range(80):
    mid = (lo + hi) / 2
    a, b = sin2_encl(mid)
    if b < sigma:
        lo = mid
    elif a > sigma:
        hi = mid
    else:
        break
# lo < t* < hi rigorously (sin increasing on [0,1] since 2t <= 1 < pi/2)
deg_lo = lo * 180 / PI_HI
deg_hi = hi * 180 / PI_LO
check("threshold t* of cor:thirteen in (13.8259955, 13.8259956) degrees",
      F(138259955, 10 ** 7) < deg_lo and deg_hi < F(138259956, 10 ** 7),
      (float(deg_lo), float(deg_hi)))
check("Correction 8: '13.826 deg' overstates the certified threshold",
      deg_hi < F(13826, 1000))
check("safe statement: tilt > 13.8259 deg", deg_lo > F(138259, 10000))

# ---- SC1 corollary thresholds (downstream; rounding direction only)
for (wnum, wden, claimed) in [(1041, 1000, F(240, 100)), (6311, 5000, F(1819, 100))]:
    Wc = F(wnum, wden)
    sg = Wc * Wc - 1
    lo, hi = F(0), F(1, 2)
    for _ in range(80):
        mid = (lo + hi) / 2
        a, b = sin2_encl(mid)
        if b < sg:
            lo = mid
        elif a > sg:
            hi = mid
        else:
            break
    dlo, dhi = lo * 180 / PI_HI, hi * 180 / PI_LO
    check(f"SC1 threshold for w={Wc}: exact angle > claimed {float(claimed)} deg (safe)",
          dlo > claimed, (float(dlo), float(dhi)))

npass = sum(1 for r in results if r[1])
print(f"SUMMARY {npass}/{len(results)} PASS")
json.dump({"checks": [{"name": n, "pass": p, "detail": d} for n, p, d in results],
           "summary": f"{npass}/{len(results)}"},
          open("task1_constants.json", "w"), indent=1)
sys.exit(0 if npass == len(results) else 1)
