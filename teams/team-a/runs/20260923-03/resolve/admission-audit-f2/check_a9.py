"""Exact checks for the resolution of admission-audit finding A9 (reference pinning).

Team A run 20260923-03, resolver admission-audit-f2.  Standard library only;
Fraction / integer arithmetic for every decision; no floats; no `assert`
(decisions survive python -O, which is nevertheless not used).  Nothing from the
producer program is imported or executed here: the producer file is only READ as
text (ast) to establish what it does.

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/resolve/admission-audit-f2/check_a9.py
Expected last line: "A9 CHECKS: 27 PASS, 0 FAIL".
"""
import ast
import hashlib
import json
import re
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]            # worktree root (.../17squares-team-a)
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
MASTER = '00050cf'
PKG = 'research/master/open-search-20260923/'
AUDIT = ROOT/'teams/team-a/runs/20260923-03/admission-audit'

# The pinned reference, typed in by the resolver from the archived definition
# (checked below against both the archive and the master file, coefficient by coefficient).
PL_DESC = [4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062,
           -18310153596, 32970034584, -18522084588, -93528282146, 350268230564,
           -662986732745, 808819596154, -660388959899, 358189195800, -126167814419,
           26662976550, -2631254953]
LO, HI = F(9351, 2000), F(11689, 2500)
V = F(11689, 2500)
SHA_REF = '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'
SHA_PROG = 'f81c4eabb5a64bf99849250db3e05117586bf17b873157c4ab4af9edc6c4904a'
SHA_ARCH = 'e09308b67947d2812b99c4ea5e6103510505c605efff56b27fda5aba3d688e6a'

RESULTS = []


def check(name, ok, detail=''):
    RESULTS.append((name, bool(ok)))
    print(('PASS ' if ok else 'FAIL ') + name + (': ' + detail if detail else ''))


def git_show(rev_path):
    return subprocess.run([GIT, '-C', str(ROOT), 'show', rev_path], check=True,
                          capture_output=True).stdout


def strict_json(raw):
    def hook(pairs):
        keys = [k for k, _ in pairs]
        if len(keys) != len(set(keys)):
            raise ValueError('duplicate key')
        return dict(pairs)
    return json.loads(raw.decode('utf-8'), object_pairs_hook=hook,
                      parse_float=lambda s: (_ for _ in ()).throw(ValueError('float')))


def rat(v):
    if type(v) is int:
        return F(v)
    if isinstance(v, str) and re.fullmatch(r'-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?', v):
        return F(v)
    raise ValueError('not an exact rational: %r' % (v,))


# ---------------- polynomials over Q (coefficient lists, ascending) ----------------
def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def ev(p, x):
    out = F(0)
    for c in reversed(p):
        out = out*x + c
    return out


def prem(a, b):
    a = trim(a)
    while len(a) >= len(b):
        k, m = len(a)-len(b), a[-1]/b[-1]
        for j, c in enumerate(b):
            a[j+k] -= m*c
        a = trim(a)
    return a


def sturm_chain(p):
    """p0=p, p1=p', p_{k+1} = -rem(p_{k-1}, p_k); stops at the last nonzero term."""
    p = trim([F(c) for c in p])
    seq = [p, trim([i*p[i] for i in range(1, len(p))])]
    while True:
        r = [-c for c in prem(seq[-2], seq[-1])]
        if not r:
            return seq
        seq.append(r)


def var(seq, x):
    s = [1 if v > 0 else -1 for v in (ev(q, x) for q in seq) if v != 0]
    return sum(1 for a, b in zip(s, s[1:]) if a != b)


def accepted(p, lo, hi):
    """The acceptance test of a reference (p, lo, hi): lo<hi, p(lo)p(hi)!=0, V(lo)-V(hi)=1.
    By Sturm's theorem this is equivalent to: exactly one distinct real root of p in (lo, hi)."""
    if not lo < hi or ev(p, lo) == 0 or ev(p, hi) == 0:
        return False
    seq = sturm_chain(p)
    return var(seq, lo) - var(seq, hi) == 1


