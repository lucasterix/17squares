"""c14_rankcut_s1red_repaired.py -- REPAIRED copy (resolver adversary-rks1-f1, Team A run 20260924-01)
of c14-rev5-lemmas/c14_rankcut_s1red.py at 00eafc0 (sha256 dd00b4c7...).  Changes, all marked 'REPAIR':
  G4-1  header_rank_cut binds the declared class to the job structure: exactly two distinct holes, each
        a pair of Python ints in 0..3 (so both host kernels build exactly 14 A cores), N = len(cells) in
        {2,3}, len(signs) = N; verify_tile_records re-checks the host kernel's own structure has 14 cores.
  G4-2  the header must contain every entry of DEPENDS_RANK_CUT and DEPENDS_BASE verbatim.
  G4-3  kernels are executed from the exact bytes that were hashed (no sys.modules / sys.path lookup
        for kc_strong, kc_coupled, xa_lib; import bindings checked; sys.modules and sys.path restored).
  ROOT  is one directory deeper here (location of this copy only).
Everything else is byte-for-byte the object's logic (see REPAIR.diff).

Original docstring follows.
c14_rankcut_s1red.py -- integration module (worker c14-rev5-lemmas, Team A run 20260924-01) for
two proved devices in C14 certificate kernels:

(RK) the H16-R3 pair rank cut of MASTER_LEMMAS.tex (f2ed548), audited in REPORT.txt section 1:
     in the exactly-three class C14 (exactly three unsigned tilts > 1/64, the other fourteen <= 1/64)
     at most one of the three exceptional squares has width <= W0 = 5479/5000.  With
     m = tan(t/2) and r = 54310919/2^30 < m0 (w(m0) = W0), every closed tilt box of a PAIR or TRIPLE
     job having at least two coordinates with upper end <= r contains no tilt vector of an actual
     packing of the class.  The closed cut region is  E'_N = {m : #{i : m_i <= r} >= 2}.
(AD) the reduced S1 disjunction (REPORT.txt section 2): for two cores a < b whose centre boxes at
     the current node give sx*(X_b - X_a) >= 0 and sy*(Y_b - Y_a) >= 0 (sx, sy in {+1,-1}), the eight
     S1 options 'aa:a:b:*' are equivalent to the two options x{sx}{sy}, y{sy}{sx}.  For 12:21 in
     every constant hole structure with both cells occupied these are x+- (A + B/64 >= 1) and
     y-+ (B + A/64 >= 1).

Certificate formats (all backwards compatible; nothing old changes meaning):
  * tile header (BASE.header.json) additionally carries
        "rank_cut": {"tag": "H16R3-pair-rank-cut-v1", "r": "54310919/1073741824",
                     "class": "C14-exactly-three", "depends": [...DEPENDS_RANK_CUT...]}
    and, if 'ad' branches occur, "s1_reduced": "S1-D-v1" (strong must contain "aa").
  * tile record  {"box": B, "rk": "H16R3-pair-rank-cut-v1"}           B inside E'_N (checked exactly)
  * tile record  {"box": B, "rkclip": [{"box": P_1, "tree": T_1}, ...]}  P_j = rank_cut_kept_pieces(B)
    (recomputed by the verifier, in its order; each T_j is an ordinary kernel certificate of P_j)
  * tree branch  {"b": "ad:a:b", "c": {opt1: ..., opt2: ...}}  with exactly the two kept options;
    its leaves may use the ordinary rows 'aa:a:b:opt1' / 'aa:a:b:opt2' of the chosen option.

Kernel adapters (loaded by path, sha256-pinned, never modified on disk):
  * o20_verify.py (teams/team-a/runs/20260923-03/c14-orbit20/, master-reviewed for the point
    certificates): subclass of Inst with the 'ad' disjunction, installed as the module's Inst so
    that z-split children use it.
  * kc_strong.py (teams/team-a/runs/20260923-03/c14r2-kernelA-coupled/, independent kernel A):
    subclass of SInst, installed the same way.
  * c14x_verify.py (the shard kernel, no S1 rows): the rank cut enters through the F-domain initial
    boxes (fdomain_expected) and rank-cut leaves in its dyadic covers(); see INTEGRATION.txt.
The host kernels use 'assert'; the adapters therefore REFUSE to run under python -O.  All logic of
this module itself uses explicit raises (CertError) and is valid under -O.

Dependencies of a certificate that uses these devices (to be copied into the job header):
  RK: H16-R3 (master-ACCEPTED f2ed548) + definition of the C14 class; the base relaxation's own
      dependencies (scoped C14 foundations, master-ACCEPTED; C14X rows W14/X14/typing/poke, candidate).
  AD: S1 and the Fix core ranges (scoped C14 foundations, master-ACCEPTED) -- no new dependency.

CLI (from the worktree root, /opt/homebrew/bin/python3):
  python3 .../c14_rankcut_s1red.py constants
  python3 .../c14_rankcut_s1red.py verify-tile {o20|kc} BASE [BASE ...]
  python3 .../c14_rankcut_s1red.py verify-point {o20|kc} CERT.json [...]
  python3 .../c14_rankcut_s1red.py reduce-point IN.json OUT.json      (8-option aa:a:b -> ad:a:b)
"""
import gzip
import hashlib
import importlib.util
import itertools
import json
import os
import sys
import types                                    # REPAIR G4-3
from fractions import Fraction as F

