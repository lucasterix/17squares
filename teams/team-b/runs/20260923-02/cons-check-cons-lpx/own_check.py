"""Independent exact checker for rational unit-square packings (cons-check-cons-lpx).

Written by the checker; does not import producer code or the master verifier.
Standard library only; exact Fraction arithmetic; no tolerance.

Input format: JSON {"L": q, "squares": [{"x","y","cos","sin"}]*17} with q either
an int or a string "p" / "p/q" (floats and decimals rejected).

Checks, for each candidate:
  (N) cos^2 + sin^2 == 1 exactly for every square (actual unit squares);
  (W) all 68 vertices centre +- u/2 +- v/2 (u=(c,s), v=(-s,c)) lie in [0,L]^2,
      and, as an internal cross-check, the axis half-extent form
      x +- (|c|+|s|)/2 in [0,L] agrees;
  (P) every pair has a weakly separating axis among the four edge normals
      u_i, v_i, u_j, v_j, using centre projections and half-widths
      h_k(n) = (|n.u_k| + |n.v_k|)/2  (n is a unit vector by (N));
      gap(n) = |n.(p_i-p_j)| - h_i(n) - h_j(n) >= 0 means disjoint interiors
      (contact allowed);
  (U) comparison of L with U = unique root of the archived degree-18 polynomial
      in the open interval (lo, hi) of reference_U.json. Uniqueness is proved
      here with an own Sturm-chain count; comparison then uses the sign of
      p(L) against the sign of p(hi) (valid because the unique root is simple:
      p(lo), p(hi) have opposite signs, checked).

Usage: python own_check.py OUT.jsonl CAND.json [CAND.json ...]
       python own_check.py OUT.jsonl @LISTFILE
Each output line: path, sha256 of input bytes, L, verdict, margins, comparison.
"""
import hashlib
import json
import re
import sys
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
_RAT = re.compile(r'^-?[0-9]+(/[0-9]*[1-9][0-9]*)?$')


def q(v):
    if isinstance(v, bool):
        raise ValueError('bool is not a rational')
    if isinstance(v, int):
        return Q(v)
    if isinstance(v, str) and _RAT.match(v):
        r = Q(v)
        if '/' in v and int(v.split('/')[1]) <= 0:
            raise ValueError('nonpositive denominator')
        return r
    raise ValueError('non-rational value %r' % (v,))


# ---------------- polynomial utilities (coefficients low -> high) -------------
def pnorm(a):
    a = list(a)
    while a and a[-1] == 0:
        a.pop()
    return a


def peval(a, x):
    acc = Q(0)
    for c in reversed(a):
        acc = acc * x + c
    return acc


def pmod(a, b):
    a = pnorm(a)
    b = pnorm(b)
    db = len(b) - 1
    lead = b[-1]
    while len(a) - 1 >= db and a:
        k = len(a) - 1 - db
        f = a[-1] / lead
        for i in range(len(b)):
            a[i + k] -= f * b[i]
        a.pop()  # leading term cancels exactly
        a = pnorm(a)
    return a


def sturm_chain(p):
    p = pnorm([Q(c) for c in p])
    dp = pnorm([i * p[i] for i in range(1, len(p))])
    chain = [p, dp]
    while True:
        r = pmod(chain[-2], chain[-1])
        if not r:
            break
        chain.append([-c for c in r])
    return chain


def sign_changes(chain, x):
    s = [peval(f, x) for f in chain]
    s = [v for v in s if v != 0]
    return sum(1 for a, b in zip(s, s[1:]) if (a > 0) != (b > 0))


class RefU:
    def __init__(self, path):
        d = json.loads(Path(path).read_text(encoding='utf-8'))
        desc = [q(c) if isinstance(c, str) else Q(c) for c in d['coefficients_descending']]
        self.p = list(reversed(desc))
        self.lo, self.hi = (q(v) for v in d['isolating_interval'])
        assert self.lo < self.hi
        plo, phi = peval(self.p, self.lo), peval(self.p, self.hi)
        assert plo != 0 and phi != 0, 'endpoint is a root'
        assert (plo > 0) != (phi > 0), 'no sign change on the isolating interval'
        ch = sturm_chain(self.p)
        n = sign_changes(ch, self.lo) - sign_changes(ch, self.hi)
        assert n == 1, 'Sturm count %d != 1' % n
        self.sign_hi = phi > 0
        self.sturm_roots = n

    def compare(self, L):
        if L <= self.lo:
            return 'less'
        if L >= self.hi:
            return 'greater'
        v = peval(self.p, L)
        if v == 0:
            return 'equal'
        return 'greater' if (v > 0) == self.sign_hi else 'less'


