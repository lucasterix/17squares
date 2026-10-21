"""sa_controls.py -- si20-closure-audit (own code): negative and positive controls.

(1) E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals) and
    Team B's exact rational E1 at L = V (git show 49d4f23:..., sha256 pinned): count unsigned tilts
    > 1/64 exactly; both must lie OUTSIDE the exactly-three class C14 (so SI20 cannot exclude them).
    On B's exact E1 at V (an actual packing): Lemma S2 holds for every (T, A) pair and S1 for every
    (A, A) pair (actual-packing controls of the two separation lemmas).
(2) The nine master-verified actual 16-square configurations (git show 8aa475b:research/master/
    update-review-20260924/inputs/pack16/*.json): re-verified here with my own exact SAT and walls;
    their 14 near-axis squares satisfy Fix for holes {(1,1),(2,2)} (so constant holes, the si 20
    structure); their two T squares are typed with my own typing (sa_struct.py J and bands) and must
    NOT be of a closed single type and must NOT form a closed pair type (sa_union.json) -- otherwise the
    closure would exclude an actual configuration.  S2 (all 28 T-A pairs) and S1 (all 91 A-A pairs)
    are checked on each.
Prints SA CONTROLS PASS."""
import hashlib, json, os, subprocess, sys
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sa_geom import (V, s, d, gam, EPS, MMIN, MMAX, cm, am, reduce_rot, tilt_gt_eps, s2_options, s1_value,
                     interiors_disjoint, halfwidth)
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
iota = (1 - s) / 2
eL, eR = s + iota, 3 * s + d - iota
CELLS = [f"0{a}0{b}" for a in "12B" for b in "12B"]


def gshow(spec):
    return subprocess.run([GIT, "-C", WT, "show", spec], capture_output=True, check=True).stdout


def frames_from_rot(C, S):
    C, S = Q(C), Q(S)
    return ((C, S), (-S, C))


def e1_checks():
    out = {}
    legacy = json.load(open(os.path.join(WT, "archive", "legacy_workspace", "candidate_data.json")))
    nT = 0
    for sq in legacy["squares"]:
        c, a, g = reduce_rot(Q(sq["cos"]), Q(sq["sin"]))
        t = tilt_gt_eps(a)
        assert t is not None
        nT += t
    out["E1_legacy_tilts_gt_1_64"] = nT
    raw = gshow("49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json")
    sh = hashlib.sha256(raw).hexdigest()
    assert sh.startswith("80517f41"), sh
    B = json.loads(raw)
    assert Q(B["L"]) == V
    sq = []
    for q in B["squares"]:
        C, S = Q(q["cos"]), Q(q["sin"])
        assert C * C + S * S == 1
        sq.append(((Q(q["x"]), Q(q["y"])), frames_from_rot(C, S), reduce_rot(C, S)))
    # actual packing at V: walls and SAT (own check)
    for (z, f, _r) in sq:
        hx = halfwidth(f, (Q(1), Q(0))); hy = halfwidth(f, (Q(0), Q(1)))
        assert z[0] - hx >= 0 and z[0] + hx <= V and z[1] - hy >= 0 and z[1] + hy <= V
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            assert interiors_disjoint(sq[i][0], sq[i][1], sq[j][0], sq[j][1])
    T = [x for x in sq if tilt_gt_eps(x[2][1])]
    A = [x for x in sq if tilt_gt_eps(x[2][1]) is False]
    assert len(T) + len(A) == 17
    out["E1_at_V_tilts_gt_1_64"] = len(T)
    ms2 = min(max(s2_options(t[2][0], t[2][1], t[2][2], t[0], a_[0]).values()) for t in T for a_ in A)
    ms1 = min(s1_value(A[i][0], A[j][0]) for i in range(len(A)) for j in range(i + 1, len(A)))
    out["E1_at_V_S2_min_best_slack"] = float(ms2)
    out["E1_at_V_S1_min_slack"] = float(ms1)
    assert ms2 >= 0 and ms1 >= 0
    assert out["E1_legacy_tilts_gt_1_64"] != 3 and out["E1_at_V_tilts_gt_1_64"] != 3
    return out


def typing_label(z, f):
    """labels of a T square's fat interval (z centre, f fat length) in J with bands C1, C2 (g = 2s)."""
    lo, hi = z - f / 2, z + f / 2
    assert eL <= lo and hi <= eR, "fat interval not in J"
    meets1 = max(lo, s + d) < min(hi, 2 * s)
    meets2 = max(lo, 2 * s + d) < min(hi, 3 * s)
    labs = set()
    if not meets2:
        labs.add("1")
    if not meets1:
        labs.add("2")
    if meets1 and meets2:
        labs.add("B")
    assert labs
    return labs


