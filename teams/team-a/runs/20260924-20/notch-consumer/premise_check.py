#!/usr/bin/env python3
"""premise_check.py -- Team A run 20260924-20, worker notch-consumer (A-20260924-017 item 5).

Exact (fractions.Fraction / int) PREMISE audit for ONE NOTCH application on the existing consumer
si12 (0102,0102;-,-), tilt box I_7 x I_8, all centres in the typing boxes Z(I_7) x Z(I_8).

Replay, from the worktree root (Python 3.14 standard library only; never run with -O):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260924-20/notch-consumer/premise_check.py
Expected first stdout line:  PASS notch-consumer premise checks
It writes premise_check_output.json next to this file.  One process, well under a second of arithmetic
(plus a few read-only `git show` calls).

MASTER GUARD (A25/A26, appended to BRIEF.md): NO NOTCH criterion -- display (1), (2), (3), the distance M, or
any orientation test -- is evaluated here on any XR body, anchor, S1J core, witness or control.  The XR side
lengths are CITED from the master's XR_DIMENSIONS.json (e59d37e); only its sha256 against the master MANIFEST is
verified.  They are NOT recomputed.  What is computed: the rectangle-PREMISE structure (common transverse
projections, anchor containment, along-band windows and gap sums), the centre-domain widths of the typing
boxes, the wall facts, and the tilt count of E1 (proved angular test, not the |m|<=1/127 implication).
All assertions are exact; floats appear only in the human-readable 'approx' fields of the JSON output.
"""
import hashlib
import json
import os
import subprocess
import sys
from fractions import Fraction as Fr

if sys.flags.optimize:
    raise SystemExit("refusing to run with -O: the certificate is assertion based")

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
PIN_STATUS = "ea72fa9"          # registry status source (HEAD line of the run)
PIN_A25 = "e59d37e"             # master raw-XR size guard (A25)
PIN_A26 = "7779d0f"             # master S1J admission (A26), information only
PIN_CONSUMER = "94723286"       # consumer-v2 producer commit

OUT = {"script": "premise_check.py", "guard": "no NOTCH criterion evaluated on any XR body or control"}


