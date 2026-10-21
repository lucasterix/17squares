#!/opt/homebrew/bin/python3
"""rc1-audit, item 3: the reference U, checked with OWN exact arithmetic (stdlib only).

Author: Team A run 20260923-03 worker rc1-audit (not an author of RC1, reference_U.json,
the archived E1 construction, or the master prototype verify_rational_packing.py).
No producer code is imported or executed here.  Inputs are read read-only:
  * git show 00050cf:research/master/open-search-20260923/reference_U.json
  * archive/legacy_workspace/root_exact2.py, root_exact3.py, SOLUTION.tex (worktree files,
    whose sha256 are compared with the git blobs at 00050cf)
  * teams/team-a/runs/20260923-01/e1-exact-at-U/e1_exact_verify.py (P_L list only, parsed)

Checks (all exact, fractions.Fraction / int; float() appears only in printed or JSON display fields):
  C1  the P_L coefficient lists in reference_U.json, root_exact3.py, SOLUTION.tex (eq:PL)
      and Team A's e1_exact_verify.py are identical; P_t lists in root_exact2.py,
      root_exact3.py and SOLUTION.tex (eq:Pt) are identical; isolating interval is
      (46755/10000, 46756/10000) = (9351/2000, 11689/2500).
  C2  own Sturm chain for P_t: exactly one root t0 in (3/8, 1/2); endpoints nonzero.
  C3  P_L(L(t)) * (1+2t-t^2)^18 == 0 mod P_t with L = (t+1)(t+5)/(1+2t-t^2), the side
      formula of root_exact2.py / SOLUTION.tex eq:Lcs; hence P_L(L(t0)) = 0.
  C4  rigorous rational enclosure of L(t0) from a 2^-200 bisection interval of t0,
      contained in (9351/2000, 11689/2500).
  C5  own Sturm chain for P_L: exactly one root in the open bracket, P_L nonzero and of
      opposite signs at the ends, chain ends in a nonzero constant (P_L squarefree).
      Hence the unique root of P_L in the bracket IS L(t0) = U.
  C6  rational-root test: no rational number in the bracket is a root of P_L, so a
      rational side can never be "equal" to U.
  C7  comparator: sign-based decision (different algorithm from the producer's
      Sturm-count comparator) cross-checked against an own Sturm-count decision on a
      list of test rationals below / inside / above the bracket, including decimal
      truncations of U, the bracket endpoints and a point where a Sturm-chain element
      vanishes (zero handling in sign variations).
Exit code 0 iff every check passes.  Output: short text + ref_U_summary.json.
Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/rc1-audit/ref_U_sturm.py
"""
from fractions import Fraction as F
from math import gcd
import hashlib
import json
import os
import re
import subprocess
import sys

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
MASTER = '00050cf'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))

FAILS = []


def check(cond, msg):  # noqa
    print(('PASS ' if cond else 'FAIL ') + msg, flush=True)
    if not cond:
        FAILS.append(msg)
    return cond


def git_show(path):
    return subprocess.run([GIT, '-C', ROOT, 'show', f'{MASTER}:{path}'],
                          check=True, capture_output=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ------------------------------------------------------------------ polynomial arithmetic
# polynomials: lists of ints or Fractions, index = power (low -> high)

def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def padd(p, q):
    n = max(len(p), len(q))
    return trim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)])


def pmul(p, q):
    if not p or not q:
        return []
    out = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                out[i + j] += a * b
    return trim(out)


def pscal(c, p):
    return trim([c * a for a in p])


def prem(p, q):
    """exact remainder of p by q (Fractions)"""
    p = [F(a) for a in trim(p)]
    q = [F(a) for a in trim(q)]
    assert q
    while len(p) >= len(q):
        sh = len(p) - len(q)
        f = p[-1] / q[-1]
        for j, b in enumerate(q):
            p[j + sh] -= f * b
        p = trim(p)
    return p


def peval(p, x):
    r = F(0)
    for a in reversed(p):
        r = r * x + a
    return r


def deriv(p):
    return trim([i * p[i] for i in range(1, len(p))])


