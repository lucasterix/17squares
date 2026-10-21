"""2-D shift grid for the PAIR-WITNESS (mirror-symmetric pair), exact tests as in
explore_pair.py; records whether ANY shift satisfies containment + disjointness +
individual pinned conditions + Theorem X.  Replay: /opt/homebrew/bin/python3
explore_pair_grid.py -> explore_pair_grid.json"""
from fractions import Fraction as F
import json, os
import struct_lemma as S, explore_pair as E

HERE = os.path.dirname(os.path.abspath(__file__))

def test(dx, dy):
    u1 = (F(21, 29), F(20, 29))
    z1 = (F(4556719, 3364000) + dx, F(112277907, 33640000) + dy)
    u2 = (u1[0], -u1[1]); z2 = (S.V - z1[0], z1[1])
    P1, P2 = S.vertices(z1, u1), S.vertices(z2, u2)
    if not all(0 <= t <= S.V for P in (P1, P2) for p in P for t in p): return None
    axes = [(F(1), F(0)), (F(0), F(1)), u1, (-u1[1], u1[0]), u2, (-u2[1], u2[0])]
    if E.separated(P1, P2, axes) < 0: return None
    worst = None
    for name, idx, X, Y in E.pinned_rectangles():
        R = E.rect(X, Y)
        for j, P in enumerate((P1, P2)):
            g = E.separated(P, R, [(F(1), F(0)), (F(0), F(1))] + axes[2 + 2 * j: 4 + 2 * j])
            worst = g if worst is None else min(worst, g)
    rep = S.analyse(S.Scale(F(3937, 4000)), 3, E.breaks, [{"z": z1, "u": u1}, {"z": z2, "u": u2}], "grid")
    return {"dx": str(dx), "dy": str(dy), "pinned_min_gap": str(worst), "pinned_ok": worst >= 0,
            "thmX_ok": rep["satisfies_theorem_X"],
            "Ax_viol": rep["squares"][0]["violation_length_x"], "Ay_viol": rep["squares"][0]["violation_length_y"],
            "n_failing_budget": len([c for c in rep["budget_checks"] if not c["ok"]])}

out = []
steps = [F(i, 400) for i in range(-8, 9)]   # -0.02 .. 0.02
ysteps = [F(i, 400) for i in range(-4, 13)]  # -0.01 .. 0.03
best = None
for dx in steps:
    for dy in ysteps:
        t = test(dx, dy)
        if t is None: continue
        out.append(t)
        score = (t["pinned_ok"] and t["thmX_ok"], min(F(t["pinned_min_gap"]), 0) - F(t["Ax_viol"]) - F(t["Ay_viol"]) - t["n_failing_budget"])
        if best is None or score > best[0]: best = (score, t)
json.dump({"grid": out, "best": best[1]}, open(os.path.join(HERE, "explore_pair_grid.json"), "w"), indent=1)
print("tested", len(out), "shifts; any pinned_ok and thmX_ok:", any(t["pinned_ok"] and t["thmX_ok"] for t in out))
print("best:", best[1])
print("pinned_ok count:", sum(t["pinned_ok"] for t in out), " thmX_ok count:", sum(t["thmX_ok"] for t in out))
