"""rc_check.py -- resolver si20-closure-audit-f0 (Team A run 20260924-04).

Item: "Reconciliation with accepted C14-FOUND" (finding F1 of si20-closure-audit).
Question: is every foundation that the SI20 closure actually USES, other than Lemma S2 (ta rows),
inside the master-accepted C14-FOUND scope, and is C14X section 4 (F-domains) unused?

Independent code: imports nothing from the producer, the auditor or any other worker. Standard library
and fractions.Fraction only. Git is used read-only (git show, git ls-tree). Never run with python -O
(the script refuses).

Checks (all exact):
  C1  kernel identity: sha256 of the SI20 kernel o20_verify.py (working tree and immutable commit 431e83c)
      equals the master-reviewed frozen copy at f2ed548 (research/master/h16-c14-review-20260923/...).
  C2  file pinning: the git blob ids of the 34 job header/certificate files in the working tree equal
      the blobs recorded at 431e83c.
  C3  inventory of USED statements: every header and every record of the 34 jobs; row families in
      leaves and disjunction families in branches; pk parts; strong flags; no other fields.
  C4  enclosure-direction identities used for non-degenerate tilt boxes (C14X sec. 3, accepted):
      exact polynomial identities for the derivatives of c, a, w (in m) and f (in w).
  C5  whole-domain union (own coordinate-compression test): which single / pair types are covered on
      the FULL closed domain [1/128, 41422/100000]^N (so no F-domain of C14X sec. 4 is needed).
  C6  closure: every multiset of three of the 18 types contains a closed single or closed pair (C5 only).
  C7  negative control: E1 (Team B exact at V; legacy 60-digit data) has > 3 unsigned tilts > 1/64,
      hence lies outside the exactly-three class; nothing here can exclude it.
  C8  (information) is S2 load-bearing? the union of the records whose trees use no ta row/branch
      closes no single and no pair type, so S2 stays a genuine (candidate) dependency.
  C9  exact identities of the H1 -> H0 transfer by the reflection x -> V - x (an SI20-internal step).
  C10 the H0 instance of the accepted X14 typing lemma, by my own longest paths: X4, the components of
      [0,V] minus X4, the unique live component J and its two hole bands C_1, C_2 (both axes).
Prints 'RC CHECK PASS' at the end or raises.
"""
import gzip
import hashlib
import itertools
import json
import os
import subprocess
import sys
from fractions import Fraction as Q

if not __debug__:
    raise SystemExit("refusing to run under python -O")

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", ".."))
OBJ = "teams/team-a/runs/20260923-04/c14-orbit20-2"
MASTER_KERNEL = "research/master/h16-c14-review-20260923/inputs/c14/orbit20/o20_verify.py"
OUTDIR = os.path.dirname(os.path.abspath(__file__))

V = Q(11689, 2500)
s = Q(3937, 4000)
d = V - 4 * s
gam = V - 4
MMIN, MMAX = Q(1, 128), Q(41422, 100000)


def git_show(rev_path):
    return subprocess.run([GIT, "-C", ROOT, "show", rev_path], check=True, capture_output=True).stdout


def git_blob_ids(rev, path):
    out = subprocess.run([GIT, "-C", ROOT, "ls-tree", "-r", rev, path], check=True,
                         capture_output=True, text=True).stdout
    ids = {}
    for line in out.splitlines():
        meta, p = line.split("\t", 1)
        ids[p] = meta.split()[2]
    return ids


