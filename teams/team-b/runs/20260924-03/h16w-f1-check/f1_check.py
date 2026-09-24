"""Non-author check h16w-f1-check of the F1/N1/N2 wording repair of TEAM-B-R02-H16W.

Replay (repository root, Python 3.12 stdlib, never -O):
    python teams/team-b/runs/20260924-03/h16w-f1-check/f1_check.py

Read-only: uses only `git ls-tree`, `git cat-file`, `git log` and file reads.
Compares the working copy of teams/team-b/runs/20260923-01/h16w/ against the
release commit cfe8ee4 (and HEAD), and does exact Fraction bracket checks of the
decimal thresholds quoted in the new wording.
Expected final line: F1 CHECK PASS (all mechanical checks) -- the mathematical
reading of the diff hunks is done by the checker and reported separately.
"""
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from fractions import Fraction as F

REL = 'cfe8ee49b15e93d5b482805b389dea335dea3c2f'
D = 'teams/team-b/runs/20260923-01/h16w'
ALLOWED_CHANGED = {'H16W_results.tex', 'H16W_limits.tex', 'H16W_rules.tex',
                   'H16W_cert.tex', 'checkpoint.json'}
NOTE = 'WORDING_FIX_F1.md'
# producer's claimed new-file line ranges of every changed hunk
CLAIMED = {
    'H16W_results.tex': [(93, 93), (104, 107)],
    'H16W_limits.tex': [(72, 79)],
    'H16W_rules.tex': [(114, 119)],
    'H16W_cert.tex': [(80, 81)],
}
CLAIMED_SHA = {
    'H16W_results.tex': '9c96e833da8c996caa18545c10d22b11aa4911613e13756dfefaa7dd62ce6d40',
    'H16W_limits.tex': 'de76fd3858c3ea6cedd92d142e008fc28a4110ac2402951ce8c6232ada020468',
    'H16W_rules.tex': 'a00a90a930e7cb9ce0413265f9766bf634d5fcbcde9a25c2362393a5e359690c',
    'H16W_cert.tex': '43d393c1ee6ac2fc952a09fd5f5d562263a7fa818d0688248f98ed15d0985f4e',
    'checkpoint.json': 'a4463b1e7ebb4cfcb691a66a4df1f12ebe8a87aff9525b3b074906b6d3f6e59f',
    NOTE: '0ac6920d759ff5d2b294333190bd1fb777cfb45b293dc55bdfb9604145530fd0',
    'cert/cert_w1050.json.gz': 'f8f5c465de87acb48c1de8fa2024731e46e202509a9e29b7b8fd58c355a64df5',
}
CLAIMED_OLD_PREFIX = {
    'H16W_results.tex': '0c6a658774f47428', 'H16W_limits.tex': 'd7654075fdccd6c6',
    'H16W_rules.tex': 'a017d966da4a5fb2', 'H16W_cert.tex': '7193429c85ce443a',
}

FAIL = []


def git(*a, binary=False):
    out = subprocess.run(['git', *a], capture_output=True, check=True).stdout
    return out if binary else out.decode('utf-8')


def ls_tree(rev):
    res = {}
    for line in git('ls-tree', '-r', rev, '--', D + '/').splitlines():
        meta, path = line.split('\t', 1)
        mode, typ, sha = meta.split()
        res[path[len(D) + 1:]] = sha
    return res