def primitive_pos(p):
    """positive rational multiple of p with coprime integer coefficients (sign preserved)"""
    p = [F(a) for a in p]
    den = 1
    for a in p:
        den = den * a.denominator // gcd(den, a.denominator)
    ints = [int(a * den) for a in p]
    g = 0
    for a in ints:
        g = gcd(g, abs(a))
    return [a // g for a in ints]


def sturm_chain(P):
    """p0=P, p1=P', p_{k+1} = -rem(p_{k-1}, p_k), each scaled by a POSITIVE constant."""
    ch = [primitive_pos(P), primitive_pos(deriv(P))]
    while True:
        r = prem(ch[-2], ch[-1])
        if not r:
            break
        ch.append(primitive_pos([-a for a in r]))
    return ch


def sgn(x):
    return (x > 0) - (x < 0)


def variations(ch, x, log=None):
    vals = [sgn(peval(p, x)) for p in ch]
    if log is not None:
        log.append(vals)
    nz = [v for v in vals if v != 0]
    return sum(1 for a, b in zip(nz, nz[1:]) if a != b)


def count_roots_open(ch, a, b):
    """distinct real roots in (a,b), requires P(a)P(b) != 0"""
    assert peval(ch[0], a) != 0 and peval(ch[0], b) != 0
    return variations(ch, a) - variations(ch, b)


def bisect_root(P, a, b, bits):
    """unique simple root in (a,b) with P(a)P(b)<0; returns (lo,hi) of width <= 2^-bits"""
    sa = sgn(peval(P, a))
    assert sa != 0 and sa * sgn(peval(P, b)) < 0
    target = F(1, 2 ** bits)
    while b - a > target:
        m = (a + b) / 2
        sm = sgn(peval(P, m))
        if sm == 0:
            return m, m
        if sm == sa:
            a = m
        else:
            b = m
    return a, b


# ------------------------------------------------------------------ inputs
def parse_int_list(text, name):
    m = re.search(name + r'\s*=\s*\[([^\]]*)\]', text, re.S)
    assert m, name
    return [int(x) for x in re.findall(r'-?\d+', m.group(1))]


def parse_tex_poly(tex, label, var):
    i = tex.index(r'\label{' + label + '}')
    j = tex.index(r'\end{multline}', i)
    body = tex[i:j].split('=', 1)[1]
    body = body.replace('\\\\', ' ').replace('\n', ' ').replace(' ', '').rstrip('.,')
    coeffs = {}
    for sign, c, pw in re.findall(r'([+-]?)(\d*)' + var + r'(?:\^\{?(\d+)\}?)?', body):
        e = int(pw) if pw else 1
        v = int(c) if c else 1
        coeffs[e] = -v if sign == '-' else v
    # constant term: trailing signed integer not followed by the variable
    const = re.findall(r'([+-]\d+)$', body)
    coeffs[0] = int(const[0]) if const else 0
    deg = max(coeffs)
    return [coeffs.get(e, 0) for e in range(deg, -1, -1)]


def main():
    summary = {}
    # ---------------- C1: provenance and coefficient identity
    ref_blob = git_show('research/master/open-search-20260923/reference_U.json')
    summary['reference_U.json_sha256@00050cf'] = sha(ref_blob)
    check(sha(ref_blob) == '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47',
          'reference_U.json blob sha256 equals MANIFEST entry')
    ref = json.loads(ref_blob)
    for rel in ['archive/legacy_workspace/root_exact2.py', 'archive/legacy_workspace/root_exact3.py',
                'archive/legacy_workspace/SOLUTION.tex']:
        wt = open(os.path.join(ROOT, rel), 'rb').read()
        summary[rel + '_sha256'] = sha(wt)
        check(sha(wt) == sha(git_show(rel)), f'{rel}: worktree file equals blob at {MASTER}')
    r3 = open(os.path.join(ROOT, 'archive/legacy_workspace/root_exact3.py')).read()
    r2 = open(os.path.join(ROOT, 'archive/legacy_workspace/root_exact2.py')).read()
    tex = open(os.path.join(ROOT, 'archive/legacy_workspace/SOLUTION.tex')).read()
    e1v = open(os.path.join(ROOT, 'teams/team-a/runs/20260923-01/e1-exact-at-U/e1_exact_verify.py')).read()
    check(sha(r3.encode()) == ref['source_sha256'], 'reference_U.json source_sha256 equals sha256(root_exact3.py)')
    PL_ref = [int(x) for x in ref['coefficients_descending']]
    PL_r3 = parse_int_list(r3, 'PL_c')
    PL_tex = parse_tex_poly(tex, 'eq:PL', 'X')
    PL_e1v = parse_int_list(e1v, 'PLd')
    check(len(PL_ref) == 19 and PL_ref[0] != 0, 'reference P_L has degree 18')
    check(PL_ref == PL_r3, 'P_L: reference_U.json == root_exact3.py PL_c')
    check(PL_ref == PL_tex, 'P_L: reference_U.json == SOLUTION.tex eq:PL (parsed)')
    check(PL_ref == PL_e1v, 'P_L: reference_U.json == Team A e1_exact_verify.py PLd')
    Pt_r2 = parse_int_list(r2, 'Pt_coeffs')
    Pt_r3 = parse_int_list(r3, 'Pt_c')
    Pt_tex = parse_tex_poly(tex, 'eq:Pt', 't')
    check(Pt_r2 == Pt_r3 == Pt_tex and len(Pt_r2) == 19 and Pt_r2[0] == 1,
          'P_t: root_exact2.py == root_exact3.py == SOLUTION.tex eq:Pt, monic degree 18')
    check('L = K(-(t + 1) * (t + 5) / D)' in r2 and 'D = t**2 - 2*t - 1' in r2,
          'root_exact2.py defines the side as L = -(t+1)(t+5)/(t^2-2t-1) in K')
    check(r'L&=\frac{(t+1)(t+5)}{1+2t-t^{2}}' in tex, 'SOLUTION.tex eq:Lcs: L = (t+1)(t+5)/(1+2t-t^2)')
    lo_b, hi_b = F(ref['isolating_interval'][0]), F(ref['isolating_interval'][1])
    check(ref['isolating_interval'] == ['9351/2000', '11689/2500'], 'bracket strings as expected')
    check(lo_b == F(46755, 10000) and hi_b == F(46756, 10000),
          'bracket equals [46755/10000, 46756/10000] of root_exact3.py')
    V = F(11689, 2500)
    check(hi_b == V, 'upper bracket end equals V = 11689/2500')

    PL = list(reversed(PL_ref))          # low -> high
    Pt = list(reversed(Pt_r2))

    # ---------------- C2: t0
    ch_t = sturm_chain(Pt)
    check(len(ch_t[-1]) == 1, 'P_t Sturm chain ends in a nonzero constant (P_t squarefree)')
    a0, b0 = F(3, 8), F(1, 2)
    check(peval(Pt, a0) < 0 < peval(Pt, b0), 'P_t(3/8) < 0 < P_t(1/2)')
    n_t = count_roots_open(ch_t, a0, b0)
    check(n_t == 1, f'P_t has exactly one root in (3/8,1/2) (Sturm: {n_t})')
    tl, th = bisect_root(Pt, a0, b0, 200)
    check(tl < th, 't0 is not rational at the 2^-200 bisection (interval nondegenerate)')

    # ---------------- C3: P_L(L(t0)) = 0
    N = [5, 6, 1]                        # (t+1)(t+5)
    Dp = [1, 2, -1]                      # 1+2t-t^2 = -(t^2-2t-1)
    Npow = [[1]]
    Dpow = [[1]]
    for _ in range(18):
        Npow.append(pmul(Npow[-1], N))
        Dpow.append(pmul(Dpow[-1], Dp))
    R = []
    for k, c in enumerate(PL):
        R = padd(R, pscal(c, pmul(Npow[k], Dpow[18 - k])))
    rem = prem(R, Pt)
    check(rem == [], 'P_L(N/Dp)*Dp^18 == 0 mod P_t, i.e. P_L(L(t)) vanishes in K = Q[t]/(P_t)')
    # Dp(t0) != 0: Dp = 2 - (t-1)^2 >= 1 on [0,1]
    check(peval(Dp, a0) > 0 and peval(Dp, b0) > 0, 'Dp > 0 on [3/8,1/2] (Dp increasing on t<1)')

    # ---------------- C4: enclosure of L(t0)
    # N increasing and positive on t>0; Dp increasing and positive on [0,1)
    Llo = peval(N, tl) / peval(Dp, th)
    Lhi = peval(N, th) / peval(Dp, tl)
    check(lo_b < Llo and Lhi < hi_b, 'L(t0) enclosure lies inside the open bracket')
    summary['L(t0)_enclosure_width_upper_bound'] = str(float(Lhi - Llo))

    # ---------------- C5: P_L root isolation
    ch_L = sturm_chain(PL)
    summary['P_L_sturm_chain_length'] = len(ch_L)
    summary['P_L_sturm_chain_degrees'] = [len(p) - 1 for p in ch_L]
    check(len(ch_L[-1]) == 1, 'P_L Sturm chain ends in a nonzero constant (P_L squarefree)')
    pa, pb = peval(PL, lo_b), peval(PL, hi_b)
    check(pa != 0 and pb != 0 and sgn(pa) != sgn(pb), 'P_L nonzero at both bracket ends, opposite signs')
    summary['sign_P_L_at_lo'] = sgn(pa)
    summary['sign_P_L_at_hi'] = sgn(pb)
    logs = []
    va = variations(ch_L, lo_b, logs)
    vb = variations(ch_L, hi_b, logs)
    check(va - vb == 1, f'P_L has exactly one root in the open bracket (Sturm {va}-{vb})')
    summary['zeros_in_chain_at_bracket_ends'] = [sum(1 for v in row if v == 0) for row in logs]
    # all real roots (information + zero-handling test)
    B = 1 + max(abs(F(c, PL[-1])) for c in PL[:-1])          # Cauchy bound
    n_real = count_roots_open(ch_L, -B, B)
    summary['P_L_real_roots'] = n_real
    Ul, Uh = bisect_root(PL, lo_b, hi_b, 200)
    check(Ul < Uh and Ul <= Lhi and Llo <= Uh, 'P_L-bisected U interval (2^-200) meets the L(t0) enclosure')
    summary['U_interval_2^-200'] = [str(Ul), str(Uh)]
    # 45-digit decimal truncation of U, certified by the interval
    scale = 10 ** 45
    dl, dh = (Ul * scale).__floor__(), (Uh * scale).__floor__()
    check(dl == dh, 'U determined to 45 decimals by the certified interval')
    summary['U_trunc_45'] = '%d.%045d' % (dl // scale, dl % scale)

    # ---------------- C6: rational-root test inside the bracket
    lead = abs(PL_ref[0])
    divs = [d for d in range(1, lead + 1) if lead % d == 0]
    hits = []
    for q in divs:
        p = (lo_b * q).__floor__() + 1
        while F(p, q) < hi_b:
            if peval(PL, F(p, q)) == 0:
                hits.append(F(p, q))
            p += 1
    check(hits == [], f'no rational root of P_L in the bracket (divisors of {lead}: {divs})')

    # ---------------- C7: comparator(s)
    sa = sgn(pa)

    def cmp_sign(r):
        """own sign-based comparator: 'less' iff r < U, 'greater' iff r > U"""
        r = F(r)
        if r <= lo_b:
            return 'less'
        if r >= hi_b:
            return 'greater'
        v = sgn(peval(PL, r))
        if v == 0:
            return 'equal'
        return 'less' if v == sa else 'greater'

    def cmp_sturm(r):
        """own Sturm-count comparator on (lo_b, r]"""
        r = F(r)
        if r <= lo_b:
            return 'less'
        if r >= hi_b:
            return 'greater'
        if peval(PL, r) == 0:
            return 'equal'
        k = variations(ch_L, lo_b) - variations(ch_L, r)
        assert k in (0, 1)
        return 'greater' if k == 1 else 'less'

    Udec60 = '4.675530093604550951634111270483146648767143855015879695416889'
    tests = [
        ('73/16 (L1 bound)', F(73, 16), 'less'),
        ('4', F(4), 'less'),
        ('lo bracket 9351/2000', lo_b, 'less'),
        ('hi bracket = V', hi_b, 'greater'),
        ('V + 1/10^9', V + F(1, 10 ** 9), 'greater'),
        ('5', F(5), 'greater'),
        ('Ul (2^-200 lower end)', Ul, 'less'),
        ('Uh (2^-200 upper end)', Uh, 'greater'),
        ('Llo (L(t0) lower enclosure)', Llo, 'less'),
        ('Lhi (L(t0) upper enclosure)', Lhi, 'greater'),
        ('trunc15 4.67553009360455', F('4.67553009360455'), 'less'),
        ('trunc15+1ulp 4.67553009360456', F('4.67553009360456'), 'greater'),
        ('SOLUTION.tex 60-digit decimal', F(Udec60), None),
        ('candidate_data.json L (59 decimals)', F('4.67553009360455095163411127048314664876714385501587969541689'), None),
        ('midpoint of bracket', (lo_b + hi_b) / 2, None),
    ]
    # a point where an intermediate Sturm element vanishes (degree-1 element's rational root)
    for k, p in enumerate(ch_L):
        if len(p) == 2:
            z = F(-p[0], p[1])
            tests.append((f'root of Sturm element p{k} (degree 1): {float(z):.6g}', z, None))
    results = []
    for name, r, expect in tests:
        a = cmp_sign(r)
        b = cmp_sturm(r)
        ok = (a == b) and (expect is None or a == expect)
        check(ok, f'comparator {name}: sign-based={a}, sturm-count={b}' + (f', expected {expect}' if expect else ''))
        results.append({'name': name, 'r': str(r) if r.denominator < 10 ** 70 else 'long', 'sign': a, 'sturm': b})
    summary['comparator_tests'] = results

    # zero handling: at a point z where an intermediate chain element vanishes, the Sturm
    # count of ALL real roots <= z must match an independent count via bisected roots.
    roots = []

    def isolate(a, b):
        c = count_roots_open(ch_L, a, b)
        if c == 0:
            return
        if c == 1 and sgn(peval(PL, a)) != sgn(peval(PL, b)):
            roots.append(bisect_root(PL, a, b, 120))
            return
        m = (a + b) / 2
        while peval(PL, m) == 0:        # never happens (no rational roots expected); shift
            m += (b - a) / 7
        isolate(a, m)
        isolate(m, b)

    isolate(-B, B)
    check(len(roots) == n_real, f'isolated all {n_real} real roots of P_L by Sturm subdivision')
    summary['P_L_real_roots_approx'] = [str(round(float(x0), 6)) for x0, _ in roots]
    for k, p in enumerate(ch_L):
        if len(p) == 2:
            z = F(-p[0], p[1])
            log = []
            vz = variations(ch_L, z, log)
            nzero = sum(1 for v in log[0] if v == 0)
            vals = log[0]
            neigh_ok = all(vals[i - 1] * vals[i + 1] < 0 for i in range(1, len(vals) - 1) if vals[i] == 0)
            below = sum(1 for (x0, x1) in roots if x1 < z)
            straddle = [1 for (x0, x1) in roots if x0 <= z <= x1]
            if peval(PL, z) != 0 and not straddle:
                cnt = variations(ch_L, -B) - vz
                check(cnt == below and nzero >= 1 and neigh_ok,
                      f'zero-in-chain test at z={float(z):.6g}: {nzero} zero(s) in chain, '
                      f'neighbours opposite={neigh_ok}, Sturm count {cnt} == bisection count {below}')

    summary['fails'] = FAILS
    with open(os.path.join(HERE, 'ref_U_summary.json'), 'w') as fh:
        json.dump(summary, fh, indent=1)
    print('U (45 decimals, truncated) =', summary['U_trunc_45'])
    print('RESULT:', 'ALL CHECKS PASS' if not FAILS else f'{len(FAILS)} FAILURES')
    return 0 if not FAILS else 1


if __name__ == '__main__':
    sys.exit(main())
