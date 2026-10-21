#!/opt/homebrew/bin/python3
"""
Refuter check for audit item 8 (proof of thm:four in CHORD_CORE_THEOREM.tex):
  "every listed interval (K_H for type A, K_R for type T) has left endpoint <= V-1+E",
  which needs e_R(w) <= E for all type-T widths w in (w(delta), w(beta)].

Exact arithmetic with fractions.Fraction only. No producer or auditor code is imported.
Constants are re-typed from the TeX tables of the producer file (commit c91f22d4).

Part A: symbolic identity e_R(w) - e_H(w) = (R-H)(w^2-1)/2  (random rational spot checks;
        the algebra is one line).
Part B: row-independent-of-transcendentals certificate: for each row, R = V-4H satisfies
        1/2 < R < H <= 1 and R <= 828/1000 < 2(sqrt2-1); hence e_R(w) = (w-1)(R(w+1)/2 - 1) <= 0
        for every w in [1, sqrt2], so e_R(w(delta)), e_R(w(beta)) <= 0 <= E.  Exact.
Part C: own transcendental enclosures (Machin pi, alternating Taylor partial sums) for
        w(delta), w(beta); convex-endpoint upper bounds for e_R(w(delta)), e_R(w(beta)),
        e_H(w(delta)); exact comparison with the tabulated E.  Exact enclosure direction:
        e is convex, so max over an enclosure [w_lo, w_hi] is at an endpoint.
Part D: E1 negative control (LABELLED FLOAT): fold each E1 tilt into [0, pi/4] and count
        tilts > 8.28 deg.  The theorem domains need ALL tilts <= 8.28 deg.

Replay:  /opt/homebrew/bin/python3 check_item8.py   (writes check_item8.json, prints summary)
"""
import json, math, os, random, sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
V = Fr(11689, 2500)

def F(s):
    return Fr(str(s))

# ---- constants re-typed from the producer TeX tables (commit c91f22d4) ----
# thm:four rows: (name, delta, beta, H, S, E)   delta/beta in degrees unless 'rad'
F_ROWS = [
 ("F1",  ("rad", Fr(1,64)), F("8.28"), F("1"),      F("0.934615436"), F("0.000120161")),
 ("F2",  F("0.5"),  F("8.28"), F("1"),      F("0.934574228"), F("0.000037745")),
 ("F3",  F("2"),    F("8.27"), F("1"),      F("0.934755636"), F("0.000587914")),
 ("F4",  F("3"),    F("8.24"), F("1"),      F("0.934829731"), F("0.001298741")),
 ("F5",  F("3.5"),  F("8.23"), F("1"),      F("0.932909112"), F("0.001751334")),
 ("F6",  F("4"),    F("8.2"),  F("0.9992"), F("0.928155047"), F("0.002210358")),
 ("F7",  F("4.1"),  F("8.16"), F("0.9967"), F("0.926672312"), F("0.002140902")),
 ("F8",  F("4.2"),  F("8.12"), F("0.9943"), F("0.925198659"), F("0.002072504")),
 ("F9",  F("4.3"),  F("8.08"), F("0.9918"), F("0.923727296"), F("0.001990717")),
 ("F10", F("4.4"),  F("8.04"), F("0.9894"), F("0.92226479"),  F("0.001910313")),
 ("F11", F("4.5"),  F("8.01"), F("0.9869"), F("0.920937795"), F("0.001816158")),
 ("F12", F("4.6"),  F("7.97"), F("0.9845"), F("0.919486435"), F("0.001723712")),
 ("F13", F("4.7"),  F("7.76"), F("0.9759"), F("0.91918292"),  F("0.001119008")),
]
# thm:main rows (e_R is not used by thm:main; included only to show R<H and e_R<=0 there too)
C_ROWS = [
 ("C1",  ("rad", Fr(1,64)), F("8.28"), F("1"),      None, F("0.000120161")),
 ("C2",  F("0.5"),  F("8.28"), F("1"),      None, F("0.000037745")),
 ("C3",  F("2"),    F("8.27"), F("1"),      None, F("0.000587914")),
 ("C4",  F("3"),    F("8.24"), F("1"),      None, F("0.001298741")),
 ("C5",  F("4"),    F("8.21"), F("1"),      None, F("0.002266027")),
 ("C6",  F("4.4"),  F("8.20"), F("1"),      None, F("0.002721138")),
 ("C7",  F("4.5"),  F("8.14"), F("0.996"),  None, F("0.002527935")),
 ("C8",  F("4.6"),  F("7.99"), F("0.9857"), None, F("0.001819641")),
 ("C9",  F("4.7"),  F("7.85"), F("0.9758"), None, F("0.001110842")),
 ("C10", F("4.8"),  F("7.73"), F("0.9663"), None, F("0.000403618")),
 ("C11", F("4.9"),  F("7.60"), F("0.9567"), None, F("0")),
 ("C12", F("5"),    F("7.46"), F("0.947"),  None, F("0")),
]

