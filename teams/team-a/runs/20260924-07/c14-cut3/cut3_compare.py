"""cut3_compare.py -- worker c14-cut3 (Team A run 20260924-07, queue item A-20260924-013 rev 1).

Exact comparison of the master-accepted H16W105 third-angle cut, together with the H16-R3 pair rank cut,
against the OPEN boxes of every C14 residual job at evidence level L2 (constant si 12, moving si 4, moving
si 138; round-2 merge baseline cff8876f; residual ledger 2ef5a28).  Own code; imports no kernel, producer or
auditor module; runs no Farkas arithmetic.  Fraction / exact integer arithmetic only (no floats anywhere in
a decision; floats appear only in printed summaries labelled 'approx').

CUT DOMAIN (derivation in REPORT.md s1; closed boundaries kept, as the brief requires):
  r3 = 110276394/2^32, r2 = 54310919/2^30, M = 41422/100000.
  D1 = [r3, M];  D2 = [r3, M]^2 cap ({m1 >= r2} cup {m2 >= r2});  D3 = [r3, M]^3 cap {#{i: m_i >= r2} >= 2}.
  Box coordinates are the UNSIGNED half-angle tangents m = tan(t/2) of the job's T squares (the sign is part
  of the job key; C14X.md s3, c14x_verify.tilt), so the cut on |m| applies to them directly.

OUTPUT: cut3_result.json (per job / per class / per multiset counts, closure test with explicit witnesses),
        prints CUT3 COMPARE PASS if every internal consistency check holds.

Usage (from the worktree root; stdlib only; never -O):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-07/c14-cut3/cut3_compare.py
"""
import hashlib
import itertools
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F

if not __debug__:
    raise SystemExit("refusing to run under python -O")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
R2DIR = "teams/team-a/runs/20260923-03/c14r2-merge"
LEDGER = "teams/team-a/runs/20260924-06/c14-residual-ledger/ledger.json"
MERGE_COMMIT = "cff8876f"
LEDGER_COMMIT = "2ef5a28"

R3 = F(110276394, 2 ** 32)
RR2 = F(54310919, 2 ** 30)
MMAX = F(41422, 100000)
MMIN = F(1, 128)
W3 = F(21, 20)          # H16W105 width threshold
W0 = F(5479, 5000)      # H16-R3 width threshold

# (level, family, si): the L2 residual (the brief's scope) and, as a side check, the orbits that are open at
# L1 only (closed at L2 by the candidate coupled rows): does L1 + cut remove the coupled-row dependency?
ORBITS = [("L2", "constant", 12), ("L2", "moving", 4), ("L2", "moving", 138),
          ("L1", "moving", 111), ("L1", "moving", 120), ("L1", "moving", 185)]
OPEN_SIGNS_KEY = {("constant", 12): "c12", ("moving", 4): "m4", ("moving", 138): "m138",
                  ("moving", 111): "m111", ("moving", 120): "m120", ("moving", 185): "m185"}

PROBLEMS = []


def need(cond, msg):
    if not cond:
        PROBLEMS.append(msg)
    return cond


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def git_show(commit, path):
    return subprocess.run([GIT, "-C", ROOT, "show", f"{commit}:{path}"], check=True,
                          capture_output=True).stdout


# ------------------------------------------------------------------ constants and the cut lemmas
def width(m):
    """w = cos t + sin t for m = tan(t/2): ((1-m^2) + 2m)/(1+m^2)."""
    return (1 - m * m + 2 * m) / (1 + m * m)


