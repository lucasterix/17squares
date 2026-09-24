"""sk_controls.py -- controls for my kernel extension (exact Fractions; floats only in printed summaries).

 A. Negative controls: tampered SI20 records / headers must NOT pass my kernel.
 B. Exact contact tests of MY S1 / S2 rows (sk_strong.py code path): two squares with rational frames put in
    exact contact along a random rational direction; some option of the disjunction must hold (rhs >= 0 at the
    configuration).  Mutants (too strong rows) must be DETECTED by some configuration.
 C. E1 (rule 7): E1 (60-digit data read as exact rationals) and Team B's exact rational E1 at V have at least
    four certified tilts > 1/64, so they lie outside C14 (exactly three); S1 / S2 rows of my code hold on the
    actual exact packing at V (positive control on an actual packing).
Usage: python3 sk_controls.py [NTEST]   -> SK_CONTROLS PASS / FAIL, summary in out/controls.json
"""
import copy
import gzip
import json
import os
import random
import subprocess
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sk_strong as SK      # noqa: E402
import sk_verify as SV      # noqa: E402

KC, X = SK.KC, SK.X
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"


def load(jb):
    base = os.path.join(SV.PROD, jb)
    hdr = json.load(open(base + ".header.json"))
    with gzip.open(base + ".jsonl.gz", "rt") as fh:
        recs = [json.loads(l) for l in fh]
    return hdr, recs


def run_one(hdr, rec):
    try:
        holes, cells, signs, strong, N = SV.check_header(hdr)
        if "rk" in rec or "rkclip" in rec:
            raise KC.Unsupported("rank-cut record")
        SK.need(set(rec.keys()) == {"box", "tree"}, "record keys")
        SK.check_record(holes, cells, signs, rec["box"], strong, rec["tree"])
        return "PASS"
    except KC.Unsupported:
        return "UNSUPPORTED"
    except (AssertionError, KeyError, ValueError, TypeError, ZeroDivisionError):
        return "FAIL"


def leaves(t, path=()):
    if "f" in t or "e" in t:
        yield t, path
        return
    if "z" in t:
        for s in ("lo", "hi"):
            yield from leaves(t[s], path + (s,))
        return
    for o, sub in t["c"].items():
        yield from leaves(sub, path + (o,))


def first_branch(t, prefix):
    if "b" in t and t["b"].startswith(prefix):
        return t
    kids = [t["lo"], t["hi"]] if "z" in t else (list(t["c"].values()) if "b" in t else [])
    for k in kids:
        r = first_branch(k, prefix)
        if r is not None:
            return r
    return None