# never write bytecode caches next to the pinned host kernels (they live in other workers' directories)
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))   # REPAIR copy: one level deeper

W0 = F(5479, 5000)
R = F(54310919, 2 ** 30)
MMIN, MMAX = F(1, 128), F(41422, 100000)
EPS = F(1, 64)
RANK_CUT_TAG = "H16R3-pair-rank-cut-v1"
S1_RED_TAG = "S1-D-v1"
DEPENDS_RANK_CUT = [
    "H16-R3 (master-ACCEPTED, f2ed548 research/master/h16-c14-review-20260923): at L <= V at least "
    "two of the 17 widths exceed 5479/5000",
    "class C14: exactly three unsigned tilts > 1/64, the other fourteen <= 1/64 (width <= 65/64 < W0)",
    "exact threshold: w(m) <= w(r) < W0 for 0 <= m <= r (c14-rev5-lemmas rank_cut_check.py)",
]
DEPENDS_BASE = [
    "scoped C14 analytic foundations incl. S1, W+ (master-ACCEPTED, f2ed548 MASTER_LEMMAS.tex)",
    "C14X rows W14/X14/typing/poke/TT/TC (candidate; C14X coverage not master-accepted)",
]

PINS = {
    "o20": ("teams/team-a/runs/20260923-03/c14-orbit20/o20_verify.py",
            "72f6a5986e5edd24e6f2cc4ebb140b30c21d511d6042c92e15831608a607b7bd"),
    "kc_strong": ("teams/team-a/runs/20260923-03/c14r2-kernelA-coupled/kc_strong.py",
                  "b34848def1aa5bc50d2e9ca190b0b4c9a85b495b071ab0106ee2f7f5559f1785"),
    "kc_coupled": ("teams/team-a/runs/20260923-03/c14r2-kernelA-coupled/kc_coupled.py",
                   "7d1d146aad8ef404e073ca4d19b006e17280f65bfaaf90235fcdc42f050ad112"),
    "xa_lib": ("teams/team-a/runs/20260923-03/c14r2-kernelA-coupled/xa_lib.py",
               "310460499e07bb528a489c9d316baf0ed386f41ee768a04204149e64f8e57f9b"),
    "xa_math": ("teams/team-a/runs/20260923-03/c14r2-kernelA-coupled/xa_math.py",
                "29a4210040c66255c95c8cfa61e9830b6cf9cbed19b83eaa93714d0929c4089e"),
    "c14x_verify": ("teams/team-a/runs/20260923-04/c14-orbit20-2/c14x/c14x_verify.py",
                    "930223c9ba380043789804ce47b6dc8e85037a5cb12d42f816cad0567faaf2ae"),
}


class CertError(AssertionError):
    """explicitly raised certificate / hypothesis failure (subclass of AssertionError so that the
    host kernels' existing handlers treat it as a failed check; raised with 'raise', not 'assert')."""


def need(cond, msg):
    if not cond:
        raise CertError(msg)


