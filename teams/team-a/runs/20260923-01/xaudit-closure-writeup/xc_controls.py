"""xc_controls.py -- negative controls and witnesses for the audit of FIFTEEN_CORE_CLOSURE.tex (own code).

Exact Fraction arithmetic unless a line is labelled 'float, label only'.
  E1a  E1 legacy file (60-digit decimals read as exact rationals): count of squares with unsigned tilt <= 1/64,
       using tan(1/64) in [x, x/(1-x^2/2)], x = 1/64 (sin x <= x, cos x >= 1 - x^2/2, tan x >= x);
       float angles of the others (label only); side length L_E1 < V.
  E1b  Team B's exact rational packing at L = V (git show 49d4f23:...e1_rational_at_V.json): exact
       admissibility (c^2+s^2 = 1, containment, 136 pairs by the separating-axis test with >=), and count.
  SPW  family C's s'-witness (r=3, kappa==1, scale s'): (i) exact |A_x(Q2) cap X_4| with X_4's end interval
       (3s'+d'-iota', 3s'+d') from own Prop G'(b) derivation; (ii) exact point evaluation of the R-mode rows of
       xc_jx_verify (own) in the witness's untyped 'gap' geometry: every always-row holds and every disjunction
       has a true option (so the rows do not over-constrain a genuine R-configuration).
  PW   PAIR-WITNESS (master's square and its mirror in x = V/2), class SW, r = 3, b = (s+d)/2: violated rows of
       own R-mode and X-mode rows (expected R: psum:B only; X: fat rows).
Expected final line: XC-CONTROLS PASS
"""
import json, subprocess, math
from fractions import Fraction as Fr
import xc_jx_verify as X

ROOT = "../../../../.."
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
V = X.V
X64 = Fr(1, 64)
TAN_LO, TAN_HI = X64, X64 / (1 - X64 * X64 / 2)
BAD = []
OUT = {}


def ok(c, m):
    if not c:
        BAD.append(m)
        print("FAIL", m)


def near_axis(c, s):
    c, s = abs(c), abs(s)
    q = min(c, s) / max(c, s)
    if q <= TAN_LO:
        return "near"
    if q > TAN_HI:
        return "far"
    return "unclear"


# ---------------------------------------------------------------- E1a
e1 = json.load(open(ROOT + "/archive/legacy_workspace/candidate_data.json"))
cls = [near_axis(Fr(q["cos"]), Fr(q["sin"])) for q in e1["squares"]]
angles = sorted(round(math.degrees(math.atan2(min(abs(float(q["cos"])), abs(float(q["sin"]))),
                                             max(abs(float(q["cos"])), abs(float(q["sin"]))))), 2)
                for q, k in zip(e1["squares"], cls) if k == "far")
LE1 = Fr(e1["L"])
OUT["E1a"] = {"n": len(cls), "near": cls.count("near"), "far": cls.count("far"), "unclear": cls.count("unclear"),
              "far_angles_deg_float_label_only": angles, "L_E1_lt_V": LE1 < V, "V_minus_L_E1_float": float(V - LE1)}
ok(len(cls) == 17 and cls.count("near") == 10 and cls.count("far") == 7 and LE1 < V, "E1a")

