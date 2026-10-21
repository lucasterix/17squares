#!/opt/homebrew/bin/python3
"""Exact (fractions.Fraction) check of the item-8 step of thm:four in
research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex (commit c91f22d4).

The step: for every type T square (tilt in (delta, beta], width w in (w(delta), w(beta)])
the interval K_R has left endpoint <= V - 1 + e_R(w) <= V - 1 + E, where
    e_R(w) = 1 - w + R (w^2 - 1)/2,   R = V - 4H,   V = 11689/2500.

Route "as written" (convexity of e_R on [1, w(beta)] + (eq:fourwalls)):
    sup_{w in [1, w(beta)]} e_R(w) <= max(e_R(1), e_R(w(beta))) = max(0, e_R(w(beta))) <= E.
Route of the auditor (convexity on [w(delta), w(beta)] + comparison with e_H):
    e_R(w) <= max(e_R(w(delta)), e_R(w(beta))),  e_R - e_H = (R - H)(w^2 - 1)/2 <= 0.

Everything here is exact rational arithmetic. Transcendental values are enclosed:
pi by Machin's formula with alternating partial sums; sin, cos on [0, 1] by
alternating Taylor partial sums (consecutive partial sums bracket the value because
the terms decrease in absolute value for |x| <= 1). Enclosure direction for the
upper bounds: e_R and e_H are convex (second derivative R, H > 0), so for the true
width w in [w_lo, w_hi] we have e(w) <= max(e(w_lo), e(w_hi)).

Row constants are transcribed from the two F tables of the TeX file (delta, beta in
degrees except F1's delta = 1/64 rad; H; E). Nothing is imported from producer code.

Replay:  /opt/homebrew/bin/python3 check_item8.py
Expected: last line "ALL CHECKS PASS  (n_checks=...)" and check_item8.json written.
"""
from fractions import Fraction as Fr
import json, os, sys

V = Fr(11689, 2500)

# ---------- exact enclosures ----------
def atan_brackets(x, n=25):
    """Alternating partial sums of arctan x for rational 0 < x <= 1. Returns (lo, hi)."""
    s = Fr(0); sums = []
    for k in range(n):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        sums.append(s)
    a, b = sums[-2], sums[-1]
    return (min(a, b), max(a, b))

def pi_enclosure():
    a_lo, a_hi = atan_brackets(Fr(1, 5))
    b_lo, b_hi = atan_brackets(Fr(1, 239))
    return (16 * a_lo - 4 * b_hi, 16 * a_hi - 4 * b_lo)

def sin_brackets(x, n=14):
    assert 0 <= x <= 1
    s = Fr(0); sums = []; fact = 1
    for k in range(n):
        p = 2 * k + 1
        if k > 0:
            fact *= (2 * k) * (2 * k + 1)
        s += (-1) ** k * x ** p / fact
        sums.append(s)
    a, b = sums[-2], sums[-1]
    return (min(a, b), max(a, b))

def cos_brackets(x, n=14):
    assert 0 <= x <= 1
    s = Fr(0); sums = []; fact = 1
    for k in range(n):
        if k > 0:
            fact *= (2 * k - 1) * (2 * k)
        s += (-1) ** k * x ** (2 * k) / fact
        sums.append(s)
    a, b = sums[-2], sums[-1]
    return (min(a, b), max(a, b))