def width(m):
    return (1 - m * m + 2 * m) / (1 + m * m)


def check_constants():
    """exact: w(R) < W0; w increasing on [0,R]; R < m0 = (5000 - sqrt(19980559))/10479 <= R + 2^-32;
    65/64 < W0; MMIN < R < MMAX; MMAX > sqrt2 - 1."""
    need(width(R) < W0, "w(r) < W0")
    need(1 - 2 * R - R * R > 0, "w increasing on [0,r]")
    t = 5000 - 10479 * R
    need(t > 0 and t * t > 19980559, "r < m0")
    t2 = 5000 - 10479 * (R + F(1, 2 ** 32))
    need(t2 > 0 and t2 * t2 <= 19980559, "m0 <= r + 2^-32")
    need(1 + EPS < W0, "near-axis width < W0")
    need(MMIN < R < MMAX and MMAX * MMAX + 2 * MMAX - 1 > 0, "domain constants")
    return {"r": str(R), "W0_minus_w_r": str(W0 - width(R))}


# ================================================================ rank cut (pure, exact)
def as_box(box):
    out = []
    for iv in box:
        need(len(iv) == 2, "interval format")
        a, b = F(iv[0]), F(iv[1])
        need(a <= b, "interval lo <= hi")
        out.append((a, b))
    return tuple(out)


def rank_cut_contains(box):
    """True iff the closed box lies in E'_N (at least two coordinates with upper end <= r).
    Only for N in (2, 3): a single T square may be narrow."""
    b = as_box(box)
    need(len(b) in (2, 3), "rank cut applies to pair or triple tilt boxes only")
    return sum(1 for (lo, hi) in b if hi <= R) >= 2


def rank_cut_kept_pieces(box):
    """closed sub-boxes whose union contains  box minus E'_N  (for N = 2, 3).  A point of the box
    outside E'_N has at most one coordinate <= r, so some set S of N-1 coordinates has m_i > r for
    i in S; it lies in the box with those coordinates clipped to [max(lo, r), hi] (only S with
    hi > r on all of S can contain such points).  Deterministic order: S in lexicographic order."""
    b = as_box(box)
    N = len(b)
    need(N in (2, 3), "rank cut applies to pair or triple tilt boxes only")
    out = []
    for S in itertools.combinations(range(N), N - 1):
        if all(b[i][1] > R for i in S):
            out.append(tuple((max(b[i][0], R), b[i][1]) if i in S else b[i] for i in range(N)))
    return out


def rank_cut_status(box):
    """'cut' (inside E'_N), 'straddle' (meets the interior of E'_N but not inside), 'clear'."""
    b = as_box(box)
    if rank_cut_contains(b):
        return "cut"
    if sum(1 for (lo, hi) in b if lo < R) >= 2:
        return "straddle"
    return "clear"


def cut_pieces(N):
    """E'_N intersected with [0, MMAX]^N as a union of closed boxes."""
    need(N in (2, 3), "N")
    return [tuple((F(0), R) if i in S else (F(0), MMAX) for i in range(N))
            for S in itertools.combinations(range(N), 2)]


def prefilter(boxes, mode="drop"):
    """pre-filter a list of initial tilt boxes of a pair/triple job.
    mode 'drop': remove the boxes inside E'_N, keep the others unchanged.
    mode 'clip': in addition replace each straddling box by its kept pieces.
    Returns (kept, removed).  Soundness: removed boxes are inside E'_N; clipped boxes are covered by
    their pieces together with E'_N (rank_cut_kept_pieces)."""
    need(mode in ("drop", "clip"), "mode")
    kept, removed = [], []
    for bx in boxes:
        b = as_box(bx)
        st = rank_cut_status(b)
        if st == "cut":
            removed.append(b)
        elif st == "straddle" and mode == "clip":
            kept.extend(rank_cut_kept_pieces(b))
        else:
            kept.append(b)
    return kept, removed


