#!/usr/bin/env python3
"""admit_indep.py -- independent exact admission checker for 17 unit squares.

Team A, run 20260923-03, worker admission-audit (queue A-20260923-006).
Written independently of the master prototype verify_rational_packing.py at
00050cf: no code is imported from or copied out of it.  Standard library only;
all arithmetic is exact (fractions.Fraction and Python integers); no floats,
no tolerance, no sampling.

USAGE
  /opt/homebrew/bin/python3 admit_indep.py CANDIDATE.json [--require-improvement]
         [--witnesses] [--allow-extra-keys] [--quiet]

INPUT (the master CANDIDATE_FORMAT, read strictly)
  A JSON object with keys "L" and "squares" (other top-level keys are listed
  in the output and ignored).  "squares" is a list of exactly 17 objects with
  exactly the keys x, y, cos, sin (the metadata keys i, id, label, name, note
  are tolerated and ignored; any other key is rejected unless
  --allow-extra-keys).  Each required value (L, x, y, cos, sin) is a JSON
  integer or an ASCII string  -?(0|[1-9][0-9]*)(/[1-9][0-9]*)?  (at most
  4000 digits per part).
  Rejected anywhere in the file: JSON floats, exponents, NaN/Infinity,
  duplicated keys, non-UTF-8 bytes, malformed JSON, and JSON the parser
  cannot read (nesting beyond its recursion limit; a JSON integer longer
  than the interpreter's default 4300-digit limit).  Rejected wherever a
  number is required: booleans, null, lists, objects, decimal strings and
  parts longer than 4000 digits.  Values under ignored keys are not
  inspected further (e.g. deep nesting there is accepted and cannot affect
  the verdict).  Each (cos, sin) must satisfy cos^2 + sin^2 = 1 exactly;
  L > 0.
  Square k is Q_k = a_k + R Q with a_k = (x, y), columns u = (cos, sin),
  v = (-sin, cos), Q = [-1/2, 1/2]^2.

EXIT CODES
  0  every square lies in [0,L]^2 and all 136 pairs have disjoint interiors
     (boundary contact allowed); with --require-improvement additionally
     L < U strictly, decided exactly against the algebraic number U;
  1  a geometric violation (every violation is listed with an exact,
     directly re-checkable witness), or, with --require-improvement, a
     feasible packing with L >= U;
  2  invalid input; an internal inconsistency between the redundant exact
     computations; or an environmental failure such as memory exhaustion
     (status INTERNAL_ERROR).  Never a pass.  A valid input never gets
     exit 2 from Python's int<->str digit limit: parsing runs under the
     default limit, everything after parsing with the limit lifted.

U is the unique real root in the open interval (9351/2000, 11689/2500) of the
degree-18 integer polynomial PL below (archived E1 side polynomial).  The
comparator verifies the isolation with its own exact Sturm sequence before
every comparison, and decides each comparison by two exact methods that must
agree (Sturm root count and sign change of PL at a simple root).
"""
import argparse
import hashlib
import json
import re
import sys
from fractions import Fraction
from math import gcd

N_SQUARES = 17
MAX_DIGITS = 4000
REQUIRED_KEYS = ("x", "y", "cos", "sin")
METADATA_KEYS = frozenset({"i", "id", "label", "name", "note"})
_RAT = re.compile(r"(-?)(0|[1-9][0-9]*)(?:/([1-9][0-9]*))?")

# E1 side polynomial, descending coefficients (integers), and its bracket.
PL_DESC = (4775, -190430, 3501307, -39318012, 300416928, -1640654808,
           6502333062, -18310153596, 32970034584, -18522084588,
           -93528282146, 350268230564, -662986732745, 808819596154,
           -660388959899, 358189195800, -126167814419, 26662976550,
           -2631254953)
U_LO = Fraction(9351, 2000)
U_HI = Fraction(11689, 2500)


class InputError(Exception):
    """Invalid or unsupported input: exit code 2."""


class InternalInconsistency(Exception):
    """Two redundant exact computations disagree: exit code 2, never a pass."""


# ----------------------------------------------------------------- parsing --

def _no_float(text):
    raise InputError("JSON non-integer number %r rejected (floats are not exact input)" % text[:40])


def _no_constant(text):
    raise InputError("JSON constant %r rejected" % text)