def check_constants():
    out = {}
    out["MMIN<r3<r2<M"] = need(MMIN < R3 < RR2 < MMAX, "order of constants")
    # w is increasing on [0, sqrt2-1]: w'(m) = 2(1-2m-m^2)/(1+m^2)^2 (derivation in REPORT s1); r2 < sqrt2-1.
    out["r2^2+2r2-1<0 (r2<sqrt2-1)"] = need(RR2 * RR2 + 2 * RR2 - 1 < 0, "r2 < sqrt2-1")
    out["M^2+2M-1>0 (M>sqrt2-1)"] = need(MMAX * MMAX + 2 * MMAX - 1 > 0, "M > sqrt2-1")
    out["w(r3)<21/20"] = need(width(R3) < W3, "w(r3) < 21/20")
    out["w(r2)<5479/5000"] = need(width(RR2) < W0, "w(r2) < 5479/5000")
    # A squares (tilt <= 1/64): w = cos t + sin t <= 1 + t <= 65/64 < 21/20 < 5479/5000.
    out["65/64<21/20<5479/5000"] = need(F(65, 64) < W3 < W0, "65/64 < 21/20 < W0")
    # derivative identity checked on exact rationals at a few points (sanity; the algebra is in the report)
    for m in (F(0), F(1, 7), F(2, 5)):
        h = F(1, 10 ** 9)
        lhs = (width(m + h) - width(m)) / h
        rhs = 2 * (1 - 2 * m - m * m) / (1 + m * m) ** 2
        need(abs(lhs - rhs) < F(1, 10 ** 6), f"derivative sanity at {m}")
    out["approx"] = {"r3": float(R3), "r2": float(RR2), "M": float(MMAX),
                     "w(r3)": float(width(R3)), "w(r2)": float(width(RR2))}
    return out


# ------------------------------------------------------------------ cut domain on closed boxes
def rank_need(n):
    """number of coordinates that must be >= r2 in D_n."""
    return max(0, n - 1)


def classify(box, r3=None, r2=None):
    """box = list of (a,b) Fractions.  Returns 'removed' (box cap D_n empty), 'unchanged' (box inside D_n)
    or 'reduced'.  Closed box, closed D_n.  r3 / r2 default to the accepted constants; passing
    r3=MMIN disables the third-angle cut, r2=MMIN disables the rank cut (used only for the decomposition)."""
    r3 = R3 if r3 is None else r3
    r2 = RR2 if r2 is None else r2
    n = len(box)
    k = rank_need(n)
    if any(b < r3 for a, b in box):
        return "removed"
    if sum(1 for a, b in box if b < r2) > n - k:
        return "removed"
    if all(a >= r3 for a, b in box) and sum(1 for a, b in box if a >= r2) >= k:
        return "unchanged"
    return "reduced"


def classify_strict(box):
    """Same, but with the mathematically exact open cut (true domain: m > r3 and #{m > r2} >= n-1):
    a box whose upper end equals r3 (or with n-k+1 upper ends equal to/below r2) is also removed."""
    n = len(box)
    k = rank_need(n)
    if any(b <= R3 for a, b in box):
        return "removed"
    if sum(1 for a, b in box if b <= RR2) > n - k:
        return "removed"
    if all(a >= R3 for a, b in box) and sum(1 for a, b in box if a >= RR2) >= k:
        return "unchanged"
    return "reduced"


def vol(box):
    v = F(1)
    for a, b in box:
        v *= max(F(0), b - a)
    return v


def kept_volume(box):
    """exact volume of box cap D_n (closed)."""
    n = len(box)
    bp = [(max(a, R3), min(b, MMAX)) for a, b in box]
    if any(a > b for a, b in bp):
        return F(0)
    low = [max(F(0), min(b, RR2) - a) for a, b in bp]     # length of the part with m_i < r2
    full = vol(bp)
    if n == 1:
        return full
    if n == 2:
        return full - low[0] * low[1]
    # n == 3: remove {at least two < r2} = sum_{pairs} |A_ij| - 2 |A_123|
    tot = F(0)
    for i, j in ((0, 1), (0, 2), (1, 2)):
        o = 3 - i - j
        tot += low[i] * low[j] * (bp[o][1] - bp[o][0])
    tot -= 2 * low[0] * low[1] * low[2]
    return full - tot


def in_cut_open(pt):
    """strict (true-domain) membership: all > r3, at most one <= r2 ... i.e. #{> r2} >= n-1."""
    n = len(pt)
    return all(R3 < x <= MMAX for x in pt) and sum(1 for x in pt if x > RR2) >= rank_need(n)


def in_cut_closed(pt):
    n = len(pt)
    return all(R3 <= x <= MMAX for x in pt) and sum(1 for x in pt if x >= RR2) >= rank_need(n)