def fdomain_expected(open_lists, mode="drop"):
    """F-domain initial boxes of a pair/triple job: the product of the singles' open leaves (one
    list of 1-D boxes per T square, sign-specific), then prefilter(..., mode) when mode is 'drop' or
    'clip' (mode None: the old product).  Replaces c14x_verify's 'expect' set in verify_job."""
    prod = [tuple(as_box([iv[0] if len(iv) == 1 else iv])[0] for iv in p) for p in itertools.product(*open_lists)]
    if mode is None:
        return set(prod)
    kept, _removed = prefilter(prod, mode)
    return set(kept)


def header_rank_cut(hdr):
    """False if the header does not declare the rank cut; True if it declares it correctly;
    raises if it declares it incorrectly."""
    if "rank_cut" not in hdr:
        return False
    rc = hdr["rank_cut"]
    need(isinstance(rc, dict), "rank_cut header format")
    need(rc.get("tag") == RANK_CUT_TAG, "rank_cut tag")
    need(F(rc.get("r", "0")) == R, "rank_cut r")
    need(rc.get("class") == "C14-exactly-three", "rank cut only in the exactly-three class C14")
    need(isinstance(hdr.get("cells"), list) and len(hdr["cells"]) in (2, 3), "rank cut only for pair/triple jobs")
    # REPAIR G4-1: the declared class must be the class of the job STRUCTURE (14 A cores)
    c14_constant_holes(hdr)
    need(isinstance(hdr.get("signs"), list) and len(hdr["signs"]) == len(hdr["cells"]), "one sign per T square")
    # REPAIR G4-2: exact dependency entries (no substring match; the C14X candidate must be declared)
    deps = rc.get("depends", [])
    need(isinstance(deps, list), "depends must be a list")
    for x in DEPENDS_RANK_CUT + DEPENDS_BASE:
        need(x in deps, "rank_cut header lacks the exact dependency entry: " + x[:40])
    return True


def c14_constant_holes(hdr):
    """REPAIR G4-1.  The rank cut is valid only when the job's N T squares are N distinct exceptional
    squares of an exactly-three (C14) packing.  For a constant-hole job the host kernels put an A core
    (tilt <= 1/64) on every cell of occ = {(k,l) in {0..3}^2 : (k,l) not in [tuple(h) for h in holes]}.
    Require: holes is a list of exactly two entries, each a list/tuple of two Python ints (not bool) in
    0..3, and the two entries distinct.  Then occ has exactly 14 cells (checked below with the kernels'
    own expression), so the job has 14 near-axis cores and N <= 3 T squares: it is a C14 job."""
    H = hdr.get("holes")
    need(isinstance(H, list) and len(H) == 2, "rank cut: holes must be a list of exactly two cells")
    cells = []
    for h in H:
        need(isinstance(h, (list, tuple)) and len(h) == 2
             and all(type(x) is int and 0 <= x <= 3 for x in h), "rank cut: a hole must be two ints in 0..3")
        cells.append((h[0], h[1]))
    need(cells[0] != cells[1], "rank cut: the two holes must be distinct")
    hl = [tuple(h) for h in H]
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in hl]
    need(len(occ) == 14, "rank cut: the structure must have exactly 14 A cores")
    return cells


def kernel_core_count(kernel, holes, strong):
    """REPAIR G4-1 (second, kernel-level binding): number of A cores in the host kernel's OWN structure."""
    if kernel == "o20":
        mod = load_o20()
        return len(mod.structure_for(holes, "wl" in strong)["cores"])
    if kernel == "kc":
        KS = load_kc()
        return len(KS.struct_for(holes, "wl" in strong).cores)
    raise CertError("unknown kernel " + str(kernel))