def pack16_checks():
    u = json.load(open(os.path.join(HERE, "out", "sa_union.json")))
    closed_single = {tuple(map(tuple, k))[0] for k in u["closed_single"]}
    closed_pair = {tuple(sorted(map(tuple, k))) for k in u["closed_pair"]}
    names = ["mm_8_8_transpose", "mp_rplus_m64_rot180", "mp_wide_a_rot180", "own_mm_8_8", "own_mp_8_8",
             "own_pm_8_8", "own_pp_8_8", "pm_wide_a", "pm_wide_b"]
    rep = {}
    for nm in names:
        raw = gshow(f"8aa475b:research/master/update-review-20260924/inputs/pack16/{nm}.json")
        P = json.loads(raw)
        squares, Tsq, Asq = [], [], {}
        for i, (mstr, g) in enumerate(zip(P["m"], P["signs"])):
            m = Q(mstr); c, a = cm(m), am(m)
            assert 1 / Q(128) <= m <= MMAX and a > EPS            # t > 1/64 (sin t > 1/64)
            z = (Q(P["T"][i][0]), Q(P["T"][i][1]))
            fr = ((c, g * a), (-g * a, c))
            Tsq.append((z, fr, m, g, c, a)); squares.append((z, fr))
        for key, (x, y, r) in P["A"].items():
            r = Q(r)
            assert abs(r) <= Q(1, 128)                            # tilt 2 atan|r| <= 2|r| <= 1/64
            C, S = (1 - r * r) / (1 + r * r), 2 * r / (1 + r * r)
            z = (Q(x), Q(y)); fr = ((C, S), (-S, C))
            k, l = int(key[0]), int(key[1])
            p, q = z[0] - s / 2, z[1] - s / 2                     # core corner (core centred at the A centre)
            assert k * s <= p <= k * s + d and l * s <= q <= l * s + d, ("Fix fails", nm, key)
            Asq[key] = (z, fr); squares.append((z, fr))
        assert len(Asq) == 14 and set(Asq) == {f"{k}{l}" for k in range(4) for l in range(4)} - {"11", "22"}
        for (z, fr) in squares:
            hx = halfwidth(fr, (Q(1), Q(0))); hy = halfwidth(fr, (Q(0), Q(1)))
            assert z[0] - hx >= 0 and z[0] + hx <= V and z[1] - hy >= 0 and z[1] + hy <= V, nm
        for i in range(len(squares)):
            for j in range(i + 1, len(squares)):
                assert interiors_disjoint(squares[i][0], squares[i][1], squares[j][0], squares[j][1]), (nm, i, j)
        types = []
        for (z, fr, m, g, c, a) in Tsq:
            w = c + a; f = w - gam * (w * w - 1)
            lx = typing_label(z[0], f); ly = typing_label(z[1], f)
            cells = {f"0{x}0{y}" for x in lx for y in ly}
            types.append(sorted((cc, g) for cc in cells))
        # declared cells are among the valid ones
        for t, cdecl, g in zip(types, P["cells"], P["signs"]):
            assert (cdecl, g) in t, (nm, t, cdecl)
        # no valid type choice is a closed single, and no valid pair is a closed pair type
        for t in types:
            for ty in t:
                assert ty not in closed_single, (nm, ty)
        for t0 in types[0]:
            for t1 in types[1]:
                assert tuple(sorted([t0, t1], key=lambda x: (CELLS.index(x[0]), -x[1]))) not in closed_pair, (nm, t0, t1)
        ms2 = min(max(s2_options(c, a, g, z, Asq[k][0]).values()) for (z, fr, m, g, c, a) in Tsq for k in Asq)
        keys = sorted(Asq)
        ms1 = min(s1_value(Asq[keys[i]][0], Asq[keys[j]][0]) for i in range(14) for j in range(i + 1, 14))
        assert ms2 >= 0 and ms1 >= 0
        rep[nm] = {"sha256": hashlib.sha256(raw).hexdigest()[:16], "types": [[list(x) for x in t] for t in types],
                   "S2_min_best_slack": float(ms2), "S1_min_slack": float(ms1)}
        print(f"pack16 {nm:22s} T types {types}  S2 min {float(ms2):.3e}  S1 min {float(ms1):.3e}  actual 16-square: OK")
    return rep


def main():
    e1 = e1_checks()
    print("E1 legacy tilts > 1/64:", e1["E1_legacy_tilts_gt_1_64"], "; B's exact E1 at V:", e1["E1_at_V_tilts_gt_1_64"],
          "; S2/S1 on E1 at V min slack %.3e / %.3e" % (e1["E1_at_V_S2_min_best_slack"], e1["E1_at_V_S1_min_slack"]))
    p16 = pack16_checks()
    json.dump({"E1": e1, "pack16": p16}, open(os.path.join(HERE, "out", "sa_controls.json"), "w"), indent=1)
    print("SA CONTROLS PASS")


if __name__ == "__main__":
    main()