def e(Hc, w):      # e_H(w) with parameter Hc (H or R)
    return 1 - w + Hc * (w*w - 1) / 2

def ell(Hc, w):    # ell_H(w)
    return w - Hc * (w*w - 1)

results = {"parts": {}, "rows": {}, "fail": []}
def record(name, ok, detail=""):
    results["rows"].setdefault(name, []).append({"ok": bool(ok), "detail": detail})
    if not ok:
        results["fail"].append(name + ": " + detail)

# ---------------- Part A: identity ----------------
random.seed(20260922)
identity_ok = True
for _ in range(200):
    w = 1 + Fr(random.randint(0, 10**6), 10**6) * (Fr(1414214, 10**6) - 1)
    H = Fr(random.randint(900000, 10**6), 10**6)
    R = V - 4*H
    lhs = e(R, w) - e(H, w)
    rhs = (R - H) * (w*w - 1) / 2
    if lhs != rhs:
        identity_ok = False
results["parts"]["A_identity_eR_minus_eH"] = identity_ok

# ---------------- Part B: exact, no transcendentals ----------------
# 2(sqrt2 - 1) > 828/1000  <=>  sqrt2 > 1.414  <=>  2 > 1.414^2 = 1.999396   (exact)
assert Fr(1414, 1000)**2 < 2
R_CAP = Fr(828, 1000)
# e_R(w) = (w-1) * (R(w+1)/2 - 1) <= 0 on [1, sqrt2] iff R(w+1)/2 <= 1 for all such w
# iff R (1+sqrt2)/2 <= 1 iff R <= 2/(1+sqrt2) = 2(sqrt2-1).  R <= 0.828 < 2(sqrt2-1) suffices.
partB_all = True          # certificate: the 13 thm:four rows (the only rows where e_R is used)
partB_C_info = {}         # informational only: thm:main (C rows) never uses e_R
for rows, is_cert in ((F_ROWS, True), (C_ROWS, False)):
    for row in rows:
        name, d, b, H, S, E = row
        R = V - 4*H
        ok1 = (Fr(1,2) < R) and (R < H) and (H <= 1)          # 1/2 < R < H <= 1
        ok2 = (R <= R_CAP)                                     # => e_R <= 0 on [1, sqrt2]
        ok3 = (E >= 0)
        ok = ok1 and ok2 and ok3
        if is_cert:
            partB_all &= ok
            record(name, ok, f"PartB: R={R} ; 1/2<R<H<=1:{ok1} ; R<=0.828:{ok2} ; E>=0:{ok3} => e_R<=0<=E on [1,sqrt2]")
        else:
            partB_C_info[name] = {"R": str(R), "half<R<H<=1": ok1, "R<=0.828 (e_R<=0 on [1,sqrt2])": ok2,
                                   "note": "thm:main does not use e_R; informational"}
results["parts"]["B_eR_nonpositive_all_F_rows"] = partB_all
results["parts"]["B_C_rows_informational"] = partB_C_info