# ================================================================ exact coverage (pure)
def exact_cover(domain_boxes, cover_boxes):
    """True iff every closed domain box (nondegenerate) lies in the union of the closed cover boxes.
    Recursive splitting at cover-box endpoints; exact.  A box whose interior meets no cover box's
    interior cannot be covered (finite union of sets with empty interior)."""
    covs = [as_box(c) for c in cover_boxes]
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 20000))

    def rec(box, cands):
        N = len(box)
        cands = [c for c in cands if all(c[i][0] < box[i][1] and c[i][1] > box[i][0] for i in range(N))]
        for c in cands:
            if all(c[i][0] <= box[i][0] and box[i][1] <= c[i][1] for i in range(N)):
                return True
        if not cands:
            return False
        best = None
        for i in sorted(range(N), key=lambda i: -(box[i][1] - box[i][0])):
            mid = (box[i][0] + box[i][1]) / 2
            for c in cands:
                for e in c[i]:
                    if box[i][0] < e < box[i][1]:
                        if best is None or (best[0] == i and abs(e - mid) < abs(best[1] - mid)):
                            best = (i, e)
            if best is not None:
                break
        need(best is not None, "internal: no split point although no candidate contains the box")
        i, e = best
        left = tuple((box[j][0], e) if j == i else box[j] for j in range(N))
        right = tuple((e, box[j][1]) if j == i else box[j] for j in range(N))
        return rec(left, cands) and rec(right, cands)

    for d in domain_boxes:
        b = as_box(d)
        need(all(lo < hi for lo, hi in b), "domain boxes must be nondegenerate")
        if not rec(b, covs):
            return False
    return True


def union_area2(boxes):
    """exact area of a union of closed 2-D boxes (information only)."""
    bs = [as_box(b) for b in boxes]
    xs = sorted(set([b[0][0] for b in bs] + [b[0][1] for b in bs]))
    tot = F(0)
    for x0, x1 in zip(xs, xs[1:]):
        ivs = sorted((b[1][0], b[1][1]) for b in bs if b[0][0] <= x0 and x1 <= b[0][1])
        L, ca, cb = F(0), None, None
        for a, b in ivs:
            if cb is None or a > cb:
                if cb is not None:
                    L += cb - ca
                ca, cb = a, b
            elif b > cb:
                cb = b
        if cb is not None:
            L += cb - ca
        tot += (x1 - x0) * L
    return tot


# ================================================================ reduced S1 (pure, exact)
def sgn_char(x):
    return "+" if x > 0 else "-"


def s1_reduced_option_names(sx, sy):
    need(sx in (1, -1) and sy in (1, -1), "signs")
    return ("x" + sgn_char(sx) + sgn_char(sy), "y" + sgn_char(sy) + sgn_char(sx))


def s1_signs(xa, xb, ya, yb):
    """signs (sx, sy) with sx*(X_b - X_a) >= 0 and sy*(Y_b - Y_a) >= 0 on the whole box, from the
    closed intervals xa = (lo, hi) of X_a etc.; raises if a sign is not determined."""
    def one(p, q):
        if q[0] - p[1] >= 0:
            return 1
        if q[1] - p[0] <= 0:
            return -1
        raise CertError("S1 reduction refused: coordinate difference not sign-determined on the box")
    return one(xa, xb), one(ya, yb)


def s1_reduced_options_for(dname, lo, hi, cv, strong):
    """the options dict {opt: [row names]} of the reduced disjunction 'ad:a:b' at a node whose
    variable box is [lo, hi] (lists) with core-variable index map cv (X at cv[k], Y at cv[k]+1)."""
    p = dname.split(":")
    need(len(p) == 3 and p[0] == "ad", "ad disjunction name")
    a, b = p[1], p[2]
    need("aa" in strong, "ad requires the S1 rows ('aa' in strong)")
    need(a < b and a in cv and b in cv, "ad disjunction: cores must be distinct, ordered and present")
    ia_, ib_ = cv[a], cv[b]
    sx, sy = s1_signs((lo[ia_], hi[ia_]), (lo[ib_], hi[ib_]), (lo[ia_ + 1], hi[ia_ + 1]), (lo[ib_ + 1], hi[ib_ + 1]))
    ox, oy = s1_reduced_option_names(sx, sy)
    return {ox: [f"aa:{a}:{b}:{ox}"], oy: [f"aa:{a}:{b}:{oy}"]}


def fix_signs(a, b):
    """signs of (X_b - X_a, Y_b - Y_a) on the Fix centre boxes of cells a, b ('kl' keys)."""
    V = F(11689, 2500)
    s = F(3937, 4000)
    d = V - 4 * s

    def bx(key):
        k, l = int(key[0]), int(key[1])
        return ((k * s, k * s + d), (l * s, l * s + d))
    A, B = bx(a), bx(b)
    return s1_signs(A[0], B[0], A[1], B[1])