def compare(p, lo, hi, L):
    """Lemma C comparator: the result for the unique root r of p in (lo, hi)."""
    if L <= lo:
        return 'less'
    if L >= hi:
        return 'greater'
    if ev(p, L) == 0:
        return 'equal'
    seq = sturm_chain(p)
    k = var(seq, lo) - var(seq, L)
    if k not in (0, 1):
        raise RuntimeError('impossible root count')
    # Independent second test: sign change of p on (lo, L] <=> the root lies in (lo, L).
    by_sign = (ev(p, lo) > 0) != (ev(p, L) > 0)
    if by_sign != (k == 1):
        raise RuntimeError('Sturm count and sign test disagree')
    return 'greater' if k == 1 else 'less'


def asc(desc):
    return list(reversed([F(c) for c in desc]))


# ---------------- axis-aligned square admissibility (grid control) ----------------
def axis_grid_admissible(data):
    """Exact admissibility of 17 AXIS-ALIGNED unit squares (cos=1, sin=0 or any quarter turn
    (c,s) in {(+-1,0),(0,+-1)}, which describe the same point set).
    Q_k = [x-1/2, x+1/2] x [y-1/2, y+1/2].  Containment: 1/2 <= x, y <= L-1/2.
    int Q_i and int Q_j meet  <=>  |x_i-x_j| < 1 and |y_i-y_j| < 1 (product of open intervals)."""
    L = rat(data['L'])
    sq = data['squares']
    if len(sq) != 17 or L <= 0:
        return False, 'count/L'
    pts = []
    for q in sq:
        if set(q) != {'x', 'y', 'cos', 'sin'}:
            return False, 'keys'
        x, y, c, s = (rat(q[k]) for k in ('x', 'y', 'cos', 'sin'))
        if (c, s) not in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            return False, 'not axis-aligned'
        if not (F(1, 2) <= x <= L - F(1, 2) and F(1, 2) <= y <= L - F(1, 2)):
            return False, 'wall'
        pts.append((x, y))
    for i in range(17):
        for j in range(i+1, 17):
            if abs(pts[i][0]-pts[j][0]) < 1 and abs(pts[i][1]-pts[j][1]) < 1:
                return False, 'overlap %d %d' % (i, j)
    return True, 'L=%s' % L


