"""(1) Exact E1 in K: certify P_t, P_L facts, isolating intervals of t0 and U, write shared/e1_exact.json.
Run: venv/bin/python e1_exact.py   (exit 0 iff all checks pass)"""
import json, hashlib, sys, os, time
from flint import fmpq_poly, fmpq, fmpz_poly, fmpz, arb, ctx
from kfield import *

OUT_SHARED = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
checks = []


def ck(name, ok):
    checks.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name)


def sturm_count(desc, lo, hi):
    """number of distinct real roots of integer poly in (lo, hi] via exact Sturm sequence"""
    p = fmpq_poly(list(reversed(desc)))
    seq = [p, p.derivative()]
    while seq[-1].degree() > 0:
        r = seq[-2] % seq[-1]
        if r.degree() < 0:
            break
        seq.append(-r)
    def changes(x):
        vals = [q(x) for q in seq]
        vals = [v for v in vals if v != 0]
        return sum(1 for a, b in zip(vals, vals[1:]) if (a < 0) != (b < 0))
    return changes(lo) - changes(hi), seq


def total_real_roots(desc):
    p = fmpq_poly(list(reversed(desc)))
    B = fmpq(1 + max(abs(c) for c in desc[1:]) * 1, abs(desc[0])) + 1   # Cauchy bound
    n, _ = sturm_count(desc, -B, B)
    return n


def ev(desc, x):
    r = fmpq(0)
    for c_ in desc:
        r = r * x + c_
    return r


t_start = time.time()
# --- polynomial facts ---
fPt = fmpz_poly(PT_ASC).factor()
ck("P_t irreducible over Q (flint factor)", len(fPt[1]) == 1 and fPt[1][0][1] == 1 and fPt[1][0][0].degree() == 18)
fPL = fmpz_poly(list(reversed(PL_DESC))).factor()
ck("P_L irreducible over Q (flint factor)", len(fPL[1]) == 1 and fPL[1][0][1] == 1 and fPL[1][0][0].degree() == 18)
nt, _ = sturm_count(PT_DESC, fmpq(3, 8), fmpq(1, 2))
ck("P_t has exactly one root in (3/8, 1/2] (Sturm), P_t(3/8), P_t(1/2) != 0", nt == 1 and ev(PT_DESC, fmpq(3, 8)) != 0 and ev(PT_DESC, fmpq(1, 2)) != 0)
ck("P_t has exactly 4 real roots (Sturm)", total_real_roots(PT_DESC) == 4)
nl, _ = sturm_count(PL_DESC, fmpq(46755, 10000), fmpq(46756, 10000))
ck("P_L has exactly one root in (4.6755, 4.6756] (Sturm)", nl == 1)
ck("P_L has exactly 4 real roots (Sturm)", total_real_roots(PL_DESC) == 4)

# --- isolating interval of t0, width < 1e-40 ---
a, b = t0_interval(140)
ck("t0 interval: 3/8 < a < b < 1/2", fmpq(3, 8) < a < b < fmpq(1, 2))
ck("t0 interval: P_t(a) < 0 < P_t(b) exact", ev(PT_DESC, a) < 0 < ev(PT_DESC, b))
ck("t0 interval width < 1e-40", (b - a) < fmpq(1, 10 ** 40))

# --- identities in K ---
ck("P_t(t) == 0 in K (sanity)", kpoly(PT_DESC, T).is_zero())
ck("P_L(L) == 0 in K", kpoly(PL_DESC, L).is_zero())
ck("L*(1+2t-t^2) == (t+1)(t+5) in K", (L * (1 + 2 * T - T * T) - (T + 1) * (T + 5)).is_zero())
ck("c^2+s^2 == 1 and c7^2+s7^2 == 1 in K", (c * c + s * s - 1).is_zero() and (c7 * c7 + s7 * s7 - 1).is_zero())
ck("w0 == W(t0): s7 = 2w/(1+w^2) consistent", (s7 * (1 + Wk * Wk) - 2 * Wk).is_zero())
for i in range(N):
    ck("square %d rotation (cos^2+sin^2=1)" % i, (SQ[i][2] * SQ[i][2] + SQ[i][3] * SQ[i][3] - 1).is_zero())