def reduce_tree(tree, pairs):
    """replace every 8-option branch 'aa:a:b' with (a:b) in pairs by the reduced branch 'ad:a:b'
    keeping only the two kept subtrees (names from the Fix signs; the verifier re-checks them on
    the node boxes).  Returns (new_tree, number of branches reduced, number of subtrees dropped)."""
    stats = [0, 0]

    def rec(t):
        if "b" in t:
            p = t["b"].split(":")
            if p[0] == "aa" and f"{p[1]}:{p[2]}" in pairs:
                keep = s1_reduced_option_names(*fix_signs(p[1], p[2]))
                need(set(t["c"].keys()) >= set(keep), "source branch lacks a kept option")
                stats[0] += 1
                stats[1] += len(t["c"]) - 2
                return {"b": f"ad:{p[1]}:{p[2]}", "c": {k: rec(t["c"][k]) for k in keep}}
            return {"b": t["b"], "c": {k: rec(v) for k, v in t["c"].items()}}
        if "z" in t:
            return {"z": t["z"], "lo": rec(t["lo"]), "hi": rec(t["hi"])}
        return t
    out = rec(tree)
    return out, stats[0], stats[1]


def count_leaves(tree):
    if "b" in tree:
        return sum(count_leaves(v) for v in tree["c"].values())
    if "z" in tree:
        return count_leaves(tree["lo"]) + count_leaves(tree["hi"])
    return 1


# ================================================================ kernel adapters
def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def _pinned(name):
    rel, sha = PINS[name]
    path = os.path.join(ROOT, rel)
    need(os.path.exists(path), "pinned file missing: " + rel)
    need(_sha(path) == sha, "pinned file hash mismatch: " + rel)
    return path


def _refuse_O():
    if sys.flags.optimize:
        raise CertError("host kernels rely on assert statements: refusing to run under python -O")


def _pinned_code(name):
    """REPAIR G4-3: read the pinned file ONCE, hash exactly those bytes, compile exactly those bytes
    (optimize=0: the kernels' assert statements are kept in the compiled code)."""
    rel, sha = PINS[name]
    path = os.path.join(ROOT, rel)
    need(os.path.exists(path), "pinned file missing: " + rel)
    with open(path, "rb") as fh:
        data = fh.read()
    need(hashlib.sha256(data).hexdigest() == sha, "pinned file hash mismatch: " + rel)
    return path, compile(data, path, "exec", dont_inherit=True, optimize=0)


def _exec_pinned(name, modname):
    """REPAIR G4-3: a fresh module object executed from the hashed bytes (never looked up by name)."""
    path, code = _pinned_code(name)
    mod = types.ModuleType(modname)
    mod.__file__ = path
    exec(code, mod.__dict__)
    return mod


_KERNELS = {}
_MISSING = object()


def load_o20():
    """o20_verify.py by pinned path, with the 'ad' disjunction installed as the module's Inst."""
    _refuse_O()
    if "o20" in _KERNELS:
        return _KERNELS["o20"]
    mod = _exec_pinned("o20", "o20_verify_pinned_rev5")      # REPAIR G4-3 (o20 imports stdlib only)
    base = mod.Inst

    class RInst(base):
        def options(self, dname):
            if dname.startswith("ad:"):
                need(not self.empty, "ad branch on an empty box")
                return s1_reduced_options_for(dname, self.lo, self.hi, self.cv, self.strong)
            return base.options(self, dname)

    mod.Inst = RInst          # check_tree builds z-split children through this module global
    mod.RInst_base = base
    _KERNELS["o20"] = mod
    return mod


