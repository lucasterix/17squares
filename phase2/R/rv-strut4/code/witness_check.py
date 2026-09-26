"""rv-strut4: INDEPENDENT verification of the STRUT-4 witness (data/witness_d03u18.json of s12a).
Own code path: mpmath (60 digits), own E1 evaluation (bisection of P_t on the isolating interval, then polynomial
evaluation of the K-elements), vertex-form SAT with explicit margins, h from the vertex P_{16,1}.
Checks (all with explicit numbers): (H1) seven core squares within delta = 3/100 of E1 (centre max-norm and angle);
(H2) Q interior-disjoint from each (some edge line separates with margin >= 1e-5); (H3) centre in box and
uB.(aQ - a8^E1) >= -18/100; and h < 3/2. Prints JSON, exit 0 iff the witness is valid and h < 3/2.
Negative control: the same code applied to E1 with Q = square 4 must report h = 3/2 (not < 3/2) and contact (margin 0).
"""
import sys, json
from fractions import Fraction as Fr
import mpmath as mp
mp.mp.dps = 60
E1PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
WPATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/data/witness_d03u18.json"
D = json.load(open(E1PATH))
coef = [int(c) for c in D["P_t_desc"]]           # descending


def P(t):
    v = mp.mpf(0)
    for c in coef:
        v = v * t + c
    return v


ta, tb = (mp.mpf(Fr(s).numerator) / mp.mpf(Fr(s).denominator) for s in D["t0_isolating_interval"])
assert P(ta) * P(tb) < 0
for _ in range(220):                                # bisection to ~1e-66
    tm = (ta + tb) / 2
    if P(ta) * P(tm) <= 0:
        tb = tm
    else:
        ta = tm
t0 = (ta + tb) / 2
assert abs(t0 - mp.mpf(D["t0_float"])) < 1e-12


def kval(coeffs):
    v = mp.mpf(0)
    for s in reversed(coeffs):
        f = Fr(s)
        v = v * t0 + mp.mpf(f.numerator) / mp.mpf(f.denominator)
    return v


E1 = {}
for rec in D["squares"]:
    x, y, c, s = (kval(rec[k]) for k in ("x", "y", "cos", "sin"))
    E1[rec["i"]] = (x, y, mp.atan2(s, c))
thB = 2 * mp.atan(t0)
assert abs(thB - E1[8][2]) < mp.mpf(10) ** -50, "theta_B mismatch"
uB = (mp.cos(thB), mp.sin(thB))


def verts(x, y, th):
    c, s = mp.cos(th), mp.sin(th)
    u = (c, s); v = (-s, c)
    out = []
    for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        out.append((x + (e1 * u[0] + e2 * v[0]) / 2, y + (e1 * u[1] + e2 * v[1]) / 2))
    return out, [u, v, (-c, -s), (s, -c)]


def sep_margin(A, B):
    """max over the 8 edge lines of  min_vertex n.(p-a) - 1/2 ; >= 0 iff interiors disjoint (SAT)."""
    best = -mp.inf; which = None
    for (o, q, tag) in ((A, B, "A"), (B, A, "B")):
        V, N = verts(*o); W, _ = verts(*q)
        for m in range(4):
            val = min(N[m][0] * (p[0] - o[0]) + N[m][1] * (p[1] - o[1]) for p in W) - mp.mpf(1) / 2
            if val > best:
                best, which = val, (tag, m)
    return best, which


def hval(p8, p16):
    V16, _ = verts(*p16)
    P161 = V16[1]
    n8 = (mp.sin(p8[2]), -mp.cos(p8[2]))          # -v_8
    return n8[0] * (P161[0] - p8[0]) + n8[1] * (P161[1] - p8[1])


def angdist(a, b):
    """distance of angles modulo pi/2 (closest representative)."""
    d = (a - b) % (mp.pi / 2)
    return min(d, mp.pi / 2 - d)


def analyse(poses, delta, umin, label):
    out = {"label": label}
    core = (8, 16, 5, 0, 12, 3, 11)
    within = {}
    for s in core:
        x, y, th = poses[s]
        within[s] = [float(abs(x - E1[s][0])), float(abs(y - E1[s][1])), float(angdist(th, E1[s][2]))]
    out["H1_max_dev"] = max(max(v) for v in within.values())
    out["H1_ok"] = out["H1_max_dev"] <= delta
    margins = {}
    for s in core:
        m, w = sep_margin(poses[4], poses[s])
        margins[s] = (float(m), w)
    out["H2_margins"] = margins
    out["H2_min_margin"] = min(v[0] for v in margins.values())
    out["H2_ok_strict_1e-5"] = out["H2_min_margin"] >= 1e-5 - 1e-9   # 1e-12 rounding grid of the poses
    xq, yq, tq = poses[4]
    u = uB[0] * (xq - E1[8][0]) + uB[1] * (yq - E1[8][1])
    out["u4"] = float(u)
    out["H3_ok"] = bool(mp.mpf(5) / 2 <= xq <= mp.mpf(39) / 10 and mp.mpf(27) / 20 <= yq <= mp.mpf(57) / 20 and u >= umin)
    h = hval(poses[8], poses[16])
    out["h"] = mp.nstr(h, 20)
    out["h_lt_1.5"] = bool(h < mp.mpf(3) / 2)
    out["phi_deg"] = float(mp.degrees(tq - poses[8][2]))
    # representative of theta_Q in the D03 window?
    reps = [tq + k * mp.pi / 2 for k in range(-3, 4)]
    out["theta_rep_in_D03_window"] = any(mp.mpf(13) / 25 <= r <= mp.mpf(123) / 100 for r in reps)
    return out


W = json.load(open(WPATH))
poses = {}
for k, val in W["poses"].items():
    poses[int(k)] = tuple(mp.mpf(Fr(v).numerator) / mp.mpf(Fr(v).denominator) for v in val)
res = analyse(poses, mp.mpf(3) / 100, mp.mpf(-18) / 100, "witness_d03u18")
valid = res["H1_ok"] and res["H2_ok_strict_1e-5"] and res["H3_ok"] and res["h_lt_1.5"]
res["witness_valid_and_violating"] = bool(valid)
# negative control: E1 itself with Q = square 4
e1poses = {s: E1[s] for s in (8, 16, 5, 0, 12, 3, 11, 4)}
ctl = analyse(e1poses, mp.mpf(3) / 100, mp.mpf(-18) / 100, "E1_control")
ctl_ok = abs(hval(e1poses[8], e1poses[16]) - mp.mpf(3) / 2) < mp.mpf(10) ** -45 and abs(ctl["H2_min_margin"]) < 1e-30
print(json.dumps({"witness": res, "E1_control": ctl, "control_ok": bool(ctl_ok)}, indent=1))
sys.exit(0 if (valid and ctl_ok) else 1)