# ---------------- Part C: own transcendental enclosures ----------------
def atan_bounds(x, n_terms):
    """alternating series partial sums; returns (lo, hi) bracketing atan(x), 0<x<=1"""
    s = Fr(0); sums = []
    p = x
    for k in range(n_terms):
        term = p / (2*k + 1)
        s += term if k % 2 == 0 else -term
        sums.append(s)
        p *= x*x
    a, b = sums[-2], sums[-1]
    return (min(a, b), max(a, b))

def pi_bounds():
    a5 = atan_bounds(Fr(1, 5), 40)
    a239 = atan_bounds(Fr(1, 239), 10)
    return (16*a5[0] - 4*a239[1], 16*a5[1] - 4*a239[0])

def sin_bounds(x, n_terms=14):
    s = Fr(0); sums = []; p = x; fact = 1
    for k in range(n_terms):
        term = p / fact
        s += term if k % 2 == 0 else -term
        sums.append(s)
        p *= x*x; fact *= (2*k+2)*(2*k+3)
    a, b = sums[-2], sums[-1]
    return (min(a, b), max(a, b))

def cos_bounds(x, n_terms=14):
    s = Fr(0); sums = []; p = Fr(1); fact = 1
    for k in range(n_terms):
        term = p / fact
        s += term if k % 2 == 0 else -term
        sums.append(s)
        p *= x*x; fact *= (2*k+1)*(2*k+2)
    a, b = sums[-2], sums[-1]
    return (min(a, b), max(a, b))

PI_LO, PI_HI = pi_bounds()
assert PI_LO < PI_HI and Fr(314159, 100000) < PI_LO and PI_HI < Fr(314160, 100000)

def w_enclosure(angle):
    """angle: Fraction degrees, or ('rad', Fraction).  w(t)=cos t+sin t increasing on [0,pi/4]."""
    if isinstance(angle, tuple):
        t_lo = t_hi = angle[1]
    else:
        t_lo = angle * PI_LO / 180
        t_hi = angle * PI_HI / 180
    assert 0 <= t_lo <= t_hi <= 1
    w_lo = sin_bounds(t_lo)[0] + cos_bounds(t_lo)[0]
    w_hi = sin_bounds(t_hi)[1] + cos_bounds(t_hi)[1]
    # w(t) >= 1 on [0, pi/4] exactly; keep enclosure inside [1, sqrt2] safe side
    w_lo = max(w_lo, Fr(1))
    return (w_lo, w_hi)

def convex_max(Hc, w_lo, w_hi):
    return max(e(Hc, w_lo), e(Hc, w_hi))

def rnd(x, nd=12):
    return float(round(x, nd)) if isinstance(x, Fr) else x

partC_all = True
summary_rows = []
for row in F_ROWS:
    name, d, b, H, S, E = row
    R = V - 4*H
    wd = w_enclosure(d); wb = w_enclosure(b)
    eR_wd_hi = convex_max(R, *wd)
    eR_wb_hi = convex_max(R, *wb)
    eH_wd_hi = convex_max(H, *wd)
    # the objection's inequalities:
    ok_eR_wd = eR_wd_hi <= E                  # e_R(w(delta)) <= E
    ok_eR_wb = eR_wb_hi <= E                  # e_R(w(beta)) <= E  (this IS in eq:fourwalls)
    ok_eH_wd = eH_wd_hi <= E                  # e_H(w(delta)) <= E (in eq:fourwalls)
    # sup of e_R over [w(delta), w(beta)] (convex => endpoints), rigorous upper bound:
    eR_sup_hi = max(eR_wd_hi, eR_wb_hi)
    ok_sup = eR_sup_hi <= E
    # comparison used by auditor's repair: e_R(w(delta)) <= e_H(w(delta)) at the *same* w
    # (exact for any w>=1 given R<H; check at both enclosure endpoints)
    ok_cmp = all(e(R, w) <= e(H, w) for w in wd)
    ok = ok_eR_wd and ok_eR_wb and ok_eH_wd and ok_sup and ok_cmp
    partC_all &= ok
    detail = (f"PartC: w(delta) in [{rnd(wd[0])},{rnd(wd[1])}], w(beta) in [{rnd(wb[0])},{rnd(wb[1])}]; "
              f"e_R(w(delta))<= {rnd(eR_wd_hi)} ; e_R(w(beta))<= {rnd(eR_wb_hi)} ; e_H(w(delta))<= {rnd(eH_wd_hi)} ; E={float(E)}")
    record(name, ok, detail)
    summary_rows.append((name, rnd(eR_wd_hi), rnd(eR_wb_hi), rnd(eH_wd_hi), float(E), ok))