def load_kc():
    """kernel A's kc_strong.py (pinned, with its pinned imports), with 'ad' installed."""
    _refuse_O()
    if "kc" in _KERNELS:
        return _KERNELS["kc"]
    # REPAIR G4-3: execute xa_lib, kc_coupled, kc_strong from their hashed bytes, in dependency order.
    # During each exec the plain names are bound in sys.modules to the pinned objects, so the chain's
    # 'import xa_lib as X' / 'import kc_coupled as KC' resolve to them (these are the only non-stdlib
    # imports of the chain, all at module level).  Previous sys.modules entries and sys.path are
    # restored afterwards; the bindings are then checked by identity.
    _pinned_code("xa_math")                 # pinned for completeness; not imported by the chain
    order = ("xa_lib", "kc_coupled", "kc_strong")
    saved = {n: sys.modules.get(n, _MISSING) for n in order}
    saved_path = list(sys.path)
    mods = {}
    try:
        for n in order:
            path, code = _pinned_code(n)
            m = types.ModuleType(n)
            m.__file__ = path
            sys.modules[n] = m
            exec(code, m.__dict__)
            mods[n] = m
    finally:
        for n, old in saved.items():
            if old is _MISSING:
                sys.modules.pop(n, None)
            else:
                sys.modules[n] = old
        sys.path[:] = saved_path
    KS, KC, XL = mods["kc_strong"], mods["kc_coupled"], mods["xa_lib"]
    need(KS.X is XL and KS.KC is KC and KC.X is XL, "kernel A import binding is not the pinned chain")
    base = KS.SInst

    class RSInst(base):
        def options(self, dname):
            if dname.startswith("ad:"):
                need(not self.empty, "ad branch on an empty box")
                return s1_reduced_options_for(dname, self.lo, self.hi, self.cv, self.strong)
            return base.options(self, dname)

    KS.SInst = RSInst         # check_record and SInst.child resolve SInst through the module global
    _KERNELS["kc"] = KS
    return KS


def load_c14x():
    """the shard kernel c14x_verify.py (pinned); used here only for its dyadic covers() with
    F-domain initial boxes (rank-cut leaves / clipped initial boxes are ordinary leaves/roots there)."""
    _refuse_O()
    if "c14x" in _KERNELS:
        return _KERNELS["c14x"]
    mod = _exec_pinned("c14x_verify", "c14x_verify_pinned_rev5")   # REPAIR G4-3 (stdlib imports only)
    _KERNELS["c14x"] = mod
    return mod


def kernel_check(kernel, holes, cells, signs, box, strong, tree):
    """verify one ordinary certificate tree with the chosen host kernel; returns number of leaves."""
    if kernel == "o20":
        mod = load_o20()
        st = mod.verify_record(holes, cells, signs, [list(x) for x in box], strong, tree)
        return st["leaves"]
    if kernel == "kc":
        KS = load_kc()
        st = KS.check_record(holes, cells, signs, [[str(a), str(b)] for a, b in box], strong, tree)
        return st["leaves"]
    raise CertError("unknown kernel " + str(kernel))


def check_strong_for_tree(hdr, tree):
    """'ad' branches need 'aa' in strong and the header tag S1-D-v1."""
    def has_ad(t):
        if "b" in t:
            return t["b"].startswith("ad:") or any(has_ad(v) for v in t["c"].values())
        if "z" in t:
            return has_ad(t["lo"]) or has_ad(t["hi"])
        return False
    if has_ad(tree):
        need("aa" in hdr.get("strong", []), "ad branch without S1 rows")
        need(hdr.get("s1_reduced") == S1_RED_TAG, "ad branch without the s1_reduced header tag")


