"""Independent exact checker for rational 17-unit-square packings (cons-check-cons-assembly).

Written by the non-author checker; does not import producer or master code.

Input format (CANDIDATE_FORMAT.md at ba22bc4): {"L": q, "squares": [{"x","y","cos","sin"} x 17]},
values are ints or "p/q" strings.  Squares are closed unit squares with centre (x,y) and
edge directions u=(c,s), v=(-s,c).  Boundary contact is allowed, interiors must be disjoint.

Checks (all in fractions.Fraction, no tolerance):
  * c^2+s^2 == 1 exactly; also reports the half-angle tangent t = s/(1+c) (rational) and
    re-derives c=(1-t^2)/(1+t^2), s=2t/(1+t^2) as a consistency check (when c != -1).
  * containment: every one of the 68 vertices a + (e*u + d*v)/2, e,d in {-1,1}, satisfies
    0 <= x,y <= L.
  * disjoint interiors: for each of the 136 pairs, on the four unit edge normals
    u_i, v_i, u_j, v_j, gap(n) = |n.(a_j-a_i)| - (h_i(n)+h_j(n)) with support half-width
    h_k(n) = (|n.u_k| + |n.v_k|)/2 (support-function form; exact because |u|=|v|=1).
    Pair accepted iff max over the four axes of gap(n) >= 0 (weak separation = touching allowed).
    As an internal cross-check the same gap is recomputed from explicit vertex projections
    (min/max) and must agree exactly.
  * comparison with U: U is the unique root in (9351/2000, 11689/2500) of the degree-18
    polynomial PL_c read from the committed bytes of archive/legacy_workspace/root_exact3.py.
    Root uniqueness is proved here by the Vincent/Descartes test (one sign variation of
    (1+y)^18 p((lo+hi*y)/(1+y))) -- a different method from the master's Sturm sequence.
    Then L vs U follows from the sign of p(L) against the sign of p(lo).

Usage:  python check_exact.py OUT.json FILE1.exact.json [FILE2 ...]
Writes OUT.json (newline='\\n') and prints a one-line summary per file.
"""
import ast
import hashlib
import json
import re
import subprocess
import sys
from fractions import Fraction as Q
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
LO, HI = Q(9351, 2000), Q(11689, 2500)


def parse_rat(v):
    if isinstance(v, bool):
        raise ValueError('bool not allowed')
    if isinstance(v, int):
        return Q(v)
    if isinstance(v, str) and re.fullmatch(r'-?[0-9]+(/[0-9]+)?', v):
        if '/' in v:
            n, d = v.split('/')
            if int(d) <= 0:
                raise ValueError('nonpositive denominator')
            return Q(int(n), int(d))
        return Q(int(v))
    raise ValueError('non-rational entry %r' % (v,))


def load_poly():
    src = subprocess.run(['git', '-C', str(REPO), 'show', 'HEAD:archive/legacy_workspace/root_exact3.py'],
                         capture_output=True, check=True).stdout
    sha = hashlib.sha256(src).hexdigest()
    m = re.search(rb'PL_c\s*=\s*(\[[^\]]*\])', src)
    coeffs = ast.literal_eval(m.group(1).decode())
    assert len(coeffs) == 19
    return [Q(c) for c in coeffs], sha  # descending


def peval(desc, x):
    r = Q(0)
    for c in desc:
        r = r * x + c
    return r