def blob_sha1(b):
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def check(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond:
        FAIL.append(msg)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rel = ls_tree(REL)
    head = ls_tree('HEAD')
    print(f'# tracked at cfe8ee4: {len(rel)}   tracked at HEAD: {len(head)}')
    check(set(rel) == set(head), 'same tracked path set at cfe8ee4 and HEAD')

    # ---------- item 3: byte identity of every tracked file ----------
    changed, identical = [], []
    for p in sorted(rel):
        fp = os.path.join(D, p)
        if not os.path.exists(fp):
            check(False, f'missing on disk: {p}')
            continue
        b = open(fp, 'rb').read()
        s = blob_sha1(b)
        if s == rel[p]:
            identical.append(p)
        else:
            changed.append((p, s == head.get(p)))
    print(f'# byte-identical to cfe8ee4 blob: {len(identical)}')
    for p, eqhead in changed:
        print(f'# differs from cfe8ee4: {p}   (equals HEAD blob: {eqhead})')
    ch = {p for p, _ in changed}
    unexpected = ch - ALLOWED_CHANGED
    for p in sorted(unexpected):
        eqh = dict(changed)[p]
        print(f'#   non-allowed difference {p}: equals HEAD={eqh}; '
              f'commits touching it after cfe8ee4:')
        print(git('log', '--format=#     %h %ad %s', '--date=iso', f'{REL}..HEAD',
                  '--', f'{D}/{p}').rstrip())
    check(all(dict(changed)[p] for p in unexpected),
          'every non-allowed difference vs cfe8ee4 equals its HEAD blob (spawner commit, not producer)')
    check(ch >= {'H16W_results.tex', 'H16W_limits.tex', 'H16W_rules.tex', 'H16W_cert.tex'},
          'the four claimed .tex files did change')
    for p in ['cert/cert_w1050.json.gz', 'h16w_certificate.py', 'h16w_exact.py',
              'h16w_lemmas_check.py', 'h16w_residual.py', 'H16W.tex', 'H16W_lemmas.tex',
              'EXCLUDED_FILES_MANIFEST.json', 'REPORT.md', '.gitignore']:
        check(p in identical, f'byte-identical to cfe8ee4: {p}')
    code_data = [p for p in rel if not p.endswith('.tex')
                 and p not in ('checkpoint.json', 'claim.json')]
    check(all(p in identical for p in code_data),
          f'all {len(code_data)} tracked non-tex files other than checkpoint.json/claim.json identical')

    # claimed sha256 values
    for p, h in CLAIMED_SHA.items():
        b = open(os.path.join(D, p), 'rb').read()
        check(sha256(b) == h, f'sha256 {p} = {h[:16]}... (producer claim)')
    for p, pre in CLAIMED_OLD_PREFIX.items():
        b = git('cat-file', 'blob', rel[p], binary=True)
        check(sha256(b).startswith(pre), f'cfe8ee4 sha256 {p} starts {pre} (producer claim)')

    # untracked / ignored files and mtimes after the producer's task start
    t0 = int(git('log', '-1', '--format=%ct', 'ea2f6bec').strip())
    print(f'# task start bound: ea2f6bec {datetime.fromtimestamp(t0, timezone.utc).isoformat()}')
    late, untracked = [], []
    for root, dirs, files in os.walk(D):
        for f in files:
            fp = os.path.join(root, f)
            rp = os.path.relpath(fp, D).replace(os.sep, '/')
            if rp not in rel:
                untracked.append(rp)
            if os.path.getmtime(fp) > t0:
                late.append(rp)
    print(f'# files on disk not tracked at cfe8ee4: {len(untracked)}')
    print(f'# files with mtime after ea2f6bec: {sorted(late)}')
    check(set(late) <= ALLOWED_CHANGED | {NOTE},
          'only allowed files (4 tex, checkpoint.json, note) modified after task start')
    check(NOTE not in rel, f'{NOTE} is new (untracked)')

    # ---------- item 1: .tex diffs ----------
    texs = sorted(p for p in rel if p.endswith('.tex'))
    envre = re.compile(r'\\begin\{(theorem|lemma|proposition|corollary|remark)\}(.*?)'
                       r'\\end\{\1\}', re.S)
    for p in texs:
        old = git('cat-file', 'blob', rel[p]).splitlines()
        new = open(os.path.join(D, p), 'rb').read().decode('utf-8').splitlines()
        sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
        hunks = [op for op in sm.get_opcodes() if op[0] != 'equal']
        ranges = [(j1 + 1, j2) for _, i1, i2, j1, j2 in hunks]
        print(f'## {p}: {len(hunks)} hunk(s); new-line ranges {ranges}; '
              f'old-line ranges {[(i1 + 1, i2) for _, i1, i2, _, _ in hunks]}')
        if p in CLAIMED:
            check(ranges == CLAIMED[p], f'{p}: changed new-line ranges equal the claim {CLAIMED[p]}')
        else:
            check(not hunks, f'{p}: unchanged')
        # theorem-like environments: which ones contain a changed line?
        oldt, newt = '\n'.join(old), '\n'.join(new)
        eo = [(m.group(1), m.group(2)) for m in envre.finditer(oldt)]
        en = [(m.group(1), m.group(2)) for m in envre.finditer(newt)]
        check(len(eo) == len(en) and [e[0] for e in eo] == [e[0] for e in en],
              f'{p}: same sequence of theorem-like environments ({len(en)})')
        for (k, a), (_, b) in zip(eo, en):
            lab = re.search(r'\\label\{([^}]*)\}', b)
            lab = lab.group(1) if lab else '?'
            if a != b:
                print(f'#   environment {k} {lab} CHANGED (inspect manually)')
        # every hunk: is it inside a theorem-like environment?
        spans = []
        pos = 0
        for m in envre.finditer(newt):
            s = newt.count('\n', 0, m.start()) + 1
            e = newt.count('\n', 0, m.end()) + 1
            lab = re.search(r'\\label\{([^}]*)\}', m.group(0))
            spans.append((s, e, m.group(1), lab.group(1) if lab else '?'))
        for (a, b) in ranges:
            inside = [sp for sp in spans if sp[0] <= a and b <= sp[1]]
            print(f'#   hunk new {a}-{b}: inside {inside if inside else "no theorem-like environment"}')

    # numbers appearing in changed lines vs old (catch a changed constant)
    # ---------- item 2: flat tau_3 > 2.9416 ----------
    pat = re.compile(r'tau_?\{?3\}?\s*\$?\s*(>|\\ge|\\geq|&gt;)\s*\$?\s*2\.9416')
    for p in sorted(rel) + [NOTE]:
        if not (p.endswith('.tex') or p.endswith('.md') or p.endswith('.json')):
            continue
        txt = open(os.path.join(D, p), 'rb').read().decode('utf-8', 'replace')
        for i, line in enumerate(txt.splitlines(), 1):
            if '2.9416' in line:
                flat = bool(pat.search(line))
                print(f'#   {p}:{i} {"FLAT" if flat else "approx/other"}: {line.strip()[:150]}')
    tex_flat = []
    for p in texs:
        txt = open(os.path.join(D, p), 'rb').read().decode('utf-8')
        lines = txt.splitlines()
        for i, line in enumerate(lines, 1):
            if pat.search(line):
                # context window: this line and the next (sentence may wrap)
                tex_flat.append((p, i, line + ' ' + (lines[i] if i < len(lines) else '')))
    print(f'# flat tau_3>2.9416 matches in .tex: {[(p, i) for p, i, _ in tex_flat]}')
    for p, i, l in tex_flat:
        print(f'#   flat match {p}:{i} in context: {l.strip()[:220]}')
    check(len(tex_flat) <= 1 and all('would overstate' in l for _, _, l in tex_flat),
          'no asserted flat tau_3>2.9416 in .tex (only the quoted counter-form, if any)')

    # ---------- item 4: LF endings ----------
    for p in sorted(ALLOWED_CHANGED | {NOTE}) + texs:
        b = open(os.path.join(D, p), 'rb').read()
        check(b'\r' not in b and b.endswith(b'\n'), f'LF only, final newline: {p}')
    crlf_any = [p for p in rel if b'\r' in open(os.path.join(D, p), 'rb').read()
                and not p.endswith('.gz')]
    check(not crlf_any, f'no CR byte in any tracked non-gz file ({crlf_any})')
    try:
        json.load(open(os.path.join(D, 'checkpoint.json'), encoding='utf-8'))
        check(True, 'checkpoint.json parses as JSON')
    except Exception as e:  # noqa
        check(False, f'checkpoint.json JSON error {e}')

    # ---------- exact numeric brackets used in the new wording ----------
    numeric_checks()

    print('F1 CHECK PASS' if not FAIL else f'F1 CHECK FAIL ({len(FAIL)}): {FAIL}')
    return 0 if not FAIL else 1


# ---- exact arithmetic ----
def atan_bounds(x, n=60):
    """0<x<1 rational: partial sums of the alternating arctan series bracket atan(x)."""
    s, lo, hi = F(0), None, None
    for k in range(n):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        if k % 2 == 0:
            hi = s if hi is None else min(hi, s)
        else:
            lo = s if lo is None else max(lo, s)
    return lo, hi


def pi_bounds():
    a_lo, a_hi = atan_bounds(F(1, 5))
    b_lo, b_hi = atan_bounds(F(1, 239))
    return 16 * a_lo - 4 * b_hi, 16 * a_hi - 4 * b_lo


def sincos_sum_bounds(x, n=30):
    """0<x<1 rational: alternating Taylor series; returns (lo, hi) of sin x + cos x."""
    def alt(start):
        s, term, lo, hi = F(0), None, None, None
        for k in range(n):
            e = 2 * k + start
            t = F(x) ** e
            fact = 1
            for j in range(2, e + 1):
                fact *= j
            s += (-1) ** k * t / fact
            if k % 2 == 0:
                hi = s if hi is None else min(hi, s)
            else:
                lo = s if lo is None else max(lo, s)
        return lo, hi
    sl, sh = alt(1)
    cl, chh = alt(0)
    return sl + cl, sh + chh


def width_at_deg_bounds(d):
    """d degrees (rational, 0<d<45): bounds of cos t + sin t, t = d*pi/180 (increasing in t)."""
    plo, phi = pi_bounds()
    lo, _ = sincos_sum_bounds(d * plo / 180)
    _, hi = sincos_sum_bounds(d * phi / 180)
    return lo, hi


def numeric_checks():
    plo, phi = pi_bounds()
    check(plo < phi and phi - plo < F(1, 10 ** 60), 'pi bracket width < 1e-60')
    # t(w) > d deg  <=>  width(d deg) < w   (width = cos+sin strictly increasing on [0,45deg])
    def t_gt(w, d):
        lo, hi = width_at_deg_bounds(d)
        return hi < w

    def t_lt(w, d):
        lo, hi = width_at_deg_bounds(d)
        return lo > w
    w3, w2 = F(21, 20), F(5479, 5000)
    check(t_gt(w3, F('2.94157')) and t_lt(w3, F('2.94158')),
          't(21/20) in (2.94157, 2.94158) deg (exact)')
    check(t_lt(w3, F('2.9416')), 't(21/20) < 2.9416 deg: flat "tau3>2.9416" overstates M3 (exact)')
    check(t_gt(w3, F('2.9415')), 't(21/20) > 2.9415 deg: "tau3>2.9415" is a safe form (exact)')
    check(t_gt(w3, F('2.94')), 't(21/20) > 2.94 deg: (2.94, t(21/20)] is a nonempty excluded band (exact)')
    check(t_gt(w2, F('5.79')), 't(5479/5000) > 5.79 deg (exact)')
    # t(21/20) = 2 arctan m*, m* = (20 - sqrt359)/41 root of 41m^2-40m+1: w(m*) = 21/20 symbolically
    # check via rational sandwich of m*: w(m) = (1-m^2+2m)/(1+m^2) increasing on [0, sqrt2-1]
    def w(m):
        return (1 - m * m + 2 * m) / (1 + m * m)
    lo, hi = F(0), F(1, 10)
    for _ in range(200):
        mid = (lo + hi) / 2
        if 41 * mid * mid - 40 * mid + 1 > 0:
            lo = mid
        else:
            hi = mid
    check(w(lo) < w3 < w(hi) or w(lo) <= w3 <= w(hi),
          'small root m* of 41m^2-40m+1 satisfies w(m*) = 21/20 (sandwich)')
    # 2 arctan(m*) in degrees within (2.94157, 2.94158): arctan bounds at the sandwich ends
    a_lo, _ = atan_bounds(lo)
    _, a_hi = atan_bounds(hi)
    deg_lo, deg_hi = 2 * a_lo * 180 / phi, 2 * a_hi * 180 / plo
    check(F('2.94157') < deg_lo and deg_hi < F('2.94158'),
          '2 arctan((20-sqrt359)/41) in (2.94157, 2.94158) deg (second route)')
    print(f'#   2 arctan m* in ({float(deg_lo):.10f}, {float(deg_hi):.10f}) deg [float display only]')

    # negative control: E1 at L=V (committed blob) must lie in the stated UNCOVERED set
    # {tau1>9deg, tau2>t(5479/5000), tau3>t(21/20)}, i.e. sorted widths w1>cos9+sin9, w2>5479/5000, w3>21/20
    e1p = 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'
    e1 = json.loads(git('show', f'HEAD:{e1p}'))
    check(F(e1['L']) == F(11689, 2500) and len(e1['squares']) == 17, 'E1V: L = V, 17 squares')
    ws = []
    for q in e1['squares']:
        c, s_ = F(q['cos']), F(q['sin'])
        check(c * c + s_ * s_ == 1, 'E1V square has exact unit (cos, sin)') if c * c + s_ * s_ != 1 else None
        ws.append(abs(c) + abs(s_))
    ws.sort(reverse=True)
    _, hi9 = width_at_deg_bounds(F(9))
    check(ws[0] > hi9, 'E1V: tau1 > 9 deg (largest width > cos9+sin9, exact)')
    check(ws[1] > w2, 'E1V: tau2 > t(5479/5000)')
    check(ws[2] > w3, 'E1V: tau3 > t(21/20), so E1V is NOT in the covered set {tau3 <= t(21/20)}')
    print(f'#   E1V: widths > 21/20: {sum(1 for x in ws if x > w3)}; > 5479/5000: {sum(1 for x in ws if x > w2)}')


if __name__ == '__main__':
    sys.exit(main())