def verify_tile_records(kernel, hdr, records):
    """verify all records of a tile job (ordinary, 'rk', 'rkclip'); returns (leaf boxes, stats)."""
    N = len(hdr["cells"])
    rk = header_rank_cut(hdr)
    holes = hdr["holes"]
    if rk:   # REPAIR G4-1: the host kernel's own structure for these holes has exactly 14 A cores
        need(kernel_core_count(kernel, holes, hdr["strong"]) == 14, "rank cut: kernel structure is not 14-core")
    leaves, stats = [], {"records": 0, "rk": 0, "rkclip": 0, "pieces": 0, "ordinary": 0, "leaves": 0}
    for rec in records:
        box = as_box(rec["box"])
        need(len(box) == N, "box dimension")
        need(all(MMIN <= lo and hi <= MMAX for lo, hi in box), "box inside the tilt domain")
        stats["records"] += 1
        kinds = [k for k in ("tree", "rk", "rkclip") if k in rec]
        need(len(kinds) == 1, "record must have exactly one of tree / rk / rkclip")
        if "rk" in rec:
            need(rk, "rank-cut leaf in a job whose header does not declare the rank cut")
            need(rec["rk"] == RANK_CUT_TAG, "rank-cut leaf tag")
            need(rank_cut_contains(box), "rank-cut leaf not inside the cut region")
            stats["rk"] += 1
        elif "rkclip" in rec:
            need(rk, "rank-cut clip in a job whose header does not declare the rank cut")
            pieces = rank_cut_kept_pieces(box)
            need(rank_cut_status(box) == "straddle", "rkclip only for straddling boxes")
            subs = rec["rkclip"]
            need(isinstance(subs, list) and len(subs) == len(pieces), "rkclip piece count")
            for pc, sub in zip(pieces, subs):
                need(as_box(sub["box"]) == pc, "rkclip piece differs from the recomputed piece")
                check_strong_for_tree(hdr, sub["tree"])
                stats["leaves"] += kernel_check(kernel, holes, hdr["cells"], hdr["signs"], pc, hdr["strong"], sub["tree"])
                stats["pieces"] += 1
            stats["rkclip"] += 1
        else:
            check_strong_for_tree(hdr, rec["tree"])
            stats["leaves"] += kernel_check(kernel, holes, hdr["cells"], hdr["signs"], box, hdr["strong"], rec["tree"])
            stats["ordinary"] += 1
        leaves.append(box)
    return leaves, stats


def tile_coverage(hdr, leaves, domain=None):
    """exact coverage of the job domain (default [MMIN,MMAX]^N, or a list of initial boxes such as
    an F-domain) by the verified leaves, their label-swap images (sym01) and, if the header
    declares it, the cut region."""
    N = len(hdr["cells"])
    cov = list(leaves)
    if hdr.get("sym01", False):
        need(N == 2 and hdr["cells"][0] == hdr["cells"][1] and hdr["signs"][0] == hdr["signs"][1],
             "sym01 needs equal cells and signs")
        cov += [(b[1], b[0]) for b in leaves]
    if header_rank_cut(hdr):
        cov += cut_pieces(N)
    dom = domain if domain is not None else [tuple((MMIN, MMAX) for _ in range(N))]
    return exact_cover(dom, cov)


def read_tile(base):
    hdr = json.load(open(base + ".header.json"))
    recs = []
    with gzip.open(base + ".jsonl.gz", "rt") as fh:
        for line in fh:
            recs.append(json.loads(line))
    return hdr, recs


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    mode = argv[1]
    if mode == "constants":
        print(json.dumps(check_constants()))
        print("CONSTANTS PASS")
        return
    if mode == "verify-tile":
        kernel = argv[2]
        for base in argv[3:]:
            hdr, recs = read_tile(base)
            leaves, st = verify_tile_records(kernel, hdr, recs)
            cov = tile_coverage(hdr, leaves)
            print(os.path.basename(base), kernel, st, "rank_cut" if header_rank_cut(hdr) else "no_rank_cut",
                  "COMPLETE" if cov else "INCOMPLETE")
        print("TILE VERIFY PASS (trees valid; completeness as printed)")
        return
    if mode == "verify-point":
        kernel = argv[2]
        for path in argv[3:]:
            c = json.load(open(path))
            holes = c.get("holes", [[1, 1], [2, 2]])
            check_strong_for_tree(c, c["tree"])
            n = kernel_check(kernel, holes, c["cells"], c["signs"], as_box(c["box"]), c.get("strong", []), c["tree"])
            print(os.path.basename(path), kernel, "leaves", n, "CERT OK")
        print("POINT VERIFY PASS")
        return
    if mode == "reduce-point":
        c = json.load(open(argv[2]))
        pairs = set(c.get("aa_pairs", []))
        t, nb, nd = reduce_tree(c["tree"], pairs)
        c2 = dict(c)
        c2["tree"] = t
        c2["s1_reduced"] = S1_RED_TAG
        c2["reduced_from"] = os.path.basename(argv[2])
        with open(argv[3], "w") as fh:
            json.dump(c2, fh, separators=(",", ":"))
        print("reduced branches", nb, "dropped subtrees", nd, "leaves", count_leaves(c["tree"]), "->", count_leaves(t))
        return
    raise SystemExit("unknown mode " + mode)


if __name__ == "__main__":
    main(sys.argv)
