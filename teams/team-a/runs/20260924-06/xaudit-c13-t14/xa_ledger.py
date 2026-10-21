"""xa_ledger.py -- INDEPENDENT ledger checker of the non-author audit xaudit-c13-t14 (own code; it imports no
code of c13-t14 or of the base worker; standard library only; never run with python -O).

What it checks (bookkeeping only; a shard file records a search result, it is not a proof object -- the
mathematical replay is the separate run of the independent certifier xc_cert.py, see REPORT.md):
 (P) PINS.  The 14 certifier files in c13-t14/cert/ are byte-identical to `git show 642e0dc:<base>/<f>`; the
     four hashes recorded in every p3fold_ck shard are the git-pinned hashes of p3fold_ck.py, p3cert2.py,
     c13r2_kernel.py, pf_fast.py (T12 shards: p3fold.py instead of p3fold_ck.py).
 (B) BASE PROVENANCE.  Every base shard file used (T12 shards and the reused [9/10,14]^4 shards) is
     byte-identical to its committed copy at 642e0dc.
 (C) CLOSURE, own rule.  A (box, root, path) is CLOSED iff its file exists and records exactly: that box,
     roots == [root], n_roots_total (8 symmetric / 48 ranked), the pinned hashes, minexp, tmin, adaptive True,
     tw '1', 0 leaves and an empty leaf list, mode/path consistent with the file name ('-' and no path at a
     root; mode == '.'.join(path), path == path, descend in {ok, REFUTED} below it), and either
       status 'PASS-PARTIAL-ROOTS-<root>' with an empty checkpoint list, or
       status 'CHECKPOINT-ROOTS-<root>' with a nonempty, duplicate-free list of paths, each a STRICT extension
       of the file's own path, and each CLOSED recursively.
     (T12 base files use the older FRONTIER-OK format: frontier_prefix == path, every frontier path strictly
     extends it and is closed recursively; a PASS file closes its path.)
 (R) REUSE (Lemma ROOT-REUSE, re-derived in REPORT.md).  A root of a ck box that is not closed by its own
     files counts as closed iff its box lies inside [9/10,14]^4 (degrees, exact) and the SYMMETRIC root with
     the same corner-sign pattern is CLOSED (rule (C)) in one of the reuse directories.  Corner-sign pattern
     re-derived from the definition: slot 0 at corner 0 with sign +1; ranked root ri: slot j (j=1,2,3) at corner
     perm[j-1], sign sg[j-1], perm = permutations((1,2,3))[ri // 8], sg = product((1,-1),repeat=3)[ri % 8];
     symmetric root r: slot j at corner j with sign product(...)[r][j-1].  Pattern = signs at corners 1,2,3.
 (U) USAGE.  Lists the files of each tree; reports shard files present in a directory but outside every tree
     (orphans / unused files); none of them is used.
usage: python3 xa_ledger.py T135|T13|T13NOREUSE|T135NOREUSE|T135BAD|T135CAP14
"""
import json, os, sys, hashlib, subprocess, itertools
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
BASE = 'teams/team-a/runs/20260923-03/c13-residual-2'
WK = 'teams/team-a/runs/20260924-06/c13-t14'
COMMIT = '642e0dc'
CODE = ['c13r2_kernel.py', 'controls_pf.py', 'core_check.py', 'p3cert2.py', 'p3fold.py', 'p3fold_ck.py',
        'pf_cover.py', 'pf_fast.py', 'pf_ledger.py', 'pf_ledger_ck.py', 'pf_run.py', 'pf_run_ck.py',
        'pin_check.py', 'selftest_pf.py']
PERMS = list(itertools.permutations((1, 2, 3)))
SGS = list(itertools.product((1, -1), repeat=3))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git_bytes(path):
    p = subprocess.run([GIT, '-C', REPO, 'show', COMMIT + ':' + path], capture_output=True)
    return p.stdout if p.returncode == 0 else None


def rd(path):
    with open(os.path.join(REPO, path), 'rb') as f:
        return f.read()


def pins():
    bad = []; H = {}
    for f in CODE:
        g = git_bytes(BASE + '/' + f)
        if g is None:
            bad.append(('not in git', f)); continue
        H[f] = sha(g)
        if rd(WK + '/cert/' + f) != g:
            bad.append(('worker copy differs', f))
        if rd(BASE + '/' + f) != g:
            bad.append(('base working tree differs', f))
    return H, bad