results["parts"]["C_own_enclosure_eR_le_E_all_F_rows"] = partC_all
results["pi_enclosure"] = [str(PI_LO), str(PI_HI)]

# ---------------- Part D: E1 negative control (LABELLED FLOAT) ----------------
e1_path = os.path.join(HERE, "..", "..", "..", "..", "..", "..", "archive", "legacy_workspace", "candidate_data.json")
e1_path = os.path.normpath(e1_path)
try:
    E1 = json.load(open(e1_path))
    tilts_deg = []
    for sq in E1["squares"]:
        c = abs(float(Fr(sq["cos"]))); s = abs(float(Fr(sq["sin"])))
        lo, hi = min(c, s), max(c, s)
        tau = math.degrees(math.atan2(lo, hi))   # folded unsigned tilt in [0, 45] deg
        tilts_deg.append(tau)
    n_big = sum(1 for t in tilts_deg if t > 8.28)
    n_gt_delta_min = sum(1 for t in tilts_deg if t > math.degrees(1/64))
    results["parts"]["D_E1_control_FLOAT"] = {
        "label": "FLOAT (discovery/control only, not a certificate)",
        "tilts_deg_sorted": sorted(round(t, 3) for t in tilts_deg),
        "count_tilts_gt_8.28deg": n_big,
        "count_tilts_gt_1/64rad": n_gt_delta_min,
        "E1_inside_any_excluded_row": (n_big == 0),
    }
    e1_ok = (n_big > 0)
except Exception as ex:  # keep the check honest if the archive path differs
    results["parts"]["D_E1_control_FLOAT"] = {"error": repr(ex), "path": e1_path}
    e1_ok = False

all_ok = identity_ok and partB_all and partC_all and e1_ok
results["ALL_PASS"] = all_ok
with open(os.path.join(HERE, "check_item8.json"), "w") as fh:
    json.dump(results, fh, indent=1, default=str)

print("Part A identity e_R-e_H=(R-H)(w^2-1)/2 (200 rational spot checks):", identity_ok)
print("Part B exact: 1/2<R<H<=1, R<=0.828<2(sqrt2-1), E>=0 for all 13 F rows =>", partB_all,
      "(e_R<=0<=E on [1,sqrt2] in every thm:four row; no transcendental enclosure needed)")
print("  C rows (informational, e_R unused by thm:main): R<=0.828 fails for",
      [k for k,v in partB_C_info.items() if not v["R<=0.828 (e_R<=0 on [1,sqrt2])"]], "; 1/2<R<H<=1 holds for all C rows:",
      all(v["half<R<H<=1"] for v in partB_C_info.values()))
print("Part C own enclosures (pi enclosure width %.3e):" % float(PI_HI - PI_LO))
print("  row   e_R(w(d))<=   e_R(w(b))<=   e_H(w(d))<=      E        ok")
for r in summary_rows:
    print("  %-4s %13.9f %13.9f %13.9f %12.9f  %s" % r)
print("Part C all F rows pass:", partC_all)
print("Part D E1 control (FLOAT):", results["parts"]["D_E1_control_FLOAT"].get("count_tilts_gt_8.28deg"),
      "tilts > 8.28 deg ->", "outside all excluded rows" if e1_ok else "PROBLEM")
print("ALL_PASS:", all_ok)
sys.exit(0 if all_ok else 1)