# --- isolating interval of U ---
ctx.prec = 600
Ue = enclose(L, 1024)
bits = 140
scale = fmpz(2) ** bits
mU = Ue.mid()
m = fmpz(int(mU.man_exp()[0]) * 2 ** (bits + int(mU.man_exp()[1]))) if int(mU.man_exp()[1]) + bits >= 0 else None
# robust: take floor via Fraction of the arb midpoint
from fractions import Fraction
mid_frac = Fraction(int(mU.man_exp()[0])) * Fraction(2) ** int(mU.man_exp()[1])
fl_ = (mid_frac * 2 ** bits).__floor__()
cU = fmpq(fl_ - 1, scale); dU = fmpq(fl_ + 2, scale)
ck("U enclosure (arb of L(t0)) inside [cU, dU]", Ue > arb(cU) and Ue < arb(dU))
ck("U interval: P_L sign change at endpoints (exact)", (ev(PL_DESC, cU) < 0) != (ev(PL_DESC, dU) < 0) and ev(PL_DESC, cU) != 0 and ev(PL_DESC, dU) != 0)
ck("U interval width < 1e-40 and inside [4.6755, 4.6756]", (dU - cU) < fmpq(1, 10 ** 40) and fmpq(46755, 10000) < cU and dU < fmpq(46756, 10000))
ctx.prec = 53

allok = all(v for _, v in checks)
def kj(x): return x.to_json()
data = {
    "description": "Exact data of Bidwell's 17-square packing E1 in K = Q[t]/(P_t). Every K-element is a list of "
                   "ascending rational coefficients (strings 'p/q'), value = sum c_i t0^i, trailing zeros dropped.",
    "source": "SOLUTION_20260922_2045.tex eqs (eq:Pt),(eq:W),(eq:Lcs),(eq:coords),(eq:x7),(eq:y7), Table tab:squares",
    "conventions": {
        "square": "Q_i = {a_i + p u_i + q v_i : |p|,|q| <= 1/2}, u_i=(cos,sin), v_i=(-sin,cos)",
        "vertices": "P_{i,k} = a_i + (e1 u_i + e2 v_i)/2, (e1,e2)=(+,+),(-,+),(-,-),(+,-) for k=0,1,2,3",
        "edge_normals": "n_{i,m}: m=0: u_i, 1: v_i, 2: -u_i, 3: -v_i (edge m is the face {x: n_{i,m}.(x-a_i)=1/2})",
    },
    "P_t_desc": PT_DESC, "P_L_desc": PL_DESC,
    "W_num_desc": W_NUM_DESC, "W_den": W_DEN,
    "identity": "U = L(t0) with L(t) = (t+1)(t+5)/(1+2t-t^2); tan(theta/2)=t0, tan(theta7/2)=w0=W(t0)",
    "t0_isolating_interval": [str(a), str(b)],
    "t0_interval_note": "P_t(a) < 0 < P_t(b), exact; P_t irreducible with exactly one root in [3/8,1/2] (Sturm)",
    "U_isolating_interval": [str(cU), str(dU)],
    "U_interval_note": "P_L(cU), P_L(dU) of opposite sign, exact; P_L irreducible, unique root in [4.6755,4.6756] (Sturm); P_L(L)=0 in K",
    "t0_float": "0.46838145952353194203705134828297513607", "U_float": Ue.str(45),
    "K": {"t": kj(T), "w": kj(Wk), "L": kj(L), "c": kj(c), "s": kj(s), "c7": kj(c7), "s7": kj(s7)},
    "squares": [], "checks": [[n_, v] for n_, v in checks], "all_checks_pass": allok,
}
for i in range(N):
    x, y, C, S = SQ[i]
    data["squares"].append({"i": i, "x": kj(x), "y": kj(y), "cos": kj(C), "sin": kj(S),
                            "float": [fl(x), fl(y), fl(C), fl(S)],
                            "vertices": [[kj(vert(i, k)[0]), kj(vert(i, k)[1])] for k in range(4)]})
os.makedirs(os.path.dirname(OUT_SHARED), exist_ok=True)
blob = json.dumps(data, indent=1).encode()
open(OUT_SHARED, "wb").write(blob)
open("e1_exact.json", "wb").write(blob)
h = hashlib.sha256(blob).hexdigest()
open(OUT_SHARED + ".sha256", "w").write(h + "  e1_exact.json\n")
print("wrote", OUT_SHARED, "sha256", h, "checks", sum(v for _, v in checks), "/", len(checks), "time %.1fs" % (time.time() - t_start))
sys.exit(0 if allok else 1)