# ------------------------------------------------------------------ inputs
def code(cell):
    if len(cell) == 2:
        cell = (cell[0], "*", cell[1], "*")
    return f"{cell[0]}{cell[1]}{cell[2]}{cell[3]}"


def level_of(job):
    return job.split("_", 1)[0]


def fam_of(level):
    return "moving" if level.startswith("m") else "constant"


def tok(cell, sign):
    return ("p" if sign > 0 else "m") + code(cell)


def parse_open(entry):
    ivs = [(F(x[0]), F(x[1])) for x in entry if isinstance(x, list)]
    tags = [x for x in entry if isinstance(x, str)]
    return ivs, (tags[0] if tags else "-")


def load_inputs():
    info = {}
    man_bytes = git_show(MERGE_COMMIT, f"{R2DIR}/MERGED_R2_CERT_MANIFEST.json")
    disk_man = open(os.path.join(ROOT, R2DIR, "MERGED_R2_CERT_MANIFEST.json"), "rb").read()
    need(man_bytes == disk_man, "manifest on disk differs from cff8876f")
    man = json.loads(man_bytes)["certs"]["files"]
    info["manifest_sha256"] = sha256_bytes(man_bytes)
    recs = {}
    for fn in sorted(man):
        if not fn.endswith("_summary.json"):
            continue
        p = os.path.join(ROOT, R2DIR, "certs", fn)
        h = sha256_file(p)
        need(h == man[fn]["sha256"], f"summary {fn} sha256 differs from the committed manifest")
        info[f"summary:{fn}"] = h
        for r in json.load(open(p)):
            need(r["job"] not in recs, f"duplicate summary record {r['job']}")
            recs[r["job"]] = r
    certfiles = {fn[:-len(".jsonl.gz")] for fn in man if fn.endswith(".jsonl.gz")}
    led_bytes = git_show(LEDGER_COMMIT, LEDGER)
    need(led_bytes == open(os.path.join(ROOT, LEDGER), "rb").read(), "ledger.json differs from 2ef5a28")
    info["ledger_sha256"] = sha256_bytes(led_bytes)
    ledger = json.loads(led_bytes)
    osg_bytes = git_show(MERGE_COMMIT, f"{R2DIR}/open_signs.json")
    need(osg_bytes == open(os.path.join(ROOT, R2DIR, "open_signs.json"), "rb").read(), "open_signs differs")
    info["open_signs_sha256"] = sha256_bytes(osg_bytes)
    open_signs = json.loads(osg_bytes)
    return recs, certfiles, ledger, open_signs, info


def kernel_verdicts():
    """read-only: the recorded verdicts of both kernels (for reporting only)."""
    def last(path):
        out = {}
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line:
                    r = json.loads(line)
                    out[r["job"]] = r
        return out
    ka = {}
    for lev in ("singles", "msingles", "pairs", "mpairs"):
        ka.update(last(os.path.join(ROOT, R2DIR, "kA_out", f"{lev}.jsonl")))
    kc = last(os.path.join(ROOT, R2DIR, "kc", "kc_out", "merged", "coupled.jsonl"))
    kb = {}
    d = os.path.join(ROOT, R2DIR, "kB_out")
    for fn in sorted(os.listdir(d)):
        for j, r in json.load(open(os.path.join(d, fn)))["jobs"].items():
            kb[j] = r
    return ka, kc, kb


# ------------------------------------------------------------------ closure test with the cut
def cut_pieces(fdoms, strict):
    """pieces (boxes over the 3 slots) of D3 cap prod F_k.  With strict=True, only boxes with positive
    width are returned and the D3 pieces are the three 'pair >= r2' boxes."""
    out = []
    for hi_pair in ((0, 1), (0, 2), (1, 2)):
        lows = [RR2 if k in hi_pair else R3 for k in range(3)]
        base = [(lows[k], MMAX) for k in range(3)]
        for combo in itertools.product(*fdoms):
            bx = []
            ok = True
            for k in range(3):
                a = max(base[k][0], combo[k][0])
                b = min(base[k][1], combo[k][1])
                if a >= b:
                    ok = False
                    break
                bx.append((a, b))
            if ok:
                out.append(tuple(bx))
    return out


