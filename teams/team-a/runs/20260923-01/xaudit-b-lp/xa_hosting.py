"""Own exact verification of the hosting families behind Corollary 7 (Team B
DERIVATION.tex): O1, O2a, O2b, and an INDEPENDENTLY CONSTRUCTED common-tilt
arrangement for each of Team B's 90 intervals J_k (only the interval endpoints
are read from Team B's obstruction_certificate.json; positions are built here).
Discovery = exact DP over a rational grid of row offsets (no floats at all).
Replay: /opt/homebrew/bin/python3 xa_hosting.py <path-to-obstruction_certificate.json>
Writes xa_o3_summary.json (t_L, sigma, W, capacity per interval) in the cwd."""
import sys, json
from fractions import Fraction as F
from xa_common import V, rot, w_cs

ok = True
def need(cond, msg):
    global ok
    if not cond:
        ok = False; print("FAIL:", msg)

# ---- O1: 3x3 cells of side 17/12 in [0,17/4]^2, any angle (w <= sqrt2 < 17/12)
c1 = F(17, 12)
need(c1 * c1 > 2 and 3 * c1 == F(17, 4) and F(17, 4) <= V, "O1")
print("O1: cell 17/12, (17/12)^2 =", c1 * c1, "> 2; grid side 17/4 <= V; capacity 9 (any angles)")

# ---- O2a: 4x4 cells side V/4; host |t| <= 47/500 (w increasing in |t| on [0, sqrt2-1])
wa = w_cs(*rot(F(47, 500)))
need(wa <= V / 4, "O2a")
print("O2a: w(47/500) =", wa, "<= V/4 ; slack", float(V / 4 - wa))

# ---- O2b: widths (17/12, s, s, s), s = (V-17/12)/3; small cells host |t| <= 4529/100000
s = (V - c1) / 3
wb = w_cs(*rot(F(4529, 100000)))
need(c1 + 3 * s == V and wb <= s and s <= c1, "O2b")
print("O2b: s =", s, " w(4529/100000) <= s:", wb <= s, "; w(4530/100000) <= s:", w_cs(*rot(F(4530, 100000))) <= s)

# ---- original proof of Theorem 5 ('other squares at P_1') fails; repair = centre (V/2,V/2)
w25 = w_cs(*rot(F(2, 5)))
need(w25 == F(41, 29) and w25 / 2 > V / 8, "P_1 counterexample")
need(F(14143, 10000) ** 2 >= 2 and F(14143, 10000) <= V, "centre hosts any angle")
print("Thm5 original proof: O2a P_1=(V/8,V/8), t=2/5: w/2 =", w25 / 2, "> V/8 -> not contained (gap confirmed);"
      " repair: w <= sqrt2 <= V so (V/2,V/2) hosts any angle")
print("O2a also valid for targets L0 >= 4 w(47/500) =", float(4 * wa), "(< U ~ 4.675530)")

# ---- O3
cert = json.load(open(sys.argv[1]))
ivs = [(F(r["t_a"]), F(r["t_b"])) for r in cert["O3"]["intervals"]]
claimed = [int(r["capacity"]) for r in cert["O3"]["intervals"]]
need(ivs[0][0] == 0, "cover starts at 0")
for k in range(1, len(ivs)):
    need(ivs[k][0] == ivs[k - 1][1] and ivs[k][0] < ivs[k][1], "contiguity %d" % k)
tmax = ivs[-1][1]
need((1 + tmax) ** 2 >= 2, "cover reaches sqrt2-1")
SQ2UP = F(14143, 10000)
need(SQ2UP * SQ2UP >= 2, "sqrt2 upper")

def arrangement(ta, tb, G=480):
    tL = (ta + tb) / 2
    c, sn = rot(tL)
    # sigma = max_{phi in J} w(phi - phi_L): D monotone in phi, D_a <= 0 <= D_b, |D| <= pi/4
    sig = F(0)
    for t in (ta, tb):
        ca, sa = rot(t)
        cD = ca * c + sa * sn; sD = sa * c - ca * sn
        need(cD >= abs(sD) and cD > 0, "|D|<=pi/4")
        sig = max(sig, cD + abs(sD))
    # W >= max_J w(phi): w increasing in t on [0, sqrt2-1]
    W = w_cs(*rot(tb)) if (1 + tb) ** 2 <= 2 else SQ2UP
    lo, hi = W / 2, V - W / 2
    # rows: lines {x : <e2,x> = q}; e1=(c,sn), e2=(-sn,c); point = u e1 + q e2
    qmin = -hi * sn + lo * c; qmax = -lo * sn + hi * c
    h = (qmax - qmin) / G
    def seg(q):
        # u-range with lo <= u c - q sn <= hi and lo <= u sn + q c <= hi (c>0, sn>0)
        u0 = max((lo + q * sn) / c, (lo - q * c) / sn)
        u1 = min((hi + q * sn) / c, (hi - q * c) / sn)
        return u0, u1
    cnt = []
    for g in range(G + 1):
        u0, u1 = seg(qmin + g * h)
        cnt.append(0 if u1 < u0 else int((u1 - u0) / sig) + 1)
    gap = -(-sig // h)       # ceil(sig/h): index distance guaranteeing q-gap >= sig
    gap = int(gap)
    best = [0] * (G + 1); prev = [-1] * (G + 1); run = [(0, -1)] * (G + 1)
    for g in range(G + 1):
        b, p = (0, -1)
        if g - gap >= 0:
            b, p = run[g - gap]
        best[g] = cnt[g] + b; prev[g] = p
        run[g] = max(run[g - 1], (best[g], g)) if g else (best[g], g)
    tot, g = run[G]
    pts = []
    while g >= 0:
        q = qmin + g * h
        u0, u1 = seg(q)
        for i in range(cnt[g]):
            u = u0 + i * sig
            pts.append((u * c - q * sn, u * sn + q * c))
        g = prev[g]
    return tL, sig, W, pts

out = []
caps = []
for k, (ta, tb) in enumerate(ivs):
    tL, sig, W, pts = arrangement(ta, tb)
    c, sn = rot(tL)
    lo, hi = W / 2, V - W / 2
    for p in pts:
        need(lo <= p[0] <= hi and lo <= p[1] <= hi, "containment k=%d" % k)
    # direct pairwise separation (independent of the construction logic)
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dx = pts[j][0] - pts[i][0]; dy = pts[j][1] - pts[i][1]
            a1 = abs(dx * c + dy * sn); a2 = abs(-dx * sn + dy * c)
            need(max(a1, a2) >= sig, "separation k=%d" % k)
    caps.append(len(pts))
    out.append({"k": k, "t_L": str(tL), "sigma": str(sig), "W": str(W), "n": len(pts)})
json.dump({"V": str(V), "note": "own O3 arrangements (positions regenerated deterministically by xa_hosting.py)",
           "intervals": out}, open("xa_o3_summary.json", "w"), indent=0)
from collections import Counter
print("O3 own capacities histogram:", dict(sorted(Counter(caps).items())), " min =", min(caps))
print("O3 Team B claimed capacities histogram:", dict(sorted(Counter(claimed).items())))
print("intervals where own < claimed:", sum(1 for a, b in zip(caps, claimed) if a < b),
      "; own > claimed:", sum(1 for a, b in zip(caps, claimed) if a > b))
need(min(caps) >= 14, "min capacity >= 14")
print("XA HOSTING CHECK", "PASS" if ok else "FAIL")