def _pairs_no_duplicates(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise InputError("duplicated JSON key %r" % key[:40])
        seen[key] = value
    return seen


def parse_rational(value, where):
    """Exact rational from a JSON integer or an ASCII 'p' / 'p/q' string (q > 0)."""
    if type(value) is int:            # excludes bool (type(True) is bool)
        if len(str(abs(value))) > MAX_DIGITS:
            raise InputError("%s: integer too long" % where)
        return Fraction(value)
    if type(value) is not str:
        raise InputError("%s: expected integer or rational string, got %s" % (where, type(value).__name__))
    m = _RAT.fullmatch(value)
    if m is None:
        raise InputError("%s: %r is not of the form -?p or -?p/q with ASCII digits, q>0" % (where, value[:60]))
    sign, num, den = m.group(1), m.group(2), m.group(3)
    if len(num) > MAX_DIGITS or (den is not None and len(den) > MAX_DIGITS):
        raise InputError("%s: numerator/denominator longer than %d digits" % (where, MAX_DIGITS))
    n = int(num)
    d = int(den) if den is not None else 1
    if d <= 0:                         # impossible by the pattern; kept as a guard
        raise InputError("%s: nonpositive denominator" % where)
    return Fraction(-n if sign else n, d)


def load_candidate(raw, allow_extra_keys=False):
    """Return (L, squares, notes) or raise InputError."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise InputError("input is not valid UTF-8: %s" % exc)
    try:
        data = json.loads(text, object_pairs_hook=_pairs_no_duplicates,
                          parse_float=_no_float, parse_constant=_no_constant)
    except InputError:
        raise
    except RecursionError:
        raise InputError("JSON nesting too deep")
    except ValueError as exc:          # includes JSONDecodeError, int-size limits
        raise InputError("malformed JSON: %s" % str(exc)[:200])
    if type(data) is not dict:
        raise InputError("top level must be a JSON object")
    for key in ("L", "squares"):
        if key not in data:
            raise InputError("missing top-level key %r" % key)
    notes = {"ignored_top_level_keys": sorted(k for k in data if k not in ("L", "squares"))}
    L = parse_rational(data["L"], "L")
    if L <= 0:
        raise InputError("L must be positive")
    rows = data["squares"]
    if type(rows) is not list:
        raise InputError("'squares' must be a list")
    if len(rows) != N_SQUARES:
        raise InputError("exactly %d squares required, got %d" % (N_SQUARES, len(rows)))
    squares = []
    ignored = set()
    for k, row in enumerate(rows):
        if type(row) is not dict:
            raise InputError("square %d is not a JSON object" % k)
        for key in REQUIRED_KEYS:
            if key not in row:
                raise InputError("square %d: missing key %r" % (k, key))
        for key in row:
            if key in REQUIRED_KEYS:
                continue
            if key in METADATA_KEYS or allow_extra_keys:
                ignored.add(key)
            else:
                raise InputError("square %d: unexpected key %r (use --allow-extra-keys to ignore)" % (k, key[:40]))
        x, y, c, s = (parse_rational(row[key], "square %d %s" % (k, key)) for key in REQUIRED_KEYS)
        if c * c + s * s != 1:
            raise InputError("square %d: cos^2+sin^2 = %s, not exactly 1" % (k, c * c + s * s))
        squares.append((x, y, c, s))
    notes["ignored_square_keys"] = sorted(ignored)
    return L, squares, notes


# ---------------------------------------------------------------- geometry --
# Square k: centre a=(x,y), orthonormal u=(c,s), v=(-s,c).  Its projection on a
# direction n is the closed interval a.n +- h(n), h(n) = (|u.n| + |v.n|)/2.

def dot(p, q):
    return p[0] * q[0] + p[1] * q[1]


def frames(q):
    x, y, c, s = q
    return (x, y), (c, s), (-s, c)


def half_width(q, n):
    _, u, v = frames(q)
    return (abs(dot(u, n)) + abs(dot(v, n))) / 2


def vertices(q):
    (x, y), u, v = frames(q)
    out = []
    for e, d in ((-1, -1), (1, -1), (1, 1), (-1, 1)):   # counter-clockwise order
        out.append((x + (e * u[0] + d * v[0]) / 2, y + (e * u[1] + d * v[1]) / 2))
    return out


def strictly_inside(q, z):
    a, u, v = frames(q)
    d = (z[0] - a[0], z[1] - a[1])
    return abs(dot(d, u)) < Fraction(1, 2) and abs(dot(d, v)) < Fraction(1, 2)


def closed_inside(q, z):
    a, u, v = frames(q)
    d = (z[0] - a[0], z[1] - a[1])
    return abs(dot(d, u)) <= Fraction(1, 2) and abs(dot(d, v)) <= Fraction(1, 2)


def wall_check(k, q, L):
    """Support-function margins, cross-checked exactly against the 4 vertices."""
    (x, y), u, v = frames(q)
    w = (abs(u[0]) + abs(u[1])) / 2        # h(e1) = h(e2) = (|c|+|s|)/2
    margins = {"left": x - w, "right": L - x - w, "bottom": y - w, "top": L - y - w}
    P = vertices(q)
    vm = {"left": min(p[0] for p in P), "right": L - max(p[0] for p in P),
          "bottom": min(p[1] for p in P), "top": L - max(p[1] for p in P)}
    if vm != margins:
        raise InternalInconsistency("square %d: vertex and support margins differ" % k)
    violations = []
    for side, m in margins.items():
        if m < 0:
            coord = 0 if side in ("left", "right") else 1
            if side in ("left", "bottom"):
                bad = min(P, key=lambda p: p[coord])
                ok = bad[coord] < 0
            else:
                bad = max(P, key=lambda p: p[coord])
                ok = bad[coord] > L
            if not ok or not closed_inside(q, bad):
                raise InternalInconsistency("square %d: wall witness failed" % k)
            violations.append({"type": "wall", "square": k, "side": side, "margin": str(m),
                               "witness_vertex_of_square_outside_box": [str(bad[0]), str(bad[1])]})
    return margins, violations


def pair_gaps(qi, qj):
    """Gaps on the 4 edge normals; gap >= 0 means weak separation on that axis."""
    ai, ui, vi = frames(qi)
    aj, uj, vj = frames(qj)
    d = (aj[0] - ai[0], aj[1] - ai[1])
    Pi, Pj = vertices(qi), vertices(qj)
    out = []
    for owner, name, n in (("i", "u", ui), ("i", "v", vi), ("j", "u", uj), ("j", "v", vj)):
        gap = abs(dot(d, n)) - half_width(qi, n) - half_width(qj, n)
        pi = [dot(p, n) for p in Pi]
        pj = [dot(p, n) for p in Pj]
        gap2 = max(min(pj) - max(pi), min(pi) - max(pj))      # both orders
        if gap != gap2:
            raise InternalInconsistency("support and vertex projections differ")
        out.append((gap, owner, name))
    return out


def clip(poly, q):
    """Sutherland-Hodgman: poly intersected with the closed square q (exact)."""
    a, u, v = frames(q)
    half = Fraction(1, 2)
    for n, sgn in ((u, 1), (u, -1), (v, 1), (v, -1)):
        def f(p):
            return half - sgn * dot((p[0] - a[0], p[1] - a[1]), n)
        out = []
        m = len(poly)
        for idx in range(m):
            P, Qp = poly[idx], poly[(idx + 1) % m]
            fp, fq = f(P), f(Qp)
            if fp >= 0:
                out.append(P)
            if (fp > 0 and fq < 0) or (fp < 0 and fq > 0):
                t = fp / (fp - fq)
                out.append((P[0] + t * (Qp[0] - P[0]), P[1] + t * (Qp[1] - P[1])))
        poly = out
        if not poly:
            break
    distinct = []
    for p in poly:
        if p not in distinct:
            distinct.append(p)
    return distinct


def overlap_witness(qi, qj):
    """Exact point in int(Q_i) and int(Q_j), or None."""
    C = clip(vertices(qi), qj)
    if len(C) < 3:
        return None
    area2 = sum(C[k][0] * C[(k + 1) % len(C)][1] - C[(k + 1) % len(C)][0] * C[k][1]
                for k in range(len(C)))
    if area2 == 0:
        return None
    z = (sum(p[0] for p in C) / len(C), sum(p[1] for p in C) / len(C))
    if strictly_inside(qi, z) and strictly_inside(qj, z):
        return z
    return None


def check_geometry(L, squares, want_witnesses=False):
    violations = []
    wall_min = None
    for k, q in enumerate(squares):
        margins, bad = wall_check(k, q, L)
        violations += bad
        m = min(margins.values())
        wall_min = m if wall_min is None else min(wall_min, m)
    tight = None
    pair_witnesses = []
    pairs = 0
    for i in range(N_SQUARES):
        for j in range(i + 1, N_SQUARES):
            pairs += 1
            gaps = pair_gaps(squares[i], squares[j])
            best = max(gaps, key=lambda g: g[0])
            witness = overlap_witness(squares[i], squares[j])
            if best[0] >= 0:
                if witness is not None:
                    raise InternalInconsistency("pair %d,%d separated yet overlap witness found" % (i, j))
                if tight is None or best[0] < tight[0]:
                    tight = (best[0], i, j)
                if want_witnesses:
                    pair_witnesses.append({"pair": [i, j], "axis": best[2] + "_" + (str(i) if best[1] == "i" else str(j)),
                                           "gap": str(best[0])})
            else:
                if witness is None:
                    raise InternalInconsistency("pair %d,%d: no separating axis but no overlap witness" % (i, j))
                violations.append({"type": "overlap", "pair": [i, j], "best_gap": str(best[0]),
                                   "witness_point_in_both_interiors": [str(witness[0]), str(witness[1])]})
    return {"violations": violations, "pairs_checked": pairs, "vertices_checked": 4 * len(squares),
            "minimum_wall_margin": str(wall_min),
            "tightest_separated_pair": None if tight is None else {"pair": [tight[1], tight[2]], "gap": str(tight[0])},
            "pair_witnesses": pair_witnesses if want_witnesses else None}


# ------------------------------------------------------ Sturm comparator --

def _trim(p):                      # ascending coefficient lists
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def _primitive_positive(p):
    """Positive rational multiple of p with coprime integer coefficients."""
    den = 1
    for c in p:
        den = den * c.denominator // gcd(den, c.denominator)
    ints = [int(c * den) for c in p]
    g = 0
    for c in ints:
        g = gcd(g, c)
    return [c // g for c in ints]


def _rem(a, b):
    a = [Fraction(c) for c in a]
    while len(a) >= len(b):
        f = a[-1] / b[-1]
        off = len(a) - len(b)
        for k, c in enumerate(b):
            a[off + k] -= f * c
        a = _trim(a)
        if not a:
            break
    return a


def sturm_chain(desc):
    p0 = _trim(list(reversed([int(c) for c in desc])))
    if len(p0) < 2:
        raise InternalInconsistency("reference polynomial must be nonconstant")
    chain = [p0, [k * p0[k] for k in range(1, len(p0))]]
    while True:
        r = _rem(chain[-2], chain[-1])
        if not r:
            break
        chain.append(_primitive_positive([-c for c in r]))
    return chain


def sign_at(p, x):
    """Sign of the integer polynomial p (ascending) at rational x, exactly."""
    a, b = x.numerator, x.denominator     # b > 0: b^deg * p(a/b) has p's sign
    n = len(p) - 1
    tot = 0
    apow, bpow = 1, b ** n
    for c in p:
        tot += c * apow * bpow
        apow *= a
        bpow //= b
    return (tot > 0) - (tot < 0)


def variations(chain, x):
    signs = [s for s in (sign_at(p, x) for p in chain) if s != 0]
    return sum(1 for s, t in zip(signs, signs[1:]) if s != t)


class Reference:
    """Algebraic number = unique root of desc in the open interval (lo, hi)."""

    def __init__(self, desc, lo, hi, name):
        self.desc, self.lo, self.hi, self.name = tuple(desc), Fraction(lo), Fraction(hi), name
        self.chain = sturm_chain(self.desc)
        p = self.chain[0]
        if not self.lo < self.hi:
            raise InternalInconsistency("empty bracket")
        self.s_lo, self.s_hi = sign_at(p, self.lo), sign_at(p, self.hi)
        if self.s_lo == 0 or self.s_hi == 0:
            raise InternalInconsistency("bracket endpoint is a root")
        if variations(self.chain, self.lo) - variations(self.chain, self.hi) != 1:
            raise InternalInconsistency("bracket does not isolate exactly one real root")
        if len(self.chain[-1]) != 1:
            raise InternalInconsistency("polynomial not square-free; simple-root test unavailable")
        if self.s_lo == self.s_hi:
            raise InternalInconsistency("no sign change across the isolated simple root")

    def compare(self, x):
        """'less' if x < root, 'greater' if x > root, 'equal' if x == root."""
        x = Fraction(x)
        if x <= self.lo:
            return "less"
        if x >= self.hi:
            return "greater"
        s = sign_at(self.chain[0], x)
        if s == 0:
            return "equal"
        by_count = "greater" if variations(self.chain, self.lo) - variations(self.chain, x) == 1 else "less"
        by_sign = "less" if s == self.s_lo else "greater"
        if by_count != by_sign:
            raise InternalInconsistency("Sturm count and sign test disagree at %s" % x)
        return by_count


def reference_U():
    return Reference(PL_DESC, U_LO, U_HI, "U (E1 side; degree-18 root in (9351/2000, 11689/2500))")


# -------------------------------------------------------------- driver --

def _self_sha256():
    try:
        with open(__file__, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        return None


def run(*args, **kwargs):
    """Return (exit_code, report_dict).  Never raises.

    Repair R-A' (resolve/adversary-admit-f0): parsing always runs under the
    interpreter's DEFAULT int<->str digit limit (4300 >= MAX_DIGITS), whatever
    the environment or an earlier call set; _run lifts the limit (0) after
    parsing; the caller's limit is restored on return."""
    saved = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(sys.int_info.default_max_str_digits)
    try:
        return _run(*args, **kwargs)
    except Exception as exc:           # hardening: run() never raises
        return 2, {"status": "INTERNAL_ERROR", "error": type(exc).__name__}
    finally:
        sys.set_int_max_str_digits(saved)


def _run(raw, require_improvement=False, want_witnesses=False, allow_extra_keys=False, reference=None):
    out = {"checker": "admit_indep.py (Team A 20260923-03; repair R2 of resolve/adversary-admit-f0)", "checker_sha256": _self_sha256(),
           "input_sha256": hashlib.sha256(raw).hexdigest()}
    try:
        L, squares, notes = load_candidate(raw, allow_extra_keys)
    except InputError as exc:
        out.update(status="INPUT_REJECTED", error=str(exc))
        return 2, out
    except Exception as exc:            # defensive: anything unexpected is invalid input
        out.update(status="INPUT_REJECTED", error="%s: %s" % (type(exc).__name__, str(exc)[:200]))
        return 2, out
    out.update(notes)
    sys.set_int_max_str_digits(0)      # R-A: no int->str limit after parsing (restored by run)
    out["L"] = str(L)
    try:
        ref = reference if reference is not None else reference_U()
        cmp = ref.compare(L)
        geo = check_geometry(L, squares, want_witnesses)
    except InternalInconsistency as exc:
        out.update(status="INTERNAL_INCONSISTENCY", error=str(exc))
        return 2, out
    except Exception as exc:
        out.update(status="INTERNAL_ERROR", error="%s: %s" % (type(exc).__name__, str(exc)[:200]))
        return 2, out
    out["reference"] = ref.name
    out["reference_sha256"] = hashlib.sha256(json.dumps(
        [list(ref.desc), str(ref.lo), str(ref.hi)]).encode()).hexdigest()
    out["L_vs_reference"] = cmp
    out["strictly_below_reference"] = (cmp == "less")      # L < U only; says nothing on feasibility
    out["improvement"] = (cmp == "less") and not geo["violations"]   # R-D: feasible AND L < U
    out.update({k: v for k, v in geo.items() if v is not None})
    feasible = not geo["violations"]
    out["feasible"] = feasible
    if not feasible:
        out["status"] = "VIOLATION"
        out["violation_count"] = len(geo["violations"])
        out["violations"] = geo["violations"]      # R-C: every violation is listed
        return 1, out
    if require_improvement and cmp != "less":
        out["status"] = "FEASIBLE_NOT_IMPROVEMENT"
        return 1, out
    out["status"] = "FEASIBLE_AND_IMPROVEMENT" if cmp == "less" else "FEASIBLE"
    out["scope"] = ("Exact geometry of the given rational data only. An improvement verdict "
                    "still needs non-author audit and master acceptance; no lower bound is implied.")
    return 0, out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Independent exact admission checker (17 unit squares).", add_help=False, allow_abbrev=False)
    ap.add_argument("candidate")
    ap.add_argument("--require-improvement", action="store_true",
                    help="exit 0 only if feasible AND L < U exactly")
    ap.add_argument("--witnesses", action="store_true", help="print a separating axis for every pair")
    ap.add_argument("--allow-extra-keys", action="store_true", help="ignore unknown per-square keys")
    ap.add_argument("--quiet", action="store_true", help="print only the status line")
    args = ap.parse_args(argv)
    try:
        with open(args.candidate, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        print(json.dumps({"status": "INPUT_REJECTED", "error": "cannot read file: %s" % exc}))
        return 2
    code, out = run(raw, args.require_improvement, args.witnesses, args.allow_extra_keys)
    if args.quiet:
        print("%s exit=%d L=%s vsU=%s" % (out.get("status"), code, out.get("L"), out.get("L_vs_reference")))
    else:
        print(json.dumps(out, indent=1))
    return code


if __name__ == "__main__":
    sys.exit(main())