def neg_controls():
    out = {}
    h0, r0 = load("certs_tile/S_0102_p")
    uses_ta = [q for q, r in enumerate(r0) if first_branch(r["tree"], "ta:") is not None]
    q = uses_ta[len(uses_ta) // 2]
    assert run_one(h0, r0[q]) == "PASS"
    # NC1 ta removed from strong
    h = copy.deepcopy(h0)
    h["strong"] = [s for s in h["strong"] if s != "ta"]
    out["NC1_ta_removed_from_strong"] = run_one(h, r0[q])
    # NC2 a ta option deleted
    r = copy.deepcopy(r0[q])
    br = first_branch(r["tree"], "ta:")
    del br["c"][sorted(br["c"])[0]]
    out["NC2_ta_option_deleted"] = run_one(h0, r)
    # NC4 record moved to cell 0101
    h = copy.deepcopy(h0)
    h["cells"] = ["0101"]
    out["NC4_moved_to_cell_0101"] = run_one(h, r0[q])
    # NC6 S_0102_p without wl: count failing records
    h = copy.deepcopy(h0)
    h["strong"] = [s for s in h["strong"] if s != "wl"]
    nf = sum(1 for r in r0 if run_one(h, r) != "PASS")
    out["NC6_S0102p_without_wl_rejected_records"] = f"{nf}/{len(r0)}"
    # NC5 D image read under the source header
    hd, rd = load("certs_derived/S_0102_p__D")
    nf = sum(1 for r in rd[:12] if run_one(h0, r) != "PASS")
    out["NC5_D_image_under_source_header_rejected"] = f"{nf}/12"
    # NC3 multiplier / 1000 in a multi-row leaf (first such leaf where it breaks; count tried)
    hp, rp = load("certs_tile/H1H1_pm")
    tried = 0
    res = "PASS"
    where = None
    for qq, rec in enumerate(rp):
        for t, path in leaves(rec["tree"]):
            if "f" in t and len(t["f"]) >= 2:
                tried += 1
                r = copy.deepcopy(rec)
                node = r["tree"]
                for s in path:
                    node = node[s] if s in ("lo", "hi") else node["c"][s]
                k = max(range(len(node["f"])), key=lambda u: Fr(node["f"][u][1]))
                node["f"][k][1] = str(Fr(node["f"][k][1]) / 1000)
                res = run_one(hp, r)
                where = qq
                if res != "PASS" or tried >= 20:
                    break
        if tried:
            break
    out["NC3_multiplier_div_1000"] = f"{res} (record {where}, multi-row leaves tried: {tried})"
    # NC8 off-path row added to a leaf
    r = copy.deepcopy(rp[0])
    for t, path in leaves(r["tree"]):
        if "f" in t:
            t["f"].append(["tc:0:00:xr", "1/1000000"])
            break
    out["NC8_off_path_row"] = run_one(hp, r)
    # NC10 pm records read as (+,+)
    h = copy.deepcopy(hp)
    h["signs"] = [1, 1]
    nf = sum(1 for r in rp[:30] if run_one(h, r) != "PASS")
    out["NC10_pm_records_read_as_pp_rejected"] = f"{nf}/30"
    # NC7 tilt box widened (width doubled in coordinate 0) near 45 degrees
    ht, rt = load("certs_tile/H1H1_pm_tb")
    nf = 0
    for r in rt[:8]:
        r = copy.deepcopy(r)
        a, b = Fr(r["box"][0][0]), Fr(r["box"][0][1])
        r["box"][0][1] = str(min(b + (b - a), Fr(99, 100)))
        nf += run_one(ht, r) != "PASS"
    out["NC7_box_widened_rejected"] = f"{nf}/8"
    # NC9 devices outside this kernel
    r = {"box": r0[q]["box"], "rk": "H16R3-pair-rank-cut-v1"}
    out["NC9a_rk_record"] = run_one(h0, r)
    r = copy.deepcopy(r0[q])
    br = first_branch(r["tree"], "ta:")
    br["b"] = "ad:12:21"
    out["NC9b_ad_disjunction"] = run_one(h0, r)
    h = copy.deepcopy(h0)
    h["rank_cut"] = {"tag": "x"}
    out["NC9c_rank_cut_header"] = run_one(h, r0[q])
    # NC11 other hole set in the header
    h = copy.deepcopy(h0)
    h["holes"] = [[1, 2], [2, 1]]
    out["NC11_other_hole_set"] = run_one(h, r0[q])
    ok = (out["NC1_ta_removed_from_strong"] != "PASS" and out["NC2_ta_option_deleted"] != "PASS"
          and out["NC4_moved_to_cell_0101"] != "PASS" and not out["NC6_S0102p_without_wl_rejected_records"].startswith("0/")
          and not out["NC5_D_image_under_source_header_rejected"].startswith("0/")
          and not out["NC3_multiplier_div_1000"].startswith("PASS") and out["NC8_off_path_row"] != "PASS"
          and not out["NC10_pm_records_read_as_pp_rejected"].startswith("0/")
          and not out["NC7_box_widened_rejected"].startswith("0/")
          and out["NC9a_rk_record"] == "UNSUPPORTED" and out["NC9b_ad_disjunction"] == "UNSUPPORTED"
          and out["NC9c_rank_cut_header"] == "UNSUPPORTED" and out["NC11_other_hole_set"] == "FAIL")
    return ok, out


# ------------------------------------------------------------------ B. exact contact tests of my rows
def frame_from_m(m):
    """rational frame of the rotation 2 atan(m): (cos, sin)."""
    return ((1 - m * m) / (1 + m * m), 2 * m / (1 + m * m))


def contact_lambda(fa, fb, d):
    """two unit squares, frames fa=(u_a, v_a), fb, same centre; smallest lam with disjoint interiors after
    translating b by lam*d (exact, SAT over the four edge normals)."""
    best = None
    for own, oth in ((fa, fb), (fb, fa)):
        for n in own:
            nd = n[0] * d[0] + n[1] * d[1]
            if nd == 0:
                continue
            h = Fr(1, 2) + (abs(n[0] * oth[0][0] + n[1] * oth[0][1]) + abs(n[0] * oth[1][0] + n[1] * oth[1][1])) / 2
            lam = h / abs(nd)
            best = lam if best is None or lam < best else best
    return best


def frame(c, s):
    return ((c, s), (-s, c))


def eval_opts(inst, dname, point):
    """set the instance centre to `point` (list of exact values for all variables) and return the best rhs
    over the options of dname (the row holds at the point iff rhs >= 0, since delta = 0)."""
    inst.zeta = list(point)
    inst.hw = [Fr(0)] * len(point)
    inst.cache = {}
    best = None
    for o, rows in inst.options(dname).items():
        v = min(inst.row(r)[1] for r in rows)
        best = v if best is None or v > best else best
    return best


class MutTA(SK.SKInst):
    """mutant: S2 without the eps correction (W = w_lo): too strong."""
    def s2_K(self, i):
        return (1 + self.T[i].w[0]) / 2


class MutAA(SK.SKInst):
    """mutant: S1 with right-hand side 1 + 1/2000: too strong."""
    def _row(self, name):
        coef, rhs = SK.SKInst._row(self, name)
        if name.startswith("aa:"):
            rhs -= Fr(1, 2000)
        return coef, rhs


def contact_tests(ntest, seed=20260924):
    rnd = random.Random(seed)
    holes = [[1, 1], [2, 2]]
    st = SK.struct_for(holes, True)
    keys = sorted(st.cores)
    res = {"S1_tests": 0, "S1_min_best_rhs": None, "S2_tests": 0, "S2_min_best_rhs": None,
           "mutant_aa_detections": 0, "mutant_ta_detections": 0, "fail": 0}
    for it in range(ntest):
        d = (Fr(rnd.randint(-1000, 1000)), Fr(rnd.randint(-1000, 1000)))
        if it % 2 == 1:                       # near-axis direction: makes S1 tight (face contact)
            e = (Fr(rnd.choice([-1000, 1000])), Fr(rnd.randint(-30, 30)))
            d = e if rnd.random() < 0.5 else (e[1], e[0])
        if d == (0, 0):
            continue
        # ---- S1: two A squares, |tau| <= 1/64 via m_tau in [-1/128, 1/128]
        ma = Fr(rnd.randint(-1000, 1000), 128000)
        mb = Fr(rnd.randint(-1000, 1000), 128000)
        fa, fb = frame(*frame_from_m(ma)), frame(*frame_from_m(mb))
        lam = contact_lambda(fa, fb, d)
        for cls in (SK.SKInst, MutAA):
            inst = cls(st, [SK.parse_cell("0102")], [(Fr(1, 8), Fr(1, 8))], [1], ["aa", "ta", "wl"])
            a_, b_ = rnd.sample(keys, 2)
            pt = [Fr(0)] * inst.nvar
            ca, cb = inst.cv[a_], inst.cv[b_]
            pt[ca], pt[ca + 1] = Fr(2), Fr(2)
            pt[cb], pt[cb + 1] = Fr(2) + lam * d[0], Fr(2) + lam * d[1]
            best = eval_opts(inst, f"aa:{a_}:{b_}", pt)
            if cls is SK.SKInst:
                res["S1_tests"] += 1
                res["S1_min_best_rhs"] = best if res["S1_min_best_rhs"] is None else min(res["S1_min_best_rhs"], best)
                if best < 0:
                    res["fail"] += 1
            elif best < 0:
                res["mutant_aa_detections"] += 1
        # ---- S2: T square m in [1/128, 41422/100000] (ends 1/4 of the time), sign, A square |tau| <= 1/64
        r_ = rnd.random()
        if r_ < 0.125:
            m = Fr(1, 128)
        elif r_ < 0.25:
            m = Fr(41422, 100000)
        else:
            m = Fr(rnd.randint(1, 1000), 1000) * (Fr(41422, 100000) - Fr(1, 128)) + Fr(1, 128)
        sg = rnd.choice([1, -1])
        c, a = frame_from_m(m)
        fT = ((c, sg * a), (-sg * a, c))
        mt = Fr(rnd.randint(-1000, 1000), 128000)
        fA = frame(*frame_from_m(mt))
        lam = contact_lambda(fT, fA, d)
        for cls in (SK.SKInst, MutTA):
            inst = cls(st, [SK.parse_cell("0102")], [(m, m)], [sg], ["aa", "ta", "wl"])
            k_ = rnd.choice(keys)
            pt = [Fr(0)] * inst.nvar
            pt[0], pt[1] = Fr(2), Fr(2)
            ck = inst.cv[k_]
            pt[ck], pt[ck + 1] = Fr(2) + lam * d[0], Fr(2) + lam * d[1]
            best = eval_opts(inst, f"ta:0:{k_}", pt)
            if cls is SK.SKInst:
                res["S2_tests"] += 1
                res["S2_min_best_rhs"] = best if res["S2_min_best_rhs"] is None else min(res["S2_min_best_rhs"], best)
                if best < 0:
                    res["fail"] += 1
            elif best < 0:
                res["mutant_ta_detections"] += 1
    ok = res["fail"] == 0 and res["mutant_aa_detections"] > 0 and res["mutant_ta_detections"] > 0
    res["S1_min_best_rhs"] = float(res["S1_min_best_rhs"])
    res["S2_min_best_rhs"] = float(res["S2_min_best_rhs"])
    return ok, res


# ------------------------------------------------------------------ C. E1
def reduced(c, s):
    """frame vector u of the square with u_x > 0, |u_y| <= u_x; returns (cos t, sigma, sin t)."""
    for u in ((c, s), (-s, c), (-c, -s), (s, -c)):
        if u[0] > 0 and abs(u[1]) <= u[0]:
            return u[0], (1 if u[1] >= 0 else -1), abs(u[1])
    raise AssertionError("no reduced frame")


SIN_LO = Fr(1, 64) - Fr(1, 6 * 64 ** 3)        # sin(1/64) >= x - x^3/6 : lower bound of sin(1/64)


def e1_control():
    res = {}
    ok = True
    d1 = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    big = sum(1 for q in d1["squares"] if reduced(Fr(q["cos"]), Fr(q["sin"]))[2] > Fr(1, 64))
    res["E1_60digit_certified_tilts_gt_1_64"] = big
    ok &= big >= 4
    raw = subprocess.run([GIT, "-C", ROOT, "show", "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                         capture_output=True, check=True).stdout
    d2 = json.loads(raw)
    sq = []
    for q in d2["squares"]:
        c, s = Fr(q["cos"]), Fr(q["sin"])
        assert c * c + s * s == 1
        cr, sg, sr = reduced(c, s)
        sq.append((Fr(q["x"]), Fr(q["y"]), cr, sg, sr))
    tilted = [q for q in sq if q[4] > Fr(1, 64)]
    near = [q for q in sq if q[4] <= SIN_LO]          # tilt <= 1/64 certified (sin t <= sin(1/64) lower bound)
    res["E1_at_V_certified_tilts_gt_1_64"] = len(tilted)
    res["E1_at_V_certified_near_axis"] = len(near)
    ok &= len(tilted) >= 4 and len(tilted) + len(near) == 17
    # my S1 rows on every near-axis pair and my S2 rows on every (tilted, near-axis) pair of the actual packing
    st = SK.struct_for([[1, 1], [2, 2]], True)
    keys = sorted(st.cores)
    worst1, worst2 = None, None
    for i1 in range(len(near)):
        for i2 in range(i1 + 1, len(near)):
            inst = SK.SKInst(st, [SK.parse_cell("0102")], [(Fr(1, 8), Fr(1, 8))], [1], ["aa", "ta", "wl"])
            pt = [Fr(0)] * inst.nvar
            ca, cb = inst.cv[keys[0]], inst.cv[keys[1]]
            pt[ca], pt[ca + 1] = near[i1][0], near[i1][1]
            pt[cb], pt[cb + 1] = near[i2][0], near[i2][1]
            b = eval_opts(inst, f"aa:{keys[0]}:{keys[1]}", pt)
            worst1 = b if worst1 is None else min(worst1, b)
    for T in tilted:
        m = T[4] / (1 + T[2])                          # tan(t/2) = sin t / (1 + cos t)
        for A in near:
            inst = SK.SKInst(st, [SK.parse_cell("0102")], [(m, m)], [T[3]], ["aa", "ta", "wl"])
            pt = [Fr(0)] * inst.nvar
            pt[0], pt[1] = T[0], T[1]
            ck = inst.cv[keys[0]]
            pt[ck], pt[ck + 1] = A[0], A[1]
            b = eval_opts(inst, f"ta:0:{keys[0]}", pt)
            worst2 = b if worst2 is None else min(worst2, b)
    res["E1_at_V_S1_min_best_rhs"] = float(worst1)
    res["E1_at_V_S2_min_best_rhs"] = float(worst2)
    ok &= worst1 >= 0 and worst2 >= 0
    res["note"] = ("E1 has >= 4 tilts > 1/64, so it is not in C14 (exactly three); no SI20 statement concerns it. "
                   "The S1/S2 rows of my code hold on the actual exact packing at V.")
    return ok, res


def main():
    ntest = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    allok = True
    summary = {}
    for name, fn in (("A_negative_controls", neg_controls), ("B_contact_tests", lambda: contact_tests(ntest)),
                     ("C_E1", e1_control)):
        ok, res = fn()
        summary[name] = {"ok": ok, **res}
        print(name, "OK" if ok else "NOT OK", json.dumps(res)[:900], flush=True)
        allok &= ok
    json.dump(summary, open(os.path.join(HERE, "out", "controls.json"), "w"), indent=1)
    print("SK_CONTROLS PASS" if allok else "SK_CONTROLS FAIL")


if __name__ == "__main__":
    main()