# ---------------------------------------------------------------- E1b
raw = subprocess.run([GIT, "-C", ROOT, "show", "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                     capture_output=True, check=True).stdout
e1b = json.loads(raw)
L = Fr(e1b["L"])
sq = [(Fr(q["x"]), Fr(q["y"]), Fr(q["cos"]), Fr(q["sin"])) for q in e1b["squares"]]
ok(L == V and len(sq) == 17, "E1b header")
ok(all(c * c + s * s == 1 for _, _, c, s in sq), "E1b exact rotations")
for x, y, c, s in sq:
    hw = (abs(c) + abs(s)) / 2
    ok(x - hw >= 0 and x + hw <= L and y - hw >= 0 and y + hw <= L, "E1b containment")


def sep(P, Q):
    (x1, y1, c1, s1), (x2, y2, c2, s2) = P, Q
    dx, dy = x2 - x1, y2 - y1
    for (nx, ny) in ((c1, s1), (-s1, c1), (c2, s2), (-s2, c2)):
        # half widths: own square 1/2; other square (|n.u|+|n.v|)/2
        h1 = (abs(nx * c1 + ny * s1) + abs(-nx * s1 + ny * c1)) / 2
        h2 = (abs(nx * c2 + ny * s2) + abs(-nx * s2 + ny * c2)) / 2
        if abs(nx * dx + ny * dy) >= h1 + h2:
            return True
    return False


npairs = 0
for i in range(17):
    for j in range(i + 1, 17):
        npairs += 1
        ok(sep(sq[i], sq[j]), "E1b pair %d,%d" % (i, j))
clsb = [near_axis(c, s) for _, _, c, s in sq]
OUT["E1b"] = {"L": str(L), "pairs_separated": npairs, "near": clsb.count("near"), "far": clsb.count("far"),
              "unclear": clsb.count("unclear")}
ok(clsb.count("near") == 10 and clsb.count("far") == 7, "E1b count")


# ---------------------------------------------------------------- point systems for own rows
def point_tilt(c, s):
    """Exact frame -> (sig, m) with the square's canonical representative of tilt in [0, pi/4]."""
    # rotate by multiples of 90 degrees until c >= |s|, c > 0
    for _ in range(4):
        if c > 0 and abs(s) <= c:
            break
        c, s = s, -c
    sig = 1 if s >= 0 else -1
    m = abs(s) / (1 + c)
    T = X.tilt(sig, m, m)
    assert T["c"] == (c, c) and T["a"] == (abs(s), abs(s)), "frame reconstruction"
    return T


class PointSys(X.LeafSystem):
    def __init__(self, sides, s, Ts, z, b=None):
        self.sides, self.d, self.s, self.T = sides, V - 4 * s, s, Ts
        self.hasb = b is not None
        self.nv = 5 if self.hasb else 4
        self.zc = list(z) + ([b] if self.hasb else [])
        self.cache = {}

    def value(self, name):
        Cv, rho = self.row(name)
        assert all(a == b for a, b in Cv) and rho[0] == rho[1], "point row not degenerate: " + name
        return -rho[1]            # row reads 0 <= rho at dz = 0; return the excess (> 0 means violated)


def evaluate(sy):
    viol = sorted(n for n in sy.always() if sy.value(n) > 0)
    unsat = []
    for dn, opts in sy.disjunctions().items():
        if not any(all(sy.value(r) <= 0 for r in o) for o in opts):
            unsat.append(dn)
    return viol, unsat


# ---------------------------------------------------------------- SPW (s' witness)
w = json.load(open(ROOT + "/archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-C/altscale_witness.json"))
sp = Fr(w["scale"]["s_prime"])
dp = V - 4 * sp
iop = (1 - sp) / 2
ok(dp == Fr(w["scale"]["d_prime"]) and w["r"] == 3 and w["kappa"] == "constant 1", "SPW header")
Ax2 = [Fr(t) for t in w["Q2"]["A_x"]]
X4lo, X4hi = 3 * sp + dp - iop, 3 * sp + dp          # Prop G'(b), k = 3, kappa == 1 <= k-1: iota + (3-k) delta0 = iota
inter = max(Fr(0), min(Ax2[1], X4hi) - max(Ax2[0], X4lo))
OUT["SPW"] = {"A_x(Q2)_cap_X4": str(inter), "equals_tex_value": inter == Fr(5179048971, 659181620000)}
ok(inter == Fr(5179048971, 659181620000), "SPW X-kill value")
# own check that A_x of Q2 is its fat interval
Ts = []
zs = []
for key in ("Q1", "Q2"):
    c, s = (Fr(t) for t in w[key]["u"])
    Ts.append(point_tilt(c, s))
    zs += [Fr(t) for t in w[key]["z"]]
f2 = Ts[1]["f"][0]
ok(Ax2 == [zs[2] - f2 / 2, zs[2] + f2 / 2], "SPW A_x = fat interval")
ok(Ax2[0] >= 3 * sp and Ax2[1] <= 3 * sp + dp, "SPW A_x inside the gap [3s', 3s'+d']")
sides = [{"L": ("F", sp), "R": ("F", 2 * sp + dp), "B": ("F", 3 * sp), "T": ("W",)},
         {"L": ("F", 3 * sp), "R": ("F", 3 * sp + dp), "B": ("F", 3 * sp), "T": ("W",)}]
sy = PointSys(sides, sp, Ts, zs)
va, un = evaluate(sy)
OUT["SPW"]["R_rows_gap_type_violated_always"] = va
OUT["SPW"]["R_rows_gap_type_unsatisfied_disjunctions"] = un
ok(not va and not un, "SPW R-rows accept the witness in its gap type")

# ---------------------------------------------------------------- PW (PAIR-WITNESS)
pw = json.load(open(ROOT + "/archive/packing17_proof_7pc6f5x7/reviews/master_parallel_audit_r2_20260922/phase_witness_certificate.json"))
cx, cy = (Fr(t) for t in pw["single"]["centre"])
c, s = (Fr(t) for t in pw["single"]["u"])
s0 = Fr(3937, 4000)
d0 = V - 4 * s0
T1 = point_tilt(c, s)
T2 = point_tilt(c, -s)          # mirror in x = V/2: (c, s) -> (c, -s) up to the square's symmetry
z = [cx, cy, V - cx, cy]
res = {}
for mode in ("R", "X"):
    sides, _ = X.geometry("SW", 3, s0, mode)
    sy = PointSys(sides, s0, [T1, T2], z, (s0 + d0) / 2)
    va, un = evaluate(sy)
    res[mode] = {"violated_always": va, "unsatisfied_disjunctions": un}
res["R"]["psum_B_excess"] = str(PointSys(X.geometry("SW", 3, s0, "R")[0], s0, [T1, T2], z, (s0 + d0) / 2).value("psum:B"))
OUT["PW"] = res
ok(res["R"]["violated_always"] == ["psum:B"] and not res["R"]["unsatisfied_disjunctions"], "PW R-mode: only psum:B")
ok(any(v.startswith("fat:") for v in res["X"]["violated_always"]), "PW X-mode: a fat row fails")

json.dump(OUT, open("out/xc_controls.json", "w"), indent=1, default=str)
print(json.dumps(OUT, default=str)[:1500])
print("XC-CONTROLS PASS" if not BAD else "XC-CONTROLS FAIL %s" % BAD)