def blob_sha1(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


results = {}

# ---------------------------------------------------------------- C1 kernel identity
k_wt = open(os.path.join(ROOT, OBJ, "o20_verify.py"), "rb").read()
k_obj = git_show("431e83c:" + OBJ + "/o20_verify.py")
k_master = git_show("f2ed548:" + MASTER_KERNEL)
h = [hashlib.sha256(x).hexdigest() for x in (k_wt, k_obj, k_master)]
assert h[0] == h[1] == h[2], h
results["C1_kernel_sha256"] = h[0]
print("C1 kernel identity: working tree = 431e83c object = f2ed548 master-reviewed copy; sha256", h[0][:16])

# ---------------------------------------------------------------- job list
TILE = ["H1H1_pm", "H1H1_pm_ta", "H1H1_pm_tb", "H1H1_pp", "H1H1_pp_ta",
        "S_0102_p", "S_010B_m", "S_010B_p", "S_0B0B_p"]
DER = sorted(f[:-len(".header.json")] for f in os.listdir(os.path.join(ROOT, OBJ, "certs_derived"))
             if f.endswith(".header.json"))
assert len(DER) == 25
JOBS = [("certs_tile", j) for j in TILE] + [("certs_derived", j) for j in DER]
assert len(JOBS) == 34

# ---------------------------------------------------------------- C2 pinning against 431e83c
blobs = git_blob_ids("431e83c", OBJ + "/")
npin = 0
for sub, j in JOBS:
    for ext in (".header.json", ".jsonl.gz"):
        rel = f"{OBJ}/{sub}/{j}{ext}"
        data = open(os.path.join(ROOT, rel), "rb").read()
        assert blobs.get(rel) == blob_sha1(data), ("blob mismatch", rel)
        npin += 1
results["C2_pinned_files"] = npin
print("C2 pinning: %d job files equal their git blobs at 431e83c" % npin)

# ---------------------------------------------------------------- C3 inventory of used statements
LABELS = "12B"
CELLS = ["0" + a + "0" + b for a in LABELS for b in LABELS]
HDR_KEYS_OK = {"job", "si", "holes", "cells", "signs", "init", "depth", "sym01", "half", "seeds",
               "strong", "aa_pairs", "ta_cores", "derived_from"}   # the kernel reads only holes/cells/signs/strong
leaf_fam = {}
pk_parts = {}
branch_fam = {}
other = {"z": 0, "e": 0, "records": 0}
jobs_using_ta = set()
box_records = {}   # job -> (types tuple, sym01, list of boxes)
ta_rec = {}        # job -> per-record flag: the certificate tree uses a ta row or a ta branch
headers = {}
for sub, j in JOBS:
    hdr = json.load(open(os.path.join(ROOT, OBJ, sub, j + ".header.json")))
    unknown = set(hdr) - HDR_KEYS_OK
    assert not unknown, (j, unknown)
    assert "rank_cut" not in hdr and "s1_reduced" not in hdr
    assert hdr["si"] == 20
    holes = hdr["holes"]
    assert isinstance(holes, list) and len(holes) == 2
    assert all(type(x) is int for hh in holes for x in hh)
    assert sorted(map(tuple, holes)) == [(1, 1), (2, 2)], holes
    cells, signs = hdr["cells"], hdr["signs"]
    assert len(cells) == len(signs) in (1, 2)
    assert all(c in CELLS for c in cells) and all(g in (1, -1) for g in signs)
    assert set(hdr["strong"]) <= {"wl", "aa", "ta"}, hdr["strong"]
    headers[j] = hdr
    types = tuple(c + ("+" if g > 0 else "-") for c, g in zip(cells, signs))
    recs = []
    ta_flags = []
    with gzip.open(os.path.join(ROOT, OBJ, sub, j + ".jsonl.gz"), "rt") as fh:
        for line in fh:
            r = json.loads(line)
            assert set(r) == {"box", "tree"}
            box = [(Q(a), Q(b)) for a, b in r["box"]]
            assert len(box) == len(cells)
            for a, b in box:
                assert MMIN <= a <= b <= MMAX, (j, a, b)
            recs.append(box)
            other["records"] += 1
            uses_ta = False
            stack = [r["tree"]]
            while stack:
                t = stack.pop()
                if "e" in t:
                    other["e"] += 1
                elif "f" in t:
                    for name, y in t["f"]:
                        assert Q(y) > 0
                        p = name.split(":")
                        fam = p[0]
                        leaf_fam[fam] = leaf_fam.get(fam, 0) + 1
                        if fam == "pk":
                            part = p[4] if len(p) > 4 else p[3]
                            pk_parts[part] = pk_parts.get(part, 0) + 1
                        if fam == "ta":
                            jobs_using_ta.add(j)
                            uses_ta = True
                elif "z" in t:
                    other["z"] += 1
                    stack += [t["lo"], t["hi"]]
                else:
                    fam = t["b"].split(":")[0]
                    branch_fam[fam] = branch_fam.get(fam, 0) + 1
                    if fam == "ta":
                        jobs_using_ta.add(j)
                        uses_ta = True
                    stack += list(t["c"].values())
            ta_flags.append(uses_ta)
    box_records[j] = (types, bool(hdr.get("sym01", False)), recs)
    ta_rec[j] = ta_flags

assert set(leaf_fam) <= {"pk", "tt", "tc", "ch", "aa", "ta"}, leaf_fam
assert set(branch_fam) <= {"pk", "tt", "tc", "aa", "ta"}, branch_fam
assert set(pk_parts) <= {"np", "p", "lo", "hi", "lc", "hc"}, pk_parts
results["C3_records"] = other["records"]
results["C3_leaf_row_families"] = dict(sorted(leaf_fam.items()))
results["C3_pk_parts"] = dict(sorted(pk_parts.items()))
results["C3_branch_families"] = dict(sorted(branch_fam.items()))
results["C3_z_splits"] = other["z"]
results["C3_empty_leaves"] = other["e"]
results["C3_jobs_using_ta"] = len(jobs_using_ta)
results["C3_strong_flags"] = sorted({x for h_ in headers.values() for x in h_["strong"]})
print("C3 inventory: %d records; leaf rows %s; pk parts %s; branches %s; z-splits %d; empty leaves %d"
      % (other["records"], results["C3_leaf_row_families"], results["C3_pk_parts"],
         results["C3_branch_families"], other["z"], other["e"]))
print("   strong flags used:", results["C3_strong_flags"], "; jobs with ta rows or ta branches: %d of 34"
      % len(jobs_using_ta))


# ---------------------------------------------------------------- C4 enclosure identities
# polynomials as coefficient lists (index = degree), exact
def padd(p, q):
    n = max(len(p), len(q))
    return [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]


def pmul(p, q):
    r = [Q(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for k, b in enumerate(q):
            r[i + k] += a * b
    return r


def pneg(p):
    return [-a for a in p]


def pder(p):
    return [i * p[i] for i in range(1, len(p))] or [Q(0)]


def ptrim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


D = [Q(1), Q(0), Q(1)]                    # 1 + m^2
NC = [Q(1), Q(0), Q(-1)]                  # c = (1 - m^2)/D
NA = [Q(0), Q(2)]                         # a = 2m/D
NW = padd(NC, NA)                         # w = c + a


def quot_der_num(N):                      # numerator of (N/D)' = (N'D - N D')/D^2
    return ptrim(padd(pmul(pder(N), D), pneg(pmul(N, pder(D)))))


assert quot_der_num(NC) == [0, -4], quot_der_num(NC)             # c' = -4m/D^2 <= 0 on m >= 0
assert quot_der_num(NA) == [2, 0, -2], quot_der_num(NA)          # a' = 2(1-m^2)/D^2 >= 0 on [0,1]
assert quot_der_num(NW) == [2, -4, -2], quot_der_num(NW)         # w' = -2(m^2+2m-1)/D^2
assert MMAX < 1 and MMAX ** 2 + 2 * MMAX - 1 > 0                # domain inside [0,1]; sqrt2-1 < MMAX
# f(w) = w - gam (w^2 - 1): f'(w) = 1 - 2 gam w < 0 for w >= 1, since 2 gam > 1
assert 2 * gam > 1
results["C4"] = "c decreasing, a increasing on [0,1]; w' = -2(m^2+2m-1)/(1+m^2)^2 (unimodal, max at sqrt2-1); f' = 1-2 gam w < 0 on w >= 1"
print("C4 enclosure identities: exact polynomial identities verified (c', a', w', f')")


# ---------------------------------------------------------------- C5 whole-domain union
def covered_1d(boxes):
    pts = sorted({MMIN, MMAX} | {x for b in boxes for x in b[0] if MMIN <= x <= MMAX})
    for lo, hi in zip(pts, pts[1:]):
        mid = (lo + hi) / 2
        if not any(b[0][0] <= mid <= b[0][1] for b in boxes):
            return False
    return True


def covered_2d(boxes):
    xs = sorted({MMIN, MMAX} | {x for b in boxes for x in b[0] if MMIN <= x <= MMAX})
    ys = sorted({MMIN, MMAX} | {y for b in boxes for y in b[1] if MMIN <= y <= MMAX})
    xm = [(a + b) / 2 for a, b in zip(xs, xs[1:])]
    ym = [(a + b) / 2 for a, b in zip(ys, ys[1:])]
    cov = [[False] * len(ym) for _ in xm]
    for (x0, x1), (y0, y1) in boxes:
        for i, xv in enumerate(xm):
            if x0 <= xv <= x1:
                row = cov[i]
                for k, yv in enumerate(ym):
                    if not row[k] and y0 <= yv <= y1:
                        row[k] = True
    return all(all(r) for r in cov), len(xm) * len(ym)


# self-tests of the cover tests (they must detect gaps)
assert covered_1d([[(MMIN, Q(1, 5))], [(Q(1, 5), MMAX)]])
assert not covered_1d([[(MMIN, Q(1, 5))], [(Q(1, 5) + Q(1, 10 ** 30), MMAX)]])
assert not covered_1d([[(MMIN, MMAX - Q(1, 10 ** 40))]])
assert covered_2d([((MMIN, Q(1, 5)), (MMIN, MMAX)), ((Q(1, 5), MMAX), (MMIN, MMAX))])[0]
assert not covered_2d([((MMIN, Q(1, 5)), (MMIN, MMAX)), ((Q(1, 5), MMAX), (MMIN + Q(1, 10 ** 30), MMAX))])[0]

TYPES = [c + g for c in CELLS for g in "+-"]
assert len(TYPES) == 18
single_boxes = {t: [] for t in TYPES}
pair_boxes = {}
for j, (types, sym, recs) in box_records.items():
    if len(types) == 1:
        single_boxes[types[0]] += recs
        continue
    key = tuple(sorted(types))
    flip = types != key
    lst = pair_boxes.setdefault(key, [])
    for b in recs:
        bb = (b[1], b[0]) if flip else (b[0], b[1])
        lst.append(bb)
        if types[0] == types[1]:            # same type: the label exchange is a point of the same job
            lst.append((bb[1], bb[0]))
closed_single = sorted(t for t in TYPES if single_boxes[t] and covered_1d(single_boxes[t]))
closed_pair = []
cells_tot = 0
for key, lst in sorted(pair_boxes.items()):
    ok, ncell = covered_2d(lst)
    cells_tot += ncell
    if ok:
        closed_pair.append(key)
results["C5_closed_singles"] = closed_single
results["C5_closed_pairs"] = ["|".join(k) for k in closed_pair]
results["C5_pair_grid_cells"] = cells_tot
print("C5 whole-domain union: %d closed single types %s" % (len(closed_single), closed_single))
print("   %d closed pair types %s (%d elementary cells tested)" % (len(closed_pair), results["C5_closed_pairs"], cells_tot))
assert len(closed_single) == 14 and len(closed_pair) == 6

# ---------------------------------------------------------------- C6 closure
cs, cp = set(closed_single), set(closed_pair)
open_ms = []
nms = 0
for ms in itertools.combinations_with_replacement(TYPES, 3):
    nms += 1
    if any(t in cs for t in ms):
        continue
    if any(tuple(sorted(p)) in cp for p in itertools.combinations(ms, 2)):
        continue
    open_ms.append(ms)
assert nms == 1140
results["C6_multisets"] = nms
results["C6_open"] = len(open_ms)
print("C6 closure: %d multisets, open %d" % (nms, len(open_ms)))
assert not open_ms


# ---------------------------------------------------------------- C7 E1 negative control
# unsigned tilt t in [0, pi/4] satisfies tan t = min(|sin|/|cos|, |cos|/|sin|). tan(1/64) <= 1/64 + 4/64^3
# (tan x - x = int_0^x tan^2 <= x tan^2 x <= x (2x)^2 for 0 <= x <= 1, since tan is convex and tan 1 < 2).
THR = Q(1, 64) + 4 * Q(1, 64) ** 3


def n_large(sq):
    n = 0
    for q in sq:
        c, sn = abs(Q(q["cos"])), abs(Q(q["sin"]))
        r = min(sn, c) / max(sn, c)
        if r > THR:
            n += 1
        else:
            assert r == 0 or r <= Q(1, 64), r   # every other square here is exactly axis-parallel
    return n


e1b = json.loads(git_show("49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"))
assert Q(e1b["L"]) == V and len(e1b["squares"]) == 17
nb = n_large(e1b["squares"])
e1l = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
assert len(e1l["squares"]) == 17 and Q(e1l["L"]) < V
nl = n_large(e1l["squares"])
results["C7_E1_teamB_large_tilts"] = nb
results["C7_E1_legacy_large_tilts"] = nl
print("C7 negative control: E1 (Team B exact at V) has %d tilts > 1/64; legacy E1 has %d; both > 3, so E1 is "
      "outside the exactly-three class" % (nb, nl))
assert nb > 3 and nl > 3


# ---------------------------------------------------------------- C8 is S2 load-bearing? (information)
def closed_types(select):
    sb = {t_: [] for t_ in TYPES}
    pb = {}
    for j_, (types_, sym_, recs_) in box_records.items():
        keep = [b for b, f in zip(recs_, ta_rec[j_]) if select(f)]
        if len(types_) == 1:
            sb[types_[0]] += keep
            continue
        key_ = tuple(sorted(types_))
        fl = types_ != key_
        lst_ = pb.setdefault(key_, [])
        for b in keep:
            bb = (b[1], b[0]) if fl else (b[0], b[1])
            lst_.append(bb)
            if types_[0] == types_[1]:
                lst_.append((bb[1], bb[0]))
    c1 = [t_ for t_ in TYPES if sb[t_] and covered_1d(sb[t_])]
    c2 = [k_ for k_, l_ in pb.items() if l_ and covered_2d(l_)[0]]
    return c1, c2


nt1, nt2 = closed_types(lambda f: not f)
results["C8_records_without_ta"] = sum(1 for j_ in ta_rec for f in ta_rec[j_] if not f)
results["C8_closed_without_S2"] = [nt1, ["|".join(k_) for k_ in nt2]]
print("C8 (information): %d of %d records use no ta row; types closed WITHOUT S2: singles %s, pairs %s"
      % (results["C8_records_without_ta"], other["records"], nt1, results["C8_closed_without_S2"][1]))

# ---------------------------------------------------------------- C9 H1 -> H0 reflection identities
# R(x, y) = (V - x, y). Bands C_k = (ks+d, (k+1)s), gaps G_k = [ks, ks+d].
for k in range(4):
    lo, hi = k * s + d, (k + 1) * s
    assert (V - hi, V - lo) == ((3 - k) * s + d, (4 - k) * s)          # C_k -> C_{3-k}
for k in range(5):
    assert (V - (k * s + d), V - k * s) == ((4 - k) * s, (4 - k) * s + d)  # G_k -> G_{4-k}
for k in range(4):   # Fix: p in [ks, ks+d]  =>  p' = V - p - s in [(3-k)s, (3-k)s + d]
    assert (V - (k * s + d) - s, V - k * s - s) == ((3 - k) * s, (3 - k) * s + d)
# generic phase a in (d, s) -> a' = s + d - a in (d, s); probe a + ks -> a' + (3-k)s (affine identity)
assert V - 4 * s - d == 0
H1 = {(1, 2), (2, 1)}
assert {(3 - k, l) for k, l in H1} == {(1, 1), (2, 2)}
results["C9"] = "R maps C_k->C_{3-k}, G_k->G_{4-k}, Fix ranges to Fix ranges of column 3-k, H1 -> H0"
print("C9 reflection identities for the H1 -> H0 transfer: exact PASS")


# ---------------------------------------------------------------- C10 H0 instance of X14 typing (own code)
iota = (1 - s) / 2
sig0 = 1 - d / 64
SQ2LO = Q(141421356, 10 ** 8)
assert SQ2LO ** 2 < 2
HOLES = {(1, 1), (2, 2)}
OCC = [(k, l) for k in range(4) for l in range(4) if (k, l) not in HOLES]


def w14(axis):
    # Fix + W1 box, then W2 chains (sigma0) along the other index; longest paths by repeated relaxation
    lo = {c: max(c[axis] * s, iota) for c in OCC}
    hi = {c: min(c[axis] * s + d, V - s - iota) for c in OCC}
    E = [(a, b) for a in OCC for b in OCC if a[1 - axis] == b[1 - axis] and a[axis] < b[axis]]
    for _ in range(len(OCC) + 1):
        for a, b in E:
            lo[b] = max(lo[b], lo[a] + sig0)
            hi[a] = min(hi[a], hi[b] - sig0)
    for a, b in E:                                   # fixed point reached
        assert lo[b] >= lo[a] + sig0 and hi[a] <= hi[b] - sig0
    return lo, hi


for axis in (0, 1):
    lo, hi = w14(axis)
    guar = [(hi[c], lo[c] + s) for c in OCC if hi[c] < lo[c] + s]
    pts = sorted({Q(0), V} | {x for g in guar for x in g})
    four = [(a, b) for a, b in zip(pts, pts[1:])
            if sum(1 for (u, v) in guar if u < (a + b) / 2 < v) >= 4]
    # merge adjacent open pieces only when the shared endpoint itself is 4-covered
    X4 = []
    for a, b in four:
        if X4 and X4[-1][1] == a and sum(1 for (u, v) in guar if u < a < v) >= 4:
            X4[-1] = (X4[-1][0], b)
        else:
            X4.append((a, b))
    assert X4 == [(d, s + iota), (3 * s + d - iota, 4 * s)], X4
    comps = [(Q(0), d), (s + iota, 3 * s + d - iota), (4 * s, V)]
    live = [(a, b) for a, b in comps if b - a >= SQ2LO - gam]
    assert live == [(s + iota, 3 * s + d - iota)]
    assert all(b - a < SQ2LO - gam for a, b in comps if (a, b) not in live)   # d < sqrt2 - gamma
    J = live[0]
    bands = [k for k in range(4) if max(J[0], k * s + d) < min(J[1], (k + 1) * s)]
    assert bands == [1, 2]
    # the non-hole bands C_0, C_3 lie in X4
    assert X4[0][0] <= 0 * s + d and s <= X4[0][1] and X4[1][0] <= 3 * s + d and 4 * s <= X4[1][1]
assert (s + iota, 3 * s + d - iota) == (Q(7937, 8000), Q(147339, 40000))
results["C10_H0_live_component"] = "J = [7937/8000, 147339/40000] on both axes; bands C_1, C_2; [0,d], [4s,V] dead"
print("C10 H0 typing instance: X4 = (d, s+iota) u (3s+d-iota, 4s); unique live J = [7937/8000, 147339/40000] with "
      "hole bands C_1, C_2 on both axes: PASS")

json.dump({k: (v if not isinstance(v, dict) else v) for k, v in results.items()},
          open(os.path.join(OUTDIR, "rc_check.json"), "w"), indent=1, sort_keys=True)
print("RC CHECK PASS")