# ---------------- geometry -------------------------------------------------------
def check(data, ref):
    L = q(data['L'])
    sq = data['squares']
    if not isinstance(sq, list) or len(sq) != 17:
        return {'verdict': 'INPUT_REJECTED', 'why': 'need 17 squares'}
    if L <= 0:
        return {'verdict': 'INPUT_REJECTED', 'why': 'L<=0'}
    S = []
    for k, r in enumerate(sq):
        x, y, c, s = q(r['x']), q(r['y']), q(r['cos']), q(r['sin'])
        if c * c + s * s != 1:
            return {'verdict': 'NOT_UNIT', 'square': k}
        S.append((x, y, c, s))
    half = Q(1, 2)
    wall_min = None
    for k, (x, y, c, s) in enumerate(S):
        ux, uy, vx, vy = c * half, s * half, -s * half, c * half
        for ea in (-1, 1):
            for eb in (-1, 1):
                px = x + ea * ux + eb * vx
                py = y + ea * uy + eb * vy
                m = min(px, py, L - px, L - py)
                wall_min = m if wall_min is None else min(wall_min, m)
                if m < 0:
                    return {'verdict': 'WALL_FAIL', 'square': k, 'margin': str(m), 'L': str(L)}
        hx = (abs(c) + abs(s)) * half
        m2 = min(x - hx, y - hx, L - x - hx, L - y - hx)
        if m2 < 0:
            return {'verdict': 'WALL_FAIL_INTERNAL_DISAGREE', 'square': k}
    min_gap = None
    tight_pairs = 0
    for i in range(17):
        xi, yi, ci, si = S[i]
        for j in range(i + 1, 17):
            xj, yj, cj, sj = S[j]
            dx, dy = xi - xj, yi - yj
            best = None
            for (nx, ny) in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                hi_ = (abs(nx * ci + ny * si) + abs(-nx * si + ny * ci)) * half
                hj_ = (abs(nx * cj + ny * sj) + abs(-nx * sj + ny * cj)) * half
                g = abs(nx * dx + ny * dy) - hi_ - hj_
                if best is None or g > best:
                    best = g
            if best < 0:
                return {'verdict': 'OVERLAP', 'pair': [i, j], 'best_gap': str(best), 'L': str(L)}
            if best == 0:
                tight_pairs += 1
            min_gap = best if min_gap is None else min(min_gap, best)
    cmpU = ref.compare(L)
    return {'verdict': 'ADMISSIBLE', 'L': str(L), 'L_float': float(L),
            'min_wall_margin': str(wall_min), 'min_pair_gap': str(min_gap),
            'tight_pairs': tight_pairs, 'compare_U': cmpU,
            'L_minus_U_sign': {'less': -1, 'equal': 0, 'greater': 1}[cmpU]}


def main(argv):
    out = argv[1]
    cands = []
    for a in argv[2:]:
        if a.startswith('@'):
            cands += [ln.strip() for ln in Path(a[1:]).read_text(encoding='utf-8').splitlines() if ln.strip()]
        else:
            cands.append(a)
    ref = RefU(HERE / 'inputs' / 'reference_U.json')
    with open(out, 'w', encoding='utf-8', newline='\n') as fo:
        for c in cands:
            raw = Path(c).read_bytes()
            rec = {'path': c.replace('\\', '/'), 'sha256': hashlib.sha256(raw).hexdigest()}
            try:
                rec.update(check(json.loads(raw), ref))
            except (ValueError, KeyError, TypeError) as e:
                rec.update({'verdict': 'INPUT_REJECTED', 'why': str(e)})
            fo.write(json.dumps(rec) + '\n')
            fo.flush()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