def dfs_witness(pieces, constraints, budget=2_000_000):
    """Find a 3-box with positive width in every slot inside some piece and inside, for every constraint
    (slots, boxes), one box of that constraint (cylinder).  Returns (box, steps) or (None, steps);
    steps == -1 means the budget was exhausted (undecided)."""
    cons = sorted(constraints, key=lambda c: len(c[1]))
    steps = [0]

    def rec(box, i):
        if i == len(cons):
            return box
        slots, boxes = cons[i]
        for ub in boxes:
            steps[0] += 1
            if steps[0] > budget:
                return None
            nb = list(box)
            ok = True
            for s, (a, b) in zip(slots, ub):
                lo = max(nb[s][0], a)
                hi = min(nb[s][1], b)
                if lo >= hi:
                    ok = False
                    break
                nb[s] = (lo, hi)
            if ok:
                r = rec(nb, i + 1)
                if r is not None:
                    return r
        return None

    for p in pieces:
        r = rec(list(p), 0)
        if r is not None:
            return r, steps[0]
        if steps[0] > budget:
            return None, -1
    return None, steps[0]


def _merge_1d(ivs):
    """merge touching/overlapping closed intervals (exact for the interior test: a shared endpoint of two
    open single leaves lies in no certified single leaf, because the single leaves partition [1/128, M])."""
    out = []
    for a, b in sorted(ivs):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def _lcm(a, b):
    from math import gcd
    return a // gcd(a, b) * b


