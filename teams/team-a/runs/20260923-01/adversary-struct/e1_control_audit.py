"""Audit item 10: E1 negative control for the class-free parts of Lemma W.

Inputs (read-only):
  (a) Team B's exact rational admissible packing at L = V derived from E1,
      `git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json`
      (read through the Command Line Tools git, read-only);
  (b) archive/legacy_workspace/candidate_data.json (E1, 60-digit decimals taken
      as exact rationals; an approximation of the algebraic packing at U).
For (a) I re-verify admissibility myself (exact frames, containment in
[0,V]^2, pairwise interior disjointness by the separating-axis test).
Then: tilt classification (exact), W1 for every square with tilt <= 1/64,
W2 for every pair of such squares with |Dy| <= d or |Dx| <= d.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-struct/e1_control_audit.py
Output: e1_control_audit.json next to this file.
"""
import json, os, subprocess, sys, hashlib
from fractions import Fraction as F
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, HERE)
from kernel import V, S_OFF, Scale, interiors_disjoint, inside_box

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
SPEC = "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"
sc = Scale(S_OFF)
T = F(1, 64)
TAN_HI = T + T ** 3 / 2      # tan(1/64) < 1/64 + (1/64)^3/2 (tan x = x + x^3/3 + 2x^5/15 + ...)


def verts_cs(x, y, c, sn):
    e1, e2 = (c / 2, sn / 2), (-sn / 2, c / 2)
    return [(x + a * e1[0] + b * e2[0], y + a * e1[1] + b * e2[1])
            for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def tilt_class(c, sn):
    """'near' if unsigned tilt <= 1/64 certified, 'far' if > 1/64 certified."""
    a, b = abs(c), abs(sn)
    ratio = min(a, b) / max(a, b)          # tan of the unsigned tilt (exact frames) or approx
    if ratio <= T:
        return "near", ratio               # atan(ratio) <= ratio <= 1/64
    if ratio > TAN_HI:
        return "far", ratio
    return "undecided", ratio


def audit(squares, L, exact_frames, label):
    rec = {"label": label, "n": len(squares)}
    Ps, info = [], []
    for sq in squares:
        x, y, c, sn = sq
        if exact_frames:
            assert c * c + sn * sn == 1
        P = verts_cs(x, y, c, sn)
        Ps.append(P)
        cls, ratio = tilt_class(c, sn)
        info.append((cls, ratio, abs(c) + abs(sn)))
    if exact_frames:
        rec["inside_[0,L]^2"] = all(inside_box(P, L) for P in Ps)
        rec["pairwise_interiors_disjoint"] = all(interiors_disjoint(Ps[i], Ps[j])
                                                for i in range(len(Ps)) for j in range(i + 1, len(Ps)))
    classes = [c for c, _, _ in info]
    rec["n_near_axis"] = classes.count("near")
    rec["n_far"] = classes.count("far")
    rec["n_undecided"] = classes.count("undecided")
    rec["near_indices"] = [i for i, c in enumerate(classes) if c == "near"]
    rec["min_far_tan_tilt"] = str(min(r for c, r, _ in info if c == "far"))
    # W1 (class-free): p >= (w-s)/2 >= iota etc. for near-axis squares; container [0,V]^2
    w1 = True
    minslack = None
    for i in rec["near_indices"]:
        x, y, c, sn = squares[i]
        w = info[i][2]
        for cc in (x, y):
            p = cc - sc.s / 2
            ok = p >= sc.iota and p + sc.s <= V - sc.iota
            if exact_frames:
                ok = ok and p >= (w - sc.s) / 2 and p + sc.s <= V - (w - sc.s) / 2
            w1 &= ok
            sl = min(p - sc.iota, V - sc.iota - p - sc.s)
            minslack = sl if minslack is None or sl < minslack else minslack
    rec["W1_holds"] = w1
    rec["W1_min_slack"] = str(minslack)
    # W2 (class-free): near-axis pairs with |Dy| <= d must have |Dx| >= sigma0 (and transposed)
    npairs, minsep, w2 = 0, None, True
    nr = rec["near_indices"]
    for a in range(len(nr)):
        for b in range(a + 1, len(nr)):
            xa, ya = squares[nr[a]][:2]
            xb, yb = squares[nr[b]][:2]
            dx, dy = abs(xa - xb), abs(ya - yb)
            for p_, q_ in ((dx, dy), (dy, dx)):
                if q_ <= sc.d:
                    npairs += 1
                    w2 &= p_ >= sc.sigma0
                    minsep = p_ if minsep is None or p_ < minsep else minsep
    rec["W2_pairs_tested"] = npairs
    rec["W2_holds"] = w2
    rec["W2_min_separation"] = str(minsep)
    rec["in_fifteen_core_class"] = rec["n_near_axis"] >= 15
    return rec


out = {}
raw = subprocess.run([GIT, "-C", ROOT, "show", SPEC], capture_output=True, check=True).stdout
out["teamB_blob_sha256"] = hashlib.sha256(raw).hexdigest()
dB = json.loads(raw)
assert F(dB["L"]) == V
sqB = [(F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])) for q in dB["squares"]]
rB = audit(sqB, V, True, "Team B exact rational E1 packing at L = V (49d4f23)")
out["teamB_rational_E1_at_V"] = rB
assert rB["inside_[0,L]^2"] and rB["pairwise_interiors_disjoint"] and len(sqB) == 17
assert rB["W1_holds"] and rB["W2_holds"] and not rB["in_fifteen_core_class"] and rB["n_undecided"] == 0

dA = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
Fd = lambda s_: F(Decimal(s_))
sqA = [(Fd(q["x"]), Fd(q["y"]), Fd(q["cos"]), Fd(q["sin"])) for q in dA["squares"]]
rA = audit(sqA, Fd(dA["L"]), False, "E1 60-digit decimals as rationals (approximate data at U)")
out["E1_decimal_at_U"] = rA
assert rA["W1_holds"] and rA["W2_holds"] and not rA["in_fifteen_core_class"] and rA["n_undecided"] == 0
out["U_less_than_V"] = Fd(dA["L"]) < V

for r in (rB, rA):
    print("%s: n=%d near-axis=%d far=%d (min far tan tilt %.4f) admissible=%s W1=%s (min slack %.3e) W2 pairs=%d holds=%s (min sep %s) in-class=%s" % (
        r["label"], r["n"], r["n_near_axis"], r["n_far"], float(F(r["min_far_tan_tilt"])),
        r.get("pairwise_interiors_disjoint", "n/a (decimal data)"), r["W1_holds"], float(F(r["W1_min_slack"])),
        r["W2_pairs_tested"], r["W2_holds"], "%.8f" % float(F(r["W2_min_separation"])), r["in_fifteen_core_class"]))
with open(os.path.join(HERE, "e1_control_audit.json"), "w") as fh:
    json.dump(out, fh, indent=1, default=str)
print("ALL_PASS e1_control_audit")