def pmul(a, b):  # ascending coefficient lists
    out = [Q(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out


def ppow(a, k):
    r = [Q(1)]
    for _ in range(k):
        r = pmul(r, a)
    return r


def vincent_count(desc, lo, hi):
    """Sign variations of (1+y)^n p((lo+hi y)/(1+y)); 1 variation => exactly one root in (lo,hi)."""
    n = len(desc) - 1
    asc = list(reversed(desc))
    total = [Q(0)] * (n + 1)
    for k, a in enumerate(asc):
        if a == 0:
            continue
        term = pmul(ppow([lo, hi], k), ppow([Q(1), Q(1)], n - k))
        for i, t in enumerate(term):
            total[i] += a * t
    signs = [1 if t > 0 else -1 for t in total if t != 0]
    return sum(1 for a, b in zip(signs, signs[1:]) if a != b)


POLY, POLY_SHA = load_poly()
assert peval(POLY, LO) != 0 and peval(POLY, HI) != 0
assert (peval(POLY, LO) > 0) != (peval(POLY, HI) > 0)
VAR = vincent_count(POLY, LO, HI)
assert VAR == 1, 'Vincent test inconclusive: %d variations' % VAR
SIGN_LO = peval(POLY, LO) > 0


def compare_U(L):
    if L <= LO:
        return 'less'
    if L >= HI:
        return 'greater'
    v = peval(POLY, L)
    if v == 0:
        return 'equal'
    return 'less' if (v > 0) == SIGN_LO else 'greater'


def U_decimal(digits=25):
    lo, hi = LO, HI
    while hi - lo > Q(1, 10 ** (digits + 2)):
        mid = (lo + hi) / 2
        if (peval(POLY, mid) > 0) == SIGN_LO:
            lo = mid
        else:
            hi = mid
    return lo, hi


def verts(sq):
    x, y, c, s = sq
    return [(x + (e * c - d * s) / 2, y + (e * s + d * c) / 2) for e in (-1, 1) for d in (-1, 1)]


def check(path):
    raw = Path(path).read_bytes()
    d = json.loads(raw)
    res = {'file': str(path).replace('\\', '/'), 'sha256': hashlib.sha256(raw).hexdigest()}
    L = parse_rat(d['L'])
    sqs = d['squares']
    assert len(sqs) == 17, 'need 17 squares'
    S = []
    for r in sqs:
        x, y, c, s = (parse_rat(r[k]) for k in ('x', 'y', 'cos', 'sin'))
        if c * c + s * s != 1:
            res['feasible'] = False
            res['reason'] = 'norm'
            return res
        if c != -1:
            t = s / (1 + c)
            assert (1 - t * t) / (1 + t * t) == c and 2 * t / (1 + t * t) == s
        S.append((x, y, c, s))
    res['L'] = str(L)
    res['L_float'] = float(L)
    # containment
    wmin = None
    for i, sq in enumerate(S):
        for (vx, vy) in verts(sq):
            m = min(vx, vy, L - vx, L - vy)
            wmin = m if wmin is None else min(wmin, m)
    res['min_wall_margin'] = str(wmin)
    res['min_wall_margin_float'] = float(wmin)
    # pairs
    pmin = None
    touching = 0
    worst = None
    for i in range(17):
        for j in range(i + 1, 17):
            xi, yi, ci, si = S[i]
            xj, yj, cj, sj = S[j]
            dx, dy = xj - xi, yj - yi
            Vi, Vj = verts(S[i]), verts(S[j])
            best = None
            for (nx, ny) in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                hi_ = (abs(nx * ci + ny * si) + abs(-nx * si + ny * ci)) / 2
                hj_ = (abs(nx * cj + ny * sj) + abs(-nx * sj + ny * cj)) / 2
                g = abs(nx * dx + ny * dy) - (hi_ + hj_)
                pa = [nx * vx + ny * vy for vx, vy in Vi]
                pb = [nx * vx + ny * vy for vx, vy in Vj]
                g2 = max(min(pb) - max(pa), min(pa) - max(pb))
                assert g == g2, 'kernel mismatch'
                best = g if best is None else max(best, g)
            if best == 0:
                touching += 1
            if pmin is None or best < pmin:
                pmin, worst = best, (i, j)
    res['min_pair_best_gap'] = str(pmin)
    res['min_pair_best_gap_float'] = float(pmin)
    res['min_pair'] = list(worst)
    res['pairs_touching_exactly'] = touching
    res['feasible'] = (wmin >= 0) and (pmin >= 0)
    res['strict_margins'] = (wmin > 0) and (pmin > 0)
    res['compare_U'] = compare_U(L)
    return res


def main():
    out = Path(sys.argv[1])
    files = sys.argv[2:]
    ulo, uhi = U_decimal(25)
    results = []
    for f in files:
        r = check(f)
        if 'L' in r:
            r['L_minus_U_lower_float'] = float(Q(r['L']) - uhi)
        results.append(r)
        print('%-60s feasible=%s strict=%s cmpU=%s L=%s minwall=%.3e minpair=%.3e touch=%d' % (
            r['file'][-60:], r['feasible'], r.get('strict_margins'), r.get('compare_U'), r.get('L'),
            r.get('min_wall_margin_float', float('nan')), r.get('min_pair_best_gap_float', float('nan')),
            r.get('pairs_touching_exactly', -1)))
    summary = {
        'checker': 'cons-check-cons-assembly/check_exact.py (independent; support-function SAT + vertex cross-check)',
        'poly_source': 'git show HEAD:archive/legacy_workspace/root_exact3.py (PL_c)',
        'poly_source_sha256': POLY_SHA,
        'isolating_interval': [str(LO), str(HI)],
        'vincent_sign_variations': VAR,
        'U_bracket_1e-27': [str(ulo), str(uhi)],
        'U_float': float(ulo),
        'n_files': len(results),
        'all_feasible': all(r['feasible'] for r in results),
        'any_below_U': any(r.get('compare_U') == 'less' for r in results),
        'results': results,
    }
    with open(out, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(summary, fh, indent=1)
        fh.write('\n')
    print('all_feasible=%s any_below_U=%s n=%d U~%.15f' % (summary['all_feasible'], summary['any_below_U'],
                                                          len(results), float(ulo)))


if __name__ == '__main__':
    main()