def exact_witness(pieces, constraints):
    """EXACT decision for constraint sets made of PAIR constraints only (every job here has 2 slots).
    Omega = union(pieces) cap_{constraints} cyl(union of boxes).  Returns (box, 'exact') with a positive-width
    3-box inside Omega, or (None, 'exact') if Omega has empty interior.  Method: group constraints by slot pair,
    intersect each group into one box list, then for the loop group (smallest) scan its boxes and test whether
    the unions of the third-slot intervals of the two other groups (restricted by overlap in the shared slots)
    overlap with positive length.  A triple (a,b,c) of boxes with positive pairwise overlaps in the shared
    slots gives the product of the three overlaps, a positive-width box inside Omega, and conversely every
    positive-width box of Omega lies (after refinement) in such a product.  Integer arithmetic on a common
    denominator."""
    import bisect
    if any(len(slots) != 2 for slots, _ in constraints):
        return None, "not-pair-only"
    # common denominator
    den = 1
    for p in pieces:
        for a, b in p:
            den = _lcm(_lcm(den, a.denominator), b.denominator)
    for slots, boxes in constraints:
        for bx in boxes:
            for a, b in bx:
                den = _lcm(_lcm(den, a.denominator), b.denominator)
    I = lambda x: x.numerator * (den // x.denominator)
    groups = {}
    for slots, boxes in constraints:
        s0, s1 = slots
        if s0 < s1:
            bl = [((I(bx[0][0]), I(bx[0][1])), (I(bx[1][0]), I(bx[1][1]))) for bx in boxes]
            key = (s0, s1)
        else:
            bl = [((I(bx[1][0]), I(bx[1][1])), (I(bx[0][0]), I(bx[0][1]))) for bx in boxes]
            key = (s1, s0)
        if key not in groups:
            groups[key] = bl
        else:
            cur = groups[key]
            bl.sort()
            los = [b[0][0] for b in bl]
            nxt = []
            for (x0, x1), (y0, y1) in cur:
                k = bisect.bisect_left(los, x1)
                for (u0, u1), (v0, v1) in bl[:k]:
                    a0, a1 = max(x0, u0), min(x1, u1)
                    if a0 >= a1:
                        continue
                    c0, c1 = max(y0, v0), min(y1, v1)
                    if c0 >= c1:
                        continue
                    nxt.append(((a0, a1), (c0, c1)))
            groups[key] = nxt
    for p in pieces:
        P = [(I(a), I(b)) for a, b in p]
        clipped = {}
        for key in ((0, 1), (0, 2), (1, 2)):
            X, Y = P[key[0]], P[key[1]]
            src = groups.get(key)
            if src is None:
                clipped[key] = [(X, Y)]
                continue
            lst = []
            for (x0, x1), (y0, y1) in src:
                a0, a1 = max(x0, X[0]), min(x1, X[1])
                c0, c1 = max(y0, Y[0]), min(y1, Y[1])
                if a0 < a1 and c0 < c1:
                    lst.append(((a0, a1), (c0, c1)))
            clipped[key] = lst
        if any(not v for v in clipped.values()):
            continue
        # loop over the smallest group (p,q); r is the remaining slot
        loop = min(clipped, key=lambda k: len(clipped[k]))
        p_, q_ = loop
        r_ = 3 - p_ - q_
        def side(u, w):
            # boxes of the pair {u, w} as (interval on u, interval on w)
            key = (min(u, w), max(u, w))
            lst = clipped[key]
            return lst if u < w else [(bb, aa) for aa, bb in lst]
        Bp = sorted(side(p_, r_))       # (interval on p, interval on r)
        Cq = sorted(side(q_, r_))       # (interval on q, interval on r)
        blo = [b[0][0] for b in Bp]
        clo = [c[0][0] for c in Cq]
        for (x0, x1), (y0, y1) in clipped[loop]:
            kb = bisect.bisect_left(blo, x1)
            zb = [(b[1], b[0]) for b in Bp[:kb] if b[0][1] > x0]
            if not zb:
                continue
            kc = bisect.bisect_left(clo, y1)
            zc = [(c[1], c[0]) for c in Cq[:kc] if c[0][1] > y0]
            if not zc:
                continue
            zb.sort()
            zc.sort()
            i = j = 0
            while i < len(zb) and j < len(zc):
                (b0, b1), bi = zb[i]
                (c0, c1), ci = zc[j]
                lo, hi = max(b0, c0), min(b1, c1)
                if lo < hi:
                    box = [None, None, None]
                    box[p_] = (max(x0, bi[0]), min(x1, bi[1]))
                    box[q_] = (max(y0, ci[0]), min(y1, ci[1]))
                    box[r_] = (lo, hi)
                    return [(F(a, den), F(b, den)) for a, b in box], "exact"
                if b1 < c1:
                    i += 1
                else:
                    j += 1
    return None, "exact"


def main():
    res = {"note": "c14-cut3 exact comparison; see REPORT.md. Nothing here is a packing; no new exclusion is "
                   "claimed unless 'closes_with_cut' is true for a class at an evidence level that is marked "
                   "verified.", "constants": check_constants()}
    recs, certfiles, ledger, open_signs, info = load_inputs()
    res["inputs"] = info
    ka, kc, kb = kernel_verdicts()

    # F-domains (open single leaves) per (family, si, token)
    fdom = {}
    for j, r in recs.items():
        lev = level_of(j)
        if lev in ("singles", "msingles"):
            t = tok(r["regions"][0], r["signs"][0])
            fdom[(fam_of(lev), r["si"], t)] = [parse_open(e)[0][0] for e in (r.get("open") or [])]

    orbit_out = {}
    all_jobs_out = {}
    grand = Counter()
    grand_strict = Counter()
    by_level = defaultdict(Counter)
    for lvl, fam, si in ORBITS:
        orb = next(o for o in ledger["orbits"] if o["family"] == fam and o["si"] == si)
        L2 = orb["levels"][lvl]             # (name kept: the level under test, L2 or L1)
        need(not L2["closed"], f"{fam} {si} unexpectedly closed at {lvl}")
        classes = {}
        for ms, lst in L2["open"].items():
            for c in lst:
                classes[c] = ms
        # cross-check against the producer's open_signs.json (coupled mode)
        osg = open_signs["C" if lvl == "L2" else "D"].get(OPEN_SIGNS_KEY[(fam, si)], {})
        osg_cls = {c for v in osg.values() for c in v}
        need(osg_cls == set(classes), f"{fam} {si}: ledger L2 classes != open_signs C")
        # residual jobs: every non-single job of the orbit whose token multiset is a sub-multiset of an open class
        resid = []
        for j, r in recs.items():
            lev = level_of(j)
            if fam_of(lev) != fam or r["si"] != si or lev in ("singles", "msingles"):
                continue
            if lvl == "L1" and lev in ("cpairs", "ctriples", "mcpairs", "mctriples"):
                continue                     # L1 = decoupled job levels only
            toks = Counter(tok(c, s) for c, s in zip(r["regions"], r["signs"]))
            if any(not (toks - Counter(c.split())) for c in classes):
                resid.append(j)
        resid.sort()
        led_att = sorted(x["job"] for x in L2.get("attempted_incomplete_jobs", []))
        need(resid == led_att, f"{fam} {si}: residual job list differs from the ledger's attempted list")

        jobs_out = {}
        for j in resid:
            r = recs[j]
            opens = [parse_open(e) for e in (r.get("open") or [])]
            need(len(opens) > 0, f"{j}: residual job has no open boxes")
            cnt = Counter()
            cnt_s = Counter()
            c_r3only = Counter()
            c_rankonly = Counter()
            by_tag = defaultdict(Counter)
            kept = F(0)
            tot = F(0)
            touch = 0
            fcentre_in = 0
            fcentre_n = 0
            reduced_list = []
            for ivs, tag in opens:
                n = len(ivs)
                need(n == len(r["regions"]), f"{j}: box dimension")
                need(all(MMIN <= a < b <= MMAX for a, b in ivs), f"{j}: box outside [1/128, M]")
                c = classify(ivs)
                cs = classify_strict(ivs)
                c_r3only[classify(ivs, r2=MMIN)] += 1
                c_rankonly[classify(ivs, r3=MMIN)] += 1
                cnt[c] += 1
                cnt_s[cs] += 1
                by_tag[tag][c] += 1
                if any(x in (R3, RR2) for a, b in ivs for x in (a, b)):
                    touch += 1
                v = vol(ivs)
                kv = kept_volume(ivs)
                need(F(0) <= kv <= v, f"{j}: kept volume out of range")
                need((kv == 0) == (c == "removed") or c == "reduced", f"{j}: volume/classification mismatch")
                if c == "unchanged":
                    need(kv == v, f"{j}: unchanged box with kept volume < volume")
                tot += v
                kept += kv
                if tag == "F":
                    fcentre_n += 1
                    ctr = [(a + b) / 2 for a, b in ivs]
                    if in_cut_open(ctr):
                        fcentre_in += 1
                if c == "reduced":
                    reduced_list.append({"box": [[str(a), str(b)] for a, b in ivs], "tag": tag,
                                         "kept_fraction": str(kv / v),
                                         "kept_fraction_approx": round(float(kv / v), 6)})
            has_cert = j in certfiles
            kstat = {"kernelA_or_kc": (ka.get(j) or kc.get(j) or {}).get("verdict") or
                     ("checked=%s complete=%s" % ((ka.get(j) or {}).get("checked"), (ka.get(j) or {}).get("complete"))),
                     "kernelB": ("checked=%s complete=%s" % (kb[j].get("checked"), kb[j].get("complete"))) if j in kb else None}
            jobs_out[j] = {
                "level": level_of(j), "tokens": sorted(tok(c, s) for c, s in zip(r["regions"], r["signs"])),
                "n_open": len(opens), "removed": cnt["removed"], "reduced": cnt["reduced"],
                "unchanged": cnt["unchanged"], "strict_convention_same": cnt == cnt_s,
                "third_angle_cut_only": dict(c_r3only), "rank_cut_only": dict(c_rankonly),
                "by_tag": {t: dict(v) for t, v in sorted(by_tag.items())},
                "boxes_touching_r3_or_r2_exactly": touch,
                "open_volume": str(tot), "kept_volume_after_cut": str(kept),
                "kept_volume_fraction_approx": round(float(kept / tot), 6) if tot else None,
                "F_tagged_boxes": fcentre_n, "F_tagged_centre_inside_cut": fcentre_in,
                "certificate_file_present": has_cert, "kernel_status": kstat,
                "reduced_boxes": reduced_list[:40], "reduced_boxes_listed_truncated": len(reduced_list) > 40,
            }
            need(cnt == cnt_s, f"{j}: closed and strict conventions differ (boundary coincidence)")
            grand.update(cnt)
            grand_strict.update(cnt_s)
            by_level[lvl].update(cnt)
        all_jobs_out.update(jobs_out)

        # ---------------- per class: closure test with the cut
        cls_out = {}
        for cls, ms in sorted(classes.items()):
            toks = cls.split()
            fd = []
            for t in toks:
                f_ = fdom.get((fam, si, t))
                need(f_ is not None and len(f_) > 0, f"{cls}: missing / empty F-domain for {t}")
                fd.append(f_)
            # jobs keyed by a sub-multiset, with every slot assignment
            constraints_U = []      # all residual jobs (leaves of incomplete jobs assumed valid)
            constraints_C = []      # only residual jobs that have a certificate file
            per_job = {}
            for j in resid:
                r = recs[j]
                jt = [tok(c, s) for c, s in zip(r["regions"], r["signs"])]
                if Counter(jt) - Counter(toks):
                    continue
                boxes = [parse_open(e)[0] for e in r["open"]]
                assigns = set()
                for perm in itertools.permutations(range(3), len(jt)):
                    if all(toks[perm[q]] == jt[q] for q in range(len(jt))):
                        assigns.add(perm)
                need(len(assigns) > 0, f"{cls}: {j} has no slot assignment")
                cc = Counter(classify(b) for b in boxes)
                per_job[j] = {"removed": cc["removed"], "reduced": cc["reduced"], "unchanged": cc["unchanged"],
                              "assignments": len(assigns)}
                for perm in sorted(assigns):
                    constraints_U.append((perm, boxes))
                    if j in certfiles:
                        constraints_C.append((perm, boxes))
            fdm = [_merge_1d(f_) for f_ in fd]
            pieces = cut_pieces(fdm, strict=True)
            out = {"multiset": ms, "tokens": toks, "residual_jobs": per_job}
            for name, cons in (("V_singles_only", []), ("C_with_certfile_jobs", constraints_C),
                               ("U_all_residual_jobs", constraints_U)):
                w, how = exact_witness(pieces, cons)
                steps = "exact-pair-join"
                if how != "exact":
                    w, steps = dfs_witness(pieces, cons, budget=20_000_000)
                entry = {"n_constraints": len(cons), "method": steps if isinstance(steps, str) else "dfs",
                         "dfs_steps": steps if not isinstance(steps, str) else None}
                if w is None:
                    entry["closes_with_cut"] = (steps != -1)
                    entry["undecided"] = (steps == -1)
                else:
                    # choose the point inside the positive-width witness box but off every single-leaf
                    # endpoint, so that it lies in the INTERIOR of one open single leaf of each slot
                    pt = []
                    for k, (a, b) in enumerate(w):
                        cuts = [x for iv in fd[k] for x in iv if a < x < b]
                        pt.append((a + min(cuts + [b])) / 2)
                    # exact re-check of the witness: strictly inside the true cut domain, strictly inside an
                    # open single leaf of every slot, strictly inside one open box of every constraint
                    ok = in_cut_open(pt)
                    ok &= all(any(a < pt[k] < b for a, b in fd[k]) for k in range(3))
                    ok &= all(w[k][0] < pt[k] < w[k][1] for k in range(3))
                    for perm, boxes in cons:
                        ok &= any(all(a < pt[s] < b for s, (a, b) in zip(perm, bx)) for bx in boxes)
                    need(ok, f"{cls}: witness re-check failed at level {name}")
                    entry["closes_with_cut"] = False
                    entry["witness_m"] = [str(x) for x in pt]
                    entry["witness_m_approx"] = [round(float(x), 6) for x in pt]
                out[name] = entry
            # the same test WITHOUT the cut (for comparison): pieces = prod F_k
            pieces0 = [tuple(c) for c in itertools.product(*fdm)]
            w0, h0 = exact_witness(pieces0, constraints_U)
            if h0 != "exact":
                w0, s0 = dfs_witness(pieces0, constraints_U, budget=20_000_000)
                h0 = "dfs" if s0 != -1 else "undecided"
            out["U_without_cut_closes"] = (w0 is None and h0 != "undecided")
            out["U_without_cut_undecided"] = (h0 == "undecided")
            cls_out[cls] = out
        # per multiset aggregation
        ms_out = defaultdict(lambda: {"sign_classes": 0, "closing_V": 0, "closing_C": 0, "closing_U": 0,
                                      "jobs": set()})
        for cls, o in cls_out.items():
            m = ms_out[o["multiset"]]
            m["sign_classes"] += 1
            m["closing_V"] += int(o["V_singles_only"]["closes_with_cut"])
            m["closing_C"] += int(o["C_with_certfile_jobs"]["closes_with_cut"])
            m["closing_U"] += int(o["U_all_residual_jobs"]["closes_with_cut"])
            m["jobs"].update(o["residual_jobs"])
        ms_ser = {}
        for k, v in sorted(ms_out.items()):
            jobs = sorted(v["jobs"])
            ms_ser[k] = {"sign_classes": v["sign_classes"], "closing_V": v["closing_V"],
                         "closing_C": v["closing_C"], "closing_U": v["closing_U"], "residual_jobs": jobs,
                         "boxes_removed": sum(jobs_out[j]["removed"] for j in jobs),
                         "boxes_reduced": sum(jobs_out[j]["reduced"] for j in jobs),
                         "boxes_unchanged": sum(jobs_out[j]["unchanged"] for j in jobs)}
        orbit_out[f"{lvl}:{fam}:{si}"] = {
            "level": lvl, "open_multisets_L2": len(L2["open"]), "open_sign_classes_L2": len(classes),
            "residual_jobs": len(resid),
            "jobs": {j: {k: v for k, v in jobs_out[j].items() if k != "reduced_boxes"} for j in resid},
            "classes": cls_out, "multisets": ms_ser,
            "classes_closing_V": sum(int(o["V_singles_only"]["closes_with_cut"]) for o in cls_out.values()),
            "classes_closing_C": sum(int(o["C_with_certfile_jobs"]["closes_with_cut"]) for o in cls_out.values()),
            "classes_closing_U": sum(int(o["U_all_residual_jobs"]["closes_with_cut"]) for o in cls_out.values()),
            "classes_closing_U_without_cut": sum(int(o["U_without_cut_closes"]) for o in cls_out.values()),
            "undecided": sum(int(o[k].get("undecided", False)) for o in cls_out.values()
                             for k in ("V_singles_only", "C_with_certfile_jobs", "U_all_residual_jobs")),
        }
    res["orbits"] = orbit_out
    res["reduced_boxes_by_job"] = {j: v["reduced_boxes"] for j, v in all_jobs_out.items() if v["reduced_boxes"]}
    res["totals"] = {"removed": grand["removed"], "reduced": grand["reduced"], "unchanged": grand["unchanged"],
                     "strict_convention_identical": grand == grand_strict,
                     "by_level": {k: dict(v) for k, v in sorted(by_level.items())},
                     "note": "L2 = the brief's residual (si 12, 4, 138); L1 = side check (si 111, 120, 185, "
                             "decoupled jobs only)"}
    res["problems"] = PROBLEMS
    with open(os.path.join(HERE, "cut3_result.json"), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    # short console summary
    print("constants:", {k: v for k, v in res["constants"].items() if k != "approx"})
    print("totals (open boxes of residual jobs):", res["totals"])
    for k, o in orbit_out.items():
        print(f"{k}: jobs {o['residual_jobs']}, open classes {o['open_sign_classes_L2']}, "
              f"closing with cut V/C/U = {o['classes_closing_V']}/{o['classes_closing_C']}/{o['classes_closing_U']}, "
              f"U without cut {o['classes_closing_U_without_cut']}, undecided {o['undecided']}")
        for j, v in o["jobs"].items():
            print(f"   {j}: open {v['n_open']} removed {v['removed']} reduced {v['reduced']} "
                  f"unchanged {v['unchanged']} tags {v['by_tag']} cert={int(v['certificate_file_present'])}")
    print("problems:", len(PROBLEMS))
    for p in PROBLEMS[:20]:
        print("  ", p)
    print("CUT3 COMPARE PASS" if not PROBLEMS else "CUT3 COMPARE FAIL")
    return 0 if not PROBLEMS else 1


if __name__ == "__main__":
    sys.exit(main())