def main():
    # ---- 1. The pinned reference at the immutable master commit ----
    ref_raw = git_show('%s:%sreference_U.json' % (MASTER, PKG))
    check('master reference_U.json sha256 = 5442c892...fa47',
          hashlib.sha256(ref_raw).hexdigest() == SHA_REF)
    ref = strict_json(ref_raw)
    check('master reference coefficients == resolver PL_DESC (19 exact integers)',
          [rat(c) for c in ref['coefficients_descending']] == [F(c) for c in PL_DESC])
    check('master reference interval == (9351/2000, 11689/2500)',
          [rat(v) for v in ref['isolating_interval']] == [LO, HI])

    # ---- 2. Agreement with the archived definition of U (ast only, never executed) ----
    arch_path = ROOT/'archive/legacy_workspace/root_exact3.py'
    arch_raw = arch_path.read_bytes()
    arch_at_master = git_show('%s:archive/legacy_workspace/root_exact3.py' % MASTER)
    check('archive root_exact3.py sha256 = source_sha256 e09308b6... (worktree and 00050cf)',
          hashlib.sha256(arch_raw).hexdigest() == SHA_ARCH == ref['source_sha256']
          and arch_raw == arch_at_master)
    tree = ast.parse(arch_raw.decode())
    plc = [ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n, ast.Assign)
           and any(isinstance(t, ast.Name) and t.id == 'PL_c' for t in n.targets)]
    check('archived PL_c == PL_DESC', len(plc) == 1 and plc[0] == PL_DESC)
    rats = set()
    for n in ast.walk(tree):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'Rational'
                and len(n.args) == 2 and all(isinstance(a, ast.Constant) for a in n.args)):
            rats.add(F(n.args[0].value, n.args[1].value))
    check('archived bracket 46755/10000, 46756/10000 == (LO, HI); HI == V',
          F(46755, 10000) in rats and F(46756, 10000) in rats
          and F(46755, 10000) == LO and F(46756, 10000) == HI == V)

    # ---- 3. U is well defined by the pinned reference ----
    P = asc(PL_DESC)
    check('pinned reference accepted: p(lo)<0<p(hi), V(lo)-V(hi)=1 (exactly one root U in (lo,hi))',
          accepted(P, LO, HI) and ev(P, LO) < 0 < ev(P, HI))
    chain = sturm_chain(P)
    check('pinned p square-free (last Sturm term constant)', len(chain[-1]) == 1)

    # ---- 4. What the verbatim program does (static reading of its text; never executed here) ----
    prog_raw = git_show('%s:%sverify_rational_packing.py' % (MASTER, PKG))
    check('producer program sha256 = f81c4eab...c4904a', hashlib.sha256(prog_raw).hexdigest() == SHA_PROG)
    demo_prog = (AUDIT/'demo_unpinned_reference/verify_rational_packing.py').read_bytes()
    check('demo program is byte-identical to the producer program', demo_prog == prog_raw)
    src = prog_raw.decode()
    check("reference is read from the program's own directory, unhashed",
          "HERE = Path(__file__).resolve().parent" in src
          and "json.loads((HERE/'reference_U.json').read_text())" in src
          and src.count('hashlib.sha256(') == 1 and 'hashlib.sha256(raw)' in src)
    ptree = ast.parse(src)
    fn = {n.name: n for n in ptree.body if isinstance(n, ast.FunctionDef)}
    ref_consts = [c.value for c in ast.walk(fn['reference']) if isinstance(c, ast.Constant)]
    check('reference() contains no embedded coefficient, interval or hash constant',
          not any(isinstance(v, int) and abs(v) > 1 for v in ref_consts)
          and not any(isinstance(v, str) and re.fullmatch(r'[0-9a-f]{64}|-?[0-9]+/[0-9]+', v)
                      for v in ref_consts))
    pass_keys = None
    for n in ast.walk(fn['verify']):
        if isinstance(n, ast.Dict) and any(isinstance(k, ast.Constant) and k.value == 'geometry'
                                           for k in n.keys):
            vals = dict((k.value, v) for k, v in zip(n.keys, n.values))
            if isinstance(vals['geometry'], ast.Constant) and vals['geometry'].value == 'PASS':
                pass_keys = sorted(vals)
    main_keys = sorted(t.slice.value for t in ast.walk(fn['main']) if isinstance(t, ast.Subscript)
                       and isinstance(t.value, ast.Name) and t.value.id == 'out'
                       and isinstance(t.ctx, ast.Store))
    expected = sorted(['geometry', 'L', 'squares_checked', 'vertices_checked', 'pairs_checked',
                       'minimum_wall_margin', 'comparison_to_reference_U',
                       'strict_improvement_over_reference', 'pair_witnesses', 'scope'])
    check('PASS output keys carry no reference identity (only the two comparison fields depend on R)',
          pass_keys == expected and main_keys == ['input_sha256'],
          'keys=%s + %s' % (pass_keys, main_keys))

    # ---- 5. The swapped sibling reference is accepted by the program's own acceptance test ----
    demo_raw = (AUDIT/'demo_unpinned_reference/reference_U.json').read_bytes()
    demo = strict_json(demo_raw)
    Pd = asc([rat(c) for c in demo['coefficients_descending']])
    lod, hid = (rat(v) for v in demo['isolating_interval'])
    check('demo reference is x^2-26 on (5, 26/5), sha256 23c98bba...',
          Pd == [F(-26), F(0), F(1)] and (lod, hid) == (F(5), F(26, 5))
          and hashlib.sha256(demo_raw).hexdigest().startswith('23c98bba'))
    check('demo reference passes the acceptance test (p(5)=-1, p(26/5)=26/25, V(5)-V(26/5)=1)',
          accepted(Pd, lod, hid) and ev(Pd, lod) == -1 and ev(Pd, hid) == F(26, 25)
          and var(sturm_chain(Pd), lod) == 1 and var(sturm_chain(Pd), hid) == 0)

    # ---- 5b. Pinning the polynomial alone is not enough: same PL, wrong bracket (5, 6) ----
    s5, s6 = ev(P, F(5)), ev(P, F(6))
    check('same polynomial PL on (5, 6) passes the acceptance test (a different real root of PL)',
          accepted(P, F(5), F(6)), 'sign p(5)=%d, sign p(6)=%d, V(5)-V(6)=%d, real roots of PL=%d' % (
              (s5 > 0) - (s5 < 0), (s6 > 0) - (s6 < 0),
              var(chain, F(5)) - var(chain, F(6)), var(chain, F(-10**6)) - var(chain, F(10**6))))
    check("same polynomial PL on (5, 6): comparison of L=5 is 'less' (false improvement)",
          compare(P, F(5), F(6), F(5)) == 'less')

    # ---- 6. The grid at L=5 is an actual admissible packing, and 5 > V > U ----
    grid = {'L': '5', 'squares': [{'x': str(F(2*i+1, 2)), 'y': str(F(2*j+1, 2)), 'cos': '1', 'sin': '0'}
                                  for j in range(5) for i in range(5)][:17]}
    ok, det = axis_grid_admissible(grid)
    check('own 5x5-grid packing (first 17 cells) is admissible at L=5', ok, det)
    p03 = strict_json((AUDIT/'controls/P03_grid5_exact_contacts.json').read_bytes())
    check('admission-audit P03 is the same 17-cell grid (same set of squares, L=5)',
          rat(p03['L']) == 5 and sorted((rat(q['x']), rat(q['y']), rat(q['cos']), rat(q['sin']))
                                        for q in p03['squares'])
          == sorted((rat(q['x']), rat(q['y']), rat(q['cos']), rat(q['sin'])) for q in grid['squares']))
    check('5 - V = 811/2500 > 0 and U < HI = V, so L=5 > U', F(5) - V == F(811, 2500) and HI == V)

    # ---- 7. The counterexample and the repaired comparison ----
    check("demo comparison of L=5: 'less' (L <= lo branch) => strict_improvement true",
          compare(Pd, lod, hid, F(5)) == 'less')
    check("pinned comparison of L=5: 'greater' (L >= hi branch)", compare(P, LO, HI, F(5)) == 'greater')
    check("pinned comparison of L=V (E1-at-V control): 'greater'", compare(P, LO, HI, V) == 'greater')
    ctl = strict_json(git_show('%s:%scontrol_packing_at_V.json' % (MASTER, PKG)))
    check('master V-control has L = V exactly', rat(ctl['L']) == V)
    dec = [F('4.67553009360455'), F('4.67553009360456')]
    check('pinned comparator: 4.67553009360455 less, 4.67553009360456 greater (both inside bracket)',
          [compare(P, LO, HI, d) for d in dec] == ['less', 'greater'] and all(LO < d < HI for d in dec))

    # ---- 8. The repaired program embeds exactly the pinned reference (static) ----
    rep = (HERE/'repaired/verify_rational_packing_repaired.py').read_bytes().decode()
    rtree = ast.parse(rep)
    consts = {}
    for n in rtree.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            try:
                consts[n.targets[0].id] = ast.literal_eval(n.value)
            except ValueError:
                pass
    check('repaired program embeds PL_DESC, (9351/2000, 11689/2500) and sha 5442c892...',
          list(consts.get('PINNED_COEFFICIENTS_DESC', ())) == PL_DESC
          and [rat(v) for v in consts.get('PINNED_INTERVAL', ())] == [LO, HI]
          and consts.get('PINNED_REFERENCE_FILE_SHA256') == SHA_REF)
    rfn = {n.name: n for n in rtree.body if isinstance(n, ast.FunctionDef)}
    same = all(ast.dump(rfn[k]) == ast.dump(fn[k]) for k in
               ('rational', 'trim', 'evaluate', 'remainder', 'sturm', 'variations',
                'compare_reference', 'vertices'))
    uses = [n.id for n in ast.walk(rfn['reference']) if isinstance(n, ast.Name)]
    check('repaired program: comparator/geometry functions unchanged; reference() built from the '
          'embedded constants', same and 'PINNED_COEFFICIENTS_DESC' in uses and 'PINNED_INTERVAL' in uses)

    npass = sum(ok for _, ok in RESULTS)
    nfail = len(RESULTS) - npass
    print('A9 CHECKS: %d PASS, %d FAIL' % (npass, nfail))
    return 0 if nfail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