DEN = 10 ** 40
def round_out(lo, hi, den=DEN):
    """Round an enclosure [lo, hi] outward to denominator den (safe direction: lo down, hi up)."""
    lo_r = Fr(lo.numerator * den // lo.denominator, den)                 # floor
    hi_r = Fr(-((-hi.numerator * den) // hi.denominator), den)          # ceil
    assert lo_r <= lo <= hi <= hi_r
    return (lo_r, hi_r)

PI_LO, PI_HI = round_out(*pi_enclosure())

def w_enclosure_rad(t_lo, t_hi):
    """w(t) = cos t + sin t for t in [t_lo, t_hi] subset [0, 1] rad (sin up, cos down)."""
    s_lo, _ = sin_brackets(t_lo)
    _, s_hi = sin_brackets(t_hi)
    c_lo, _ = cos_brackets(t_hi)
    _, c_hi = cos_brackets(t_lo)
    return round_out(c_lo + s_lo, c_hi + s_hi)

def w_enclosure_deg(d):
    t_lo = d * PI_LO / 180
    t_hi = d * PI_HI / 180
    return w_enclosure_rad(t_lo, t_hi)

# ---------- the functions of the theorem ----------
def e_(C, w):        # e_C(w) = 1 - w + C (w^2 - 1)/2
    return 1 - w + C * (w * w - 1) / 2

def ell_(C, w):      # ell_C(w) = w - C (w^2 - 1)
    return w - C * (w * w - 1)

# ---------- rows F1..F13 (from the TeX tables) ----------
def D(s):            # exact decimal string -> Fraction
    return Fr(s)

ROWS = [
    # name, delta (Fraction, rad if is_rad else deg), is_rad, beta_deg, H, E
    ("F1",  Fr(1, 64),  True,  D("8.28"), D("1"),      D("0.000120161")),
    ("F2",  D("0.5"),   False, D("8.28"), D("1"),      D("0.000037745")),
    ("F3",  D("2"),     False, D("8.27"), D("1"),      D("0.000587914")),
    ("F4",  D("3"),     False, D("8.24"), D("1"),      D("0.001298741")),
    ("F5",  D("3.5"),   False, D("8.23"), D("1"),      D("0.001751334")),
    ("F6",  D("4"),     False, D("8.2"),  D("0.9992"), D("0.002210358")),
    ("F7",  D("4.1"),   False, D("8.16"), D("0.9967"), D("0.002140902")),
    ("F8",  D("4.2"),   False, D("8.12"), D("0.9943"), D("0.002072504")),
    ("F9",  D("4.3"),   False, D("8.08"), D("0.9918"), D("0.001990717")),
    ("F10", D("4.4"),   False, D("8.04"), D("0.9894"), D("0.001910313")),
    ("F11", D("4.5"),   False, D("8.01"), D("0.9869"), D("0.001816158")),
    ("F12", D("4.6"),   False, D("7.97"), D("0.9845"), D("0.001723712")),
    ("F13", D("4.7"),   False, D("7.76"), D("0.9759"), D("0.001119008")),
]

checks = []
def chk(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})

def f(x):  # short decimal for display only (exact values live in the JSON as strings)
    return f"{float(x):.12g}"

# sanity of the pi enclosure
chk("pi enclosure: 3.14159265358979 < pi_lo <= pi_hi < 3.1415926535898",
    Fr("3.14159265358979") < PI_LO <= PI_HI < Fr("3.1415926535898"),
    f"width={float(PI_HI - PI_LO):.3e}")

rows_out = []
for name, delta, is_rad, beta_deg, H, E in ROWS:
    R = V - 4 * H
    wd_lo, wd_hi = w_enclosure_rad(delta, delta) if is_rad else w_enclosure_deg(delta)
    wb_lo, wb_hi = w_enclosure_deg(beta_deg)

    # hypotheses actually used by the step
    chk(f"{name} 5H > V (hence R < H)", 5 * H > V and R < H, f"R={f(R)} H={f(H)}")
    chk(f"{name} E >= 0", E >= 0)
    chk(f"{name} enclosures sane: 1 <= wd_lo <= wd_hi < wb_lo <= wb_hi <= sqrt2",
        1 <= wd_lo <= wd_hi < wb_lo <= wb_hi and wb_hi * wb_hi <= 2,
        f"w(delta) in [{f(wd_lo)},{f(wd_hi)}], w(beta) in [{f(wb_lo)},{f(wb_hi)}]")

    # (eq:fourwalls) as displayed: E >= max(0, e_H(w(delta)), e_R(w(beta)))   (convex-max over enclosures)
    eH_delta_max = max(e_(H, wd_lo), e_(H, wd_hi))
    eR_beta_max = max(e_(R, wb_lo), e_(R, wb_hi))
    chk(f"{name} fourwalls: E >= e_H(w(delta)) [convex-max over enclosure]", E >= eH_delta_max,
        f"e_H(w(delta)) <= {f(eH_delta_max)}")
    chk(f"{name} fourwalls: E >= e_R(w(beta)) [convex-max over enclosure]", E >= eR_beta_max,
        f"e_R(w(beta)) <= {f(eR_beta_max)}")

    # ROUTE AS WRITTEN: sup_{[1, w(beta)]} e_R <= max(e_R(1), e_R(w(beta))) = max(0, e_R(w(beta))) <= E
    chk(f"{name} e_R(1) == 0 exactly", e_(R, Fr(1)) == 0)
    sup_T_as_written = max(Fr(0), eR_beta_max)
    chk(f"{name} AS WRITTEN: sup e_R on [1,w(beta)] <= E", sup_T_as_written <= E,
        f"bound={f(sup_T_as_written)} E={f(E)}")
    # type A analogue, same convention as thm:main: sup_{[1, w(delta)]} e_H <= max(0, e_H(w(delta))) <= E
    sup_A = max(Fr(0), eH_delta_max)
    chk(f"{name} type A: sup e_H on [1,w(delta)] <= E", sup_A <= E, f"bound={f(sup_A)}")

    # AUDITOR ROUTE: e_R(w(delta)) <= e_H(w(delta)) <= E via the identity e_R - e_H = (R-H)(w^2-1)/2
    for tag, w in (("w(delta)_lo", wd_lo), ("w(delta)_hi", wd_hi), ("w(beta)_lo", wb_lo), ("w(beta)_hi", wb_hi)):
        chk(f"{name} identity e_R-e_H == (R-H)(w^2-1)/2 at {tag}",
            e_(R, w) - e_(H, w) == (R - H) * (w * w - 1) / 2)
    eR_delta_max = max(e_(R, wd_lo), e_(R, wd_hi))
    chk(f"{name} AUDITOR: e_R(w(delta)) <= e_H(w(delta)) [enclosure endpoints]",
        e_(R, wd_lo) <= e_(H, wd_lo) and e_(R, wd_hi) <= e_(H, wd_hi))
    chk(f"{name} AUDITOR: max(e_R(w(delta)), e_R(w(beta))) <= E", max(eR_delta_max, eR_beta_max) <= E,
        f"bound={f(max(eR_delta_max, eR_beta_max))}")

    # side facts (informational, but checked exactly): e_R decreasing on [1, w(beta)] since w(beta) < 1/R,
    # hence e_R(w(beta)) < 0 and E >= 0 alone would already suffice for the T squares in every certified row
    chk(f"{name} side: w(beta) < 1/R (e_R decreasing on [1,w(beta)])", wb_hi * R < 1, f"1/R={f(1/R)}")
    chk(f"{name} side: e_R(w(beta)) < 0", eR_beta_max < 0, f"e_R(w(beta)) <= {f(eR_beta_max)}")
    # K_R subset [0,V] needs 0 < ell_R(w) <= w on [1, w(beta)]  (concave ell_R: min at endpoints)
    chk(f"{name} side: 0 < ell_R(w) <= w on [1,w(beta)] [concave-min]",
        min(ell_(R, Fr(1)), ell_(R, wb_lo), ell_(R, wb_hi)) > 0 and ell_(R, wb_hi) <= wb_hi)

    rows_out.append({
        "row": name, "H": str(H), "R": str(R), "E": str(E),
        "w_delta_enclosure": [str(wd_lo), str(wd_hi)],
        "w_beta_enclosure": [str(wb_lo), str(wb_hi)],
        "sup_eR_on_[1,w(beta)]_upper_bound": str(sup_T_as_written),
        "eR_w_delta_upper_bound": str(eR_delta_max),
        "eR_w_beta_upper_bound": str(eR_beta_max),
        "eH_w_delta_upper_bound": str(eH_delta_max),
    })

n_ok = sum(c["ok"] for c in checks)
n_fail = len(checks) - n_ok
out = {
    "file": "research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex",
    "producer_commit": "c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6",
    "item": "rp4-audit-analytic item 8 (e_R(w) <= E for type T squares in thm:four)",
    "arithmetic": "fractions.Fraction throughout; transcendental values enclosed by alternating partial sums",
    "pi_enclosure": [str(PI_LO), str(PI_HI)],
    "pass_count": n_ok, "fail_count": n_fail,
    "rows": rows_out,
    "checks": checks,
}
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "check_item8.json"), "w") as fh:
    json.dump(out, fh, indent=1)

for c in checks:
    if not c["ok"]:
        print("FAIL:", c["name"], c["detail"])
print(f"rows={len(ROWS)}  pass={n_ok}  fail={n_fail}")
print("ALL CHECKS PASS" if n_fail == 0 else "SOME CHECKS FAILED", f" (n_checks={len(checks)})")
sys.exit(0 if n_fail == 0 else 1)