def tag(box, r, path, fr=False):
    t = box.replace('/', 'o').replace(':', '-').replace(',', '_') + '__r%02d' % r
    if fr:
        return t + '__F' + '.'.join(map(str, path)) + '.json'
    return t + ('__p' + '.'.join(map(str, path)) if path else '') + '.json'


def parse(box):
    out = []
    for p in box.split(','):
        a, b = (Fr(x) for x in p.split(':'))
        out.append((a, b))
    return out


def nroots(box):
    iv = parse(box)
    return 8 if all(x == iv[0] for x in iv) else 48


def pattern(ri, n):
    """corner-sign pattern (signs at corners 1,2,3) of root ri of a box with n roots."""
    if n == 8:
        return SGS[ri]
    pm, sg = PERMS[ri // 8], SGS[ri % 8]
    pat = [None, None, None]
    for j in range(3):                      # slot j+1 at corner pm[j] with sign sg[j]
        assert pat[pm[j] - 1] is None
        pat[pm[j] - 1] = sg[j]
    return tuple(pat)


class Tree:
    def __init__(self, sdir, hashes, minexp, tmin, fmt, check_git):
        self.sdir = sdir; self.hashes = hashes; self.minexp = minexp; self.tmin = tmin; self.fmt = fmt
        self.check_git = check_git; self.used = set(); self.nodes = 0; self.cks = 0; self.bad = []

    def load(self, name):
        p = os.path.join(REPO, self.sdir, name)
        if not os.path.exists(p):
            return None
        b = open(p, 'rb').read()
        if self.check_git:
            g = git_bytes(self.sdir + '/' + name)
            if g != b:
                self.bad.append(('file differs from ' + COMMIT, name)); return None
        try:
            return json.loads(b)
        except Exception:
            self.bad.append(('unparsable', name)); return None

    def common(self, J, box, r):
        return (J.get('box') == box and J.get('roots') == [r] and J.get('n_roots_total') == nroots(box)
                and J.get('sha256') == self.hashes and J.get('minexp') == self.minexp
                and J.get('tmin') == self.tmin and J.get('adaptive') is True and J.get('tw') == '1'
                and J.get('n_leaves') == 0 and J.get('leaves') == [])

    def closed(self, box, r, path):
        path = tuple(path)
        name = tag(box, r, path)
        J = self.load(name)
        if J is not None and self.common(J, box, r):
            if path:
                okm = (J.get('mode') == '.'.join(map(str, path)) and J.get('path') == list(path)
                       and J.get('descend') in ('ok', 'REFUTED'))
            else:
                okm = J.get('mode') == '-' and 'path' not in J
            st = J.get('status')
            if okm and st == 'PASS-PARTIAL-ROOTS-%d' % r and J.get('checkpoint', None if self.fmt == 'ck' else []) == []:
                self.used.add(name); self.nodes += J['nodes']; return True
            if okm and self.fmt == 'ck' and st == 'CHECKPOINT-ROOTS-%d' % r:
                L = [tuple(q) for q in J.get('checkpoint', [])]
                if L and len(set(L)) == len(L) and all(len(q) > len(path) and q[:len(path)] == path for q in L):
                    self.used.add(name); self.nodes += J['nodes']; self.cks += 1
                    return all(self.closed(box, r, q) for q in L)
            if self.fmt == 'ck':
                return False
        if self.fmt == 'frontier':                      # T12 base format
            name = tag(box, r, path, fr=True)
            F = self.load(name)
            if (F is not None and self.common(F, box, r) and F.get('frontier_prefix') == list(path)
                    and F.get('status') == 'FRONTIER-OK-ROOTS-%d' % r):
                L = [tuple(q) for q in F.get('frontier', [])]
                if len(set(L)) == len(L) and all(len(q) > len(path) and q[:len(path)] == path for q in L):
                    self.used.add(name); self.nodes += F['nodes']
                    return all(self.closed(box, r, q) for q in L)
        return False


def main(which):
    bad = []
    H, b0 = pins(); bad += b0
    print('(P) code pins vs git %s: %d files, %s' % (COMMIT, len(H), 'OK' if not b0 else b0))
    hck = {f: H[f] for f in ('p3fold_ck.py', 'p3cert2.py', 'c13r2_kernel.py', 'pf_fast.py')}
    h12 = {f: H[f] for f in ('p3fold.py', 'p3cert2.py', 'c13r2_kernel.py', 'pf_fast.py')}
    OWN = WK + '/cert/pf/shards_ck'; BSH = BASE + '/pf/shards_ck'
    RBOX = '9/10:14,9/10:14,9/10:14,9/10:14'
    if which.startswith('T135'):
        theta = Fr(27, 2); boxes = ['9/10:27/2,9/10:27/2,9/10:27/2,9/10:27/2']; use12 = False
    else:
        theta = Fr(13); boxes = ['12:13,9/10:13,9/10:13,9/10:13']; use12 = True
    if which == 'T135CAP14':
        theta = Fr(14)
    reuse = 'NOREUSE' not in which
    trees = []
    # T12 component (only for the second decomposition)
    covered = []
    if use12:
        t12 = Tree(BASE + '/pf/shards', h12, 7, '1/4000', 'frontier', True)
        b12 = '9/10:12,9/10:12,9/10:12,9/10:12'
        ok12 = all(t12.closed(b12, r, ()) for r in range(8))
        print('T12 box %s: 8 roots closed %s; files %d, nodes %d; git-identical base files' % (b12, ok12, len(t12.used), t12.nodes))
        bad += t12.bad
        if not ok12:
            bad.append(('T12 not closed',))
        covered.append(parse(b12)); trees.append(t12)
    # reuse sources
    rclosed = {}
    if reuse:
        for sdir, cg in ((BSH, True), (OWN, False)):
            T = Tree(sdir, hck, 9, '1/16000', 'ck', cg)
            got = [r for r in range(8) if r not in rclosed and T.closed(RBOX, r, ())]
            for r in got:
                rclosed[r] = sdir
            print('reuse source %s: symmetric roots of [9/10,14]^4 closed: %s (files %d, checkpoints %d, nodes %d)'
                  % (sdir, got, len(T.used), T.cks, T.nodes))
            bad += T.bad; trees.append(T)
    own = Tree(OWN, hck, 9, '1/16000', 'ck', False)
    if which == 'T135BAD':                     # negative control: pretend one own file is corrupt
        orig = own.load
        victim = tag(boxes[0], 6, (1, 0))
        own.load = lambda name: (lambda J: (dict(J, n_leaves=1) if (J is not None and name == victim) else J))(orig(name))
    trees.append(own)
    rb = parse(RBOX)[0]
    for box in boxes:
        n = nroots(box); nown = 0; nre = []; nopen = []
        inside = all(rb[0] <= a and b <= rb[1] for a, b in parse(box))
        for r in range(n):
            if own.closed(box, r, ()):
                nown += 1; continue
            q = SGS.index(pattern(r, n))
            if reuse and inside and q in rclosed:
                nre.append((r, q)); continue
            nopen.append(r)
        print('box %s: %d roots; closed by own files %d; by reuse %d %s; open %s; own files %d, checkpoints %d, nodes %d'
              % (box, n, nown, len(nre), [r for r, _ in nre], nopen, len(own.used), own.cks, own.nodes))
        if nopen:
            bad.append(('open roots', box, nopen))
        covered.append(parse(box))
    bad += own.bad
    # coverage of S(theta) = {theta >= t1 >= t2 >= t3 >= t4 >= 9/10}: exact case split, own argument
    lo = Fr(9, 10)
    def inbox(B, t):
        return all(a <= x <= b for (a, b), x in zip(B, t))
    # vertices/extreme cases suffice because each box used is a product and S is described by the case split
    # t1 <= 12 (then all t_j in [9/10,12]) or 12 <= t1 <= theta (then t2..t4 in [9/10,theta]):
    if use12:
        cov = (covered[0] == [(lo, Fr(12))] * 4 and covered[1] == [(Fr(12), theta)] + [(lo, theta)] * 3)
    else:
        cov = covered[0] == [(lo, theta)] * 4
    print('(cover) S(%s) covered by the listed boxes (case split on t1): %s' % (theta, cov))
    if not cov:
        bad.append(('cover', str(theta)))
    # usage report
    if which in ('T135', 'T13'):
        allused = set()
        for T in trees:
            if T.sdir == OWN:
                allused |= T.used
        present = [f for f in os.listdir(os.path.join(REPO, OWN)) if f.endswith('.json')]
        pref = boxes[0].replace('/', 'o').replace(':', '-').replace(',', '_')
        unused = [f for f in present if f not in allused and f.startswith(pref)]
        print('(U) own-dir files of this box used: %d; present but unused: %d'
              % (len([f for f in allused if f.startswith(pref)]), len(unused)))
    tot = sum(T.nodes for T in trees)
    print('total nodes recorded in the used files: %d' % tot)
    if bad:
        print('XA_LEDGER FAIL', bad[:10]); return 1
    print('XA_LEDGER PASS'); return 0


if __name__ == '__main__':
    sys.setrecursionlimit(100000)
    sys.exit(main(sys.argv[1]))