def gshow(commit, path):
    r = subprocess.run([GIT, "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True, check=True)
    return r.stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fr(x):
    return Fr(x)


def approx(q):
    return float(q)


# ---------------------------------------------------------------------------------------------------------
# P0. Provenance and dependency status (status ONLY from control/claims.json at ea72fa9)
# ---------------------------------------------------------------------------------------------------------
claims = json.loads(gshow(PIN_STATUS, "control/claims.json"))["claims"]
status = {c["id"]: c["status"] for c in claims}
need = ["NOTCH", "C14-FOUND", "ATC", "ATCBOX77", "EXT461", "E1", "WALL-ADAPTIVE-CORE", "G", "OPT"]
OUT["status_at_ea72fa9"] = {k: status[k] for k in need}
assert status["NOTCH"] == "master-proof-audit-pending"
assert status["C14-FOUND"] == "accepted-master-audited"
assert status["ATC"] == "accepted-master-audited"
assert status["ATCBOX77"] == "accepted-master-audited"
assert status["EXT461"] == "accepted-master-audited"
assert status["E1"] == "inherited-exact"
unreg = [i for i in status if ("XR" in i or "S1J" in i or "NOTCH-CORNER" in i or "INNERWIT" in i or i.endswith("-TE"))]
assert unreg == [], unreg          # XR, TE, INNERWIT78, S1J-*, NOTCH-CORNER are NOT registered at ea72fa9
OUT["unregistered_at_ea72fa9"] = ["TEAM-A-R16-XR", "TEAM-A-R16-TE", "TEAM-A-R16-INNERWIT78", "S1J-78", "S1J-WIT78",
                                  "TEAM-A-R20-NOTCH-CORNER (S1,S2)"]
later = {c["id"]: c["status"] for c in json.loads(gshow(PIN_A26, "control/claims.json"))["claims"]}
OUT["information_only_at_7779d0f"] = {k: later.get(k) for k in ("S1J-78", "S1J-WIT78", "NOTCH")}

man = json.loads(gshow(PIN_A25, "research/master/centre-stars-followup-20260924/MANIFEST.json"))
man = {f["path"]: f["sha256"] for f in man["files"]}
xr_bytes = gshow(PIN_A25, "research/master/centre-stars-followup-20260924/XR_DIMENSIONS.json")
p_xr = "research/master/centre-stars-followup-20260924/XR_DIMENSIONS.json"
assert sha(xr_bytes) == man[p_xr]
XRD = json.loads(xr_bytes)
assert XRD["source_commit"].startswith(PIN_CONSUMER)
OUT["xr_dimensions"] = {"commit": PIN_A25, "sha256": sha(xr_bytes), "rows": len(XRD["rows"]),
                        "maximum_side_CITED_not_recomputed": XRD["maximum_side"]}
assert len(XRD["rows"]) == 28

local = {}
for rel in ("../notch-audit/claim.json", "../notch-audit/AUDIT_RESULT.json", "../notch-audit/REPORT.txt",
            "BRIEF.md"):
    with open(os.path.join(HERE, rel), "rb") as fh:
        local[rel] = sha(fh.read())
for rel in ("teams/team-a/runs/20260924-18/consumer-design-v2/REPORT.txt",
            "teams/team-a/runs/20260924-16/consumer-design/REPORT.txt"):
    b = gshow(PIN_CONSUMER, rel)
    with open(os.path.join(ROOT, rel), "rb") as fh:
        assert sha(fh.read()) == sha(b), rel          # local copy equals the pinned producer commit
    local[rel + "@" + PIN_CONSUMER] = sha(b)
proof_path = "research/master/atcbox77-admission-20260924/inputs/atc-pilot/PROOF.txt"
proof = gshow(PIN_STATUS, proof_path).decode()
assert "EX = 172481/64000" in proof and "EY = 147339/40000" in proof and "Lemma TY" in proof
local[proof_path + "@" + PIN_STATUS] = sha(proof.encode())
OUT["input_sha256"] = local

# ---------------------------------------------------------------------------------------------------------
# P1. Consumer constants (C14-FOUND / ATC conventions; typing constants from the admitted ATCBOX77 PROOF.txt)
# ---------------------------------------------------------------------------------------------------------
V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
GAM = V - 4
EX = Fr(172481, 64000)
EY = Fr(147339, 40000)
HALF = Fr(1, 2)
assert D == Fr(3693, 5000) and GAM == Fr(1689, 2500)
LOWER = Fr(461300, 99853)             # EXT461: every admissible packing has L > LOWER
assert LOWER > 1


def G(k):                              # anchor interval (common to every Fix core range of index k)
    return (k * S + D, (k + 1) * S)


# ---------------------------------------------------------------------------------------------------------
# P2. Author-size premise (widths/heights >= 1/sqrt2) for the NON-XR forced bodies of the consumer
#     (XR itself: CITED, master A25, 811/2500; not recomputed)
# ---------------------------------------------------------------------------------------------------------
anchor_side = S - D                    # G_k x G_l: contained in every Fix core, hence forced
hstar_side = 1 - D                     # H*: contains every set forced by one token's Fix poses (run-16 IB1)
assert anchor_side == Fr(4913, 20000) and hstar_side == Fr(1307, 5000)
assert 2 * anchor_side ** 2 < 1 and 2 * hstar_side ** 2 < 1
thr = S - Fr(3, 4)                     # centre-box width giving a forced core of side >= 3/4
assert thr == Fr(937, 4000) and D > thr
OUT["size_premise"] = {
    "anchor_side": str(anchor_side), "anchor_side_sq_times_2_lt_1": True,
    "Hstar_side": str(hstar_side), "Hstar_side_sq_times_2_lt_1": True,
    "XR_max_side_CITED_master_A25": XRD["maximum_side"],
    "contraction_threshold_width": str(thr), "Fix_centre_width_d": str(D),
    "d_over_threshold_approx": approx(D / thr)}

# ---------------------------------------------------------------------------------------------------------
# P3. XR rectangle-premise STRUCTURE (data: the master's exact rows; not sizes)
# ---------------------------------------------------------------------------------------------------------
rows = []
for r in XRD["rows"]:
    (x0, x1), (y0, y1) = [(fr(a), fr(b)) for (a, b) in r["box"]]
    assert x0 < x1 and y0 < y1
    rows.append({"tok": tuple(r["token"]), "axis": r["axis"], "x": (x0, x1), "y": (y0, y1)})
H_SI12 = {(0, 1), (1, 2)}
TOK = [(k, l) for k in range(4) for l in range(4) if (k, l) not in H_SI12]
assert sorted(set(r["tok"] for r in rows)) == sorted(TOK)

# (a) common transverse projection per band: EXACTLY the anchor interval (so common-edge truncation keeps the
#     full width); (b) anchors G_k x G_l lie in both rectangles of their owner.
for r in rows:
    k, l = r["tok"]
    if r["axis"] == "v":
        assert r["x"] == G(k)
        assert r["y"][0] <= G(l)[0] and G(l)[1] <= r["y"][1]
    else:
        assert r["axis"] == "h"
        assert r["y"] == G(l)
        assert r["x"][0] <= G(k)[0] and G(k)[1] <= r["x"][1]


def windows(along):
    """Closed windows between consecutive rectangles along one band, including floor 0 and ceiling V."""
    along = sorted(along)
    for (a0, a1), (b0, b1) in zip(along, along[1:]):
        assert a1 <= b0                                  # disjoint interiors, ordered
    pts = [Fr(0)] + [c for iv in along for c in iv] + [V]
    return [(pts[2 * i], pts[2 * i + 1]) for i in range(len(along) + 1)]


bands = []
for axis in ("v", "h"):
    for b in range(4):
        mem = [r for r in rows if r["axis"] == axis and r["tok"][0 if axis == "v" else 1] == b]
        along = [r["y"] if axis == "v" else r["x"] for r in mem]
        W = windows(along)
        assert all(w0 <= w1 for (w0, w1) in W)
        gsum = sum(w1 - w0 for (w0, w1) in W)
        assert gsum > 0 and gsum * gsum > Fr(3, 4)      # G >= sqrt3/2: aggregation premise FAILS
        short = [(w0, w1) for (w0, w1) in W if w1 - w0 < 1]
        longw = [(w0, w1) for (w0, w1) in W if w1 - w0 >= 1]
        bands.append({"axis": axis, "band": b, "edge": [str(e) for e in G(b)], "n_rect": len(mem),
                      "windows": [[str(w0), str(w1), str(w1 - w0)] for (w0, w1) in W],
                      "n_windows_lt_1": len(short), "long_windows": [[str(a), str(c)] for (a, c) in longw],
                      "G": str(gsum), "G_approx": approx(gsum)})
n_short = sum(b["n_windows_lt_1"] for b in bands)
n_long = sum(len(b["long_windows"]) for b in bands)
assert n_short == 32 and n_long == 4
for b in bands:
    for (a, c) in b["long_windows"]:
        assert fr(c) - fr(a) == 1 + GAM                 # the four hole windows, length 1 + gamma = 1.6756
OUT["xr_structure"] = {"bands": bands, "windows_lt_1": n_short, "hole_windows_ge_1": n_long,
                       "geometric_S1_notch_instances": 2 * n_short,
                       "G_min": str(min(fr(b["G"]) for b in bands))}

# ---------------------------------------------------------------------------------------------------------
# P4. Container walls
# ---------------------------------------------------------------------------------------------------------
# (i) a unit square inside x >= 0 has centre abscissa >= (|c|+|s|)/2 >= 1/2, because (|c|+|s|)^2 = 1+2|cs| >= 1;
#     so a notch whose common edge X <= 0 lies on/behind a wall violates 0 < d < 1/2 (analytic; nothing to run).
# (ii) two parallel walls are L > 461300/99853 > 1 apart: violates a + b < 1 (checked above: LOWER > 1).
OUT["walls"] = {"wall_edge_notch": "vacuous: centre depth >= 1/2 contradicts d < 1/2",
                "parallel_walls_gap_gt": str(LOWER), "wall_plus_XR": "reduces to the XR member"}

# ---------------------------------------------------------------------------------------------------------
# P5. Centre-position premise on the NAMED domain: typing boxes Z(I_7), Z(I_8) (Lemma TY, admitted ATCBOX77)
# ---------------------------------------------------------------------------------------------------------
M0 = Fr(497689, 1280000)


def I(j):
    lo = M0 - Fr(1, 32) + Fr(j, 256)
    return (lo, lo + Fr(1, 256))


def fval(m):
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    w = c + a
    return w - GAM * (w * w - 1)


Z = {}
for j in (7, 8):
    lo, hi = I(j)
    assert (hi + 1) ** 2 < 2                           # m_hi < sqrt2 - 1: w increasing, f decreasing (GAM > 1/2)
    fl = fval(hi)
    zx = (S + fl / 2, EX - fl / 2)
    zy = (2 * S + fl / 2, EY - fl / 2)
    assert zx[1] - zx[0] > HALF and zy[1] - zy[0] > HALF   # no single half-unit strip contains Z(I_j)
    Z[j] = (zx, zy)
OUT["typing_boxes"] = {str(j): {"x": [str(a) for a in Z[j][0]], "y": [str(a) for a in Z[j][1]],
                                "width_approx": [approx(Z[j][0][1] - Z[j][0][0]), approx(Z[j][1][1] - Z[j][1][0])]}
                       for j in Z}

# Sub-boxes of Z(I_j) on which the S1 centre premise (0 < d < 1/2, height in a window of length < 1) holds.
# Strip ends: open at the edge X and at X +- 1/2; closed at the window ends.
sub = []
for b in bands:
    e0, e1 = G(b["band"])
    for (w0, w1, wl) in b["windows"]:
        w0, w1 = fr(w0), fr(w1)
        if w1 - w0 >= 1:
            continue
        for side, (s0, s1) in (("+", (e1, e1 + HALF)), ("-", (e0 - HALF, e0))):
            for j in (7, 8):
                zx, zy = Z[j]
                across, along_z = (zx, zy) if b["axis"] == "v" else (zy, zx)
                a0, a1 = max(s0, across[0]), min(s1, across[1])
                c0, c1 = max(w0, along_z[0]), min(w1, along_z[1])
                if a0 < a1 and c0 <= c1:
                    sub.append({"T": j, "axis": b["axis"], "band": b["band"], "side": side,
                                "window": [str(w0), str(w1)], "across": [str(a0), str(a1)],
                                "along": [str(c0), str(c1)]})
OUT["centre_premise_subboxes"] = {"count": len(sub), "items": sub}
assert len(sub) > 0

# ---------------------------------------------------------------------------------------------------------
# P6. E1 outside C14 (proved angular test).  Unsigned tilt t of a frame (c,s): tan t = min/max of |c|,|s|.
#     ratio <= 1/64  ==>  t <= tan t <= 1/64 (near-axis);
#     ratio >= 1/63  ==>  t > 1/64, since tan(1/64) <= (1/64)/(1 - (1/64)^2/2) < 1/63 (sin x <= x, cos x >= 1-x^2/2).
# ---------------------------------------------------------------------------------------------------------
x = Fr(1, 64)
assert x / (1 - x * x / 2) < Fr(1, 63)


def tilt_class(c, s):
    c, s = abs(c), abs(s)
    lo, hi = min(c, s), max(c, s)
    r = lo / hi
    if r <= Fr(1, 64):
        return "near"
    if r >= Fr(1, 63):
        return "tilted"
    raise AssertionError("undecided frame")


e1v = json.loads(gshow(PIN_STATUS, "research/master/spatial-structure-20260924/inputs/e1v.json"))
cls_v = [tilt_class(fr(q["cos"]), fr(q["sin"])) for q in e1v["squares"]]
with open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")) as fh:
    e1 = json.load(fh)
cls_1 = [tilt_class(fr(q["cos"]), fr(q["sin"])) for q in e1["squares"]]
assert len(cls_v) == len(cls_1) == 17
assert cls_v.count("tilted") == 7 and cls_1.count("tilted") == 7
OUT["E1"] = {"E1V_tilted": cls_v.count("tilted"), "E1_legacy_tilted": cls_1.count("tilted"),
             "near_axis": 10, "outside_C14": True}

# ---------------------------------------------------------------------------------------------------------
# P7. Controls INNERWIT78 and S1J-WIT78 (consumer-v2 data, exact).  Centre-POSITION premise only, plus plain
#     XR-row interior tests (exact SAT) at the notch positions found.  No NOTCH criterion is evaluated: by the
#     necessity direction of NOTCH (author or S1 form), a pose whose interior misses both notch rectangles
#     satisfies the notch inequality, so the row test decides what any notch inequality could do there.
# ---------------------------------------------------------------------------------------------------------
def frame(m, sign):
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return c, sign * a


def square_poly(cx, cy, c, sn):
    h = HALF
    return [(cx + c * p - sn * q, cy + sn * p + c * q) for (p, q) in ((h, h), (-h, h), (-h, -h), (h, -h))]


def rect_poly(rx, ry):
    return [(rx[0], ry[0]), (rx[1], ry[0]), (rx[1], ry[1]), (rx[0], ry[1])]


def interiors_disjoint(A, B):
    """Exact SAT for convex polygons with nonempty interior: interiors disjoint iff some edge normal of A or B
    weakly separates the two projections (boundary contact allowed)."""
    for P in (A, B):
        for i in range(len(P)):
            (x0, y0), (x1, y1) = P[i], P[(i + 1) % len(P)]
            nx, ny = y1 - y0, x0 - x1
            pa = [nx * x + ny * y for (x, y) in A]
            pb = [nx * x + ny * y for (x, y) in B]
            if max(pa) <= min(pb) or max(pb) <= min(pa):
                return True
    return False


RECT = {(r["tok"], r["axis"]): (r["x"], r["y"]) for r in rows}


def notch_positions(z):
    """All (axis, band, side, window) such that the centre z lies in the open half-unit strip beside the band
    edge and its along-band coordinate lies in a closed window; windows of length >= 1 are flagged."""
    res = []
    for b in bands:
        e0, e1 = G(b["band"])
        across, along = (z[0], z[1]) if b["axis"] == "v" else (z[1], z[0])
        for side, (s0, s1) in (("+", (e1, e1 + HALF)), ("-", (e0 - HALF, e0))):
            if not (s0 < across < s1):
                continue
            for (w0, w1, wl) in b["windows"]:
                if fr(w0) <= along <= fr(w1):
                    res.append({"axis": b["axis"], "band": b["band"], "side": side, "window": [w0, w1],
                                "short": fr(wl) < 1})
    return res


def bounding(axis, band, window):
    """The two XR rectangles (or a wall) bounding a window of a band."""
    w0, w1 = fr(window[0]), fr(window[1])
    out = []
    for (tok, ax), (rx, ry) in RECT.items():
        if ax != axis or tok[0 if axis == "v" else 1] != band:
            continue
        al = ry if axis == "v" else rx
        if al[1] == w0 or al[0] == w1:
            out.append((tok, ax))
    return sorted(out)


M0_7, M0_8 = I(7)[0], I(8)[0]
CTRL = {
    "INNERWIT78": [(Fr(388093, 1000000), (Fr(2143266, 10 ** 6), Fr(3105171, 10 ** 6))),
                   (Fr(502689, 1280000), (Fr(1408515, 10 ** 6), Fr(2392746, 10 ** 6)))],
    "S1J-WIT78": [(M0_7, (Fr(2324500, 10 ** 6), Fr(2344500, 10 ** 6))),
                  (M0_8, (Fr(1576533, 10 ** 6), Fr(3028953, 10 ** 6)))],
}
ctrl_out = {}
for name, pair in CTRL.items():
    ctrl_out[name] = []
    for i, (m, z) in enumerate(pair):
        c, sn = frame(m, -1)
        assert c * c + sn * sn == 1
        Tpoly = square_poly(z[0], z[1], c, sn)
        pos = notch_positions(z)
        items = []
        for p in pos:
            item = dict(p)
            item["short"] = bool(p["short"])
            if p["short"]:
                bnd = bounding(p["axis"], p["band"], p["window"])
                item["bounding_rects"] = [[list(t), a] for (t, a) in bnd]
                item["T_misses_both_rows"] = all(interiors_disjoint(Tpoly, rect_poly(*RECT[k])) for k in bnd)
            items.append(item)
        overl = sorted([list(k[0]), k[1]] for k in RECT if not interiors_disjoint(Tpoly, rect_poly(*RECT[k])))
        ctrl_out[name].append({"T": i, "m": str(m), "centre": [str(z[0]), str(z[1])], "positions": items,
                               "XR_rows_violated": overl})
# expected facts (exact): INNERWIT78 -- no short-window notch position for either T;
# S1J-WIT78 -- T0 has exactly two short-window positions and misses all four bounding rectangles; T1 none.
assert all(not p["short"] for t in ctrl_out["INNERWIT78"] for p in t["positions"])
t0 = ctrl_out["S1J-WIT78"][0]
sp = [p for p in t0["positions"] if p["short"]]
assert len(sp) == 2 and all(p["T_misses_both_rows"] for p in sp)
assert all(not p["short"] for p in ctrl_out["S1J-WIT78"][1]["positions"])
assert t0["XR_rows_violated"] == [[[1, 1], "v"]]
assert ctrl_out["S1J-WIT78"][1]["XR_rows_violated"] == [[[0, 2], "h"], [[0, 2], "v"]]
assert ctrl_out["INNERWIT78"][0]["XR_rows_violated"] == [[[2, 2], "h"], [[2, 2], "v"]]
assert ctrl_out["INNERWIT78"][1]["XR_rows_violated"] == [[[1, 1], "h"], [[1, 1], "v"]]
OUT["controls"] = ctrl_out

# ---------------------------------------------------------------------------------------------------------
print("PASS notch-consumer premise checks")
print(f"  status NOTCH@ea72fa9={status['NOTCH']}; XR/S1J/NOTCH-CORNER unregistered at ea72fa9")
print(f"  author size: anchor {anchor_side}, H* {hstar_side}, XR <= {XRD['maximum_side']} (cited A25): all < 1/sqrt2")
print(f"  XR common transverse projections exact; windows<1: {n_short}, hole windows: {n_long}; "
      f"min band gap sum G = {OUT['xr_structure']['G_min']} > sqrt3/2")
print(f"  Z(I_7), Z(I_8) widths > 1/2; S1 centre-premise sub-boxes: {len(sub)}")
print(f"  E1V/E1 tilted squares: 7/7 (outside C14); no NOTCH criterion evaluated (guard)")
print("  controls: INNERWIT78 no short-window notch position; S1J-WIT78 T0 two positions, misses all four "
      "bounding XR rows (violates only (1,1)v), T1 none")
with open(os.path.join(HERE, "premise_check_output.json"), "w") as fh:
    json.dump(OUT, fh, indent=1, sort_keys=True)
    fh.write("\n")
