#!/usr/bin/env python3
"""v2_doc_check.py -- Team A worker wp147-v2-check (non-author).  Item 1 of BRIEF.md.

Reads the immutable blobs directly with `git show` (read-only):
  v1 = 65d74da:teams/team-b/runs/20260922-01/wpoint/WP147_PROOF.tex
  v2 = 5849d32:teams/team-b/runs/20260922-01/wpoint/WP147_PROOF_v2.tex
and checks
  (A) sha256 of both documents against the stated values;
  (B) the complete set of line hunks of diff(v1, v2) equals an explicitly enumerated list,
      each hunk mapped to RW-1..RW-5, the producer's two precisions, or a listed
      non-mathematical edit (title/version paragraph/abstract/label);
  (C) no hunk intersects any theorem/lemma/proposition/definition/remark/proof/equation
      environment of v1, and every such environment has byte-identical text in v2
      (so no statement or proof changed);
  (D) structural LaTeX (no TeX engine is available): brace balance, begin/end nesting,
      labels unique, every \\ref/\\eqref target defined, every control word used is a
      LaTeX/AMS/seqsplit primitive or defined in the preamble, inline $ parity per
      paragraph outside verbatim;
  (E) the inline identity facts of RW-5 recomputed independently from the pinned blobs at
      65d74da: sha256 strings printed in the text, the orbit structure (via stabilisers),
      total weight, the Python version in the recorded replay.
Exact integers only.  Replay (worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp147-v2-check/v2_doc_check.py
Expected last line: V2 DOC CHECK OK
"""
import difflib, hashlib, json, re, subprocess, sys
from collections import Counter

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
P = 'teams/team-b/runs/20260922-01/wpoint/'
FAIL = []


def show(commit, path):
    return subprocess.run([GIT, 'show', f'{commit}:{P}{path}'], check=True,
                          capture_output=True).stdout


def check(name, cond, detail=''):
    print(('OK   ' if cond else 'FAIL ') + name + (f': {detail}' if detail else ''))
    if not cond:
        FAIL.append(name)


sha = lambda b: hashlib.sha256(b).hexdigest()
b1 = show('65d74da', 'WP147_PROOF.tex')
b2 = show('5849d32', 'WP147_PROOF_v2.tex')
check('(A) v1 sha256', sha(b1) == '6dec42b0f93853bfe52f7b272995577d51d13b1b55ed1529288740dc29431aa1', sha(b1)[:16])
check('(A) v2 sha256', sha(b2) == '03de560814764116007c4243835fc2e7283943284273e4859782d921dd721bcb', sha(b2)[:16])
check('(A) v1 unchanged at 5849d32', show('5849d32', 'WP147_PROOF.tex') == b1)
t1 = b1.decode('utf-8').split('\n')
t2 = b2.decode('utf-8').split('\n')
check('(A) LF only, ASCII', b'\r' not in b2 and all(c < 128 for c in b2))

# ---------------- (B) hunks ----------------
EXPECTED = {  # v1 1-based line range (a0,a1) of replaced lines (a1<a0 means pure insert) -> label
    (17, 17): 'TITLE: status line + "Document version 2" line (non-mathematical; see report)',
    (23, 22): 'VERSION-PARAGRAPH "About this version" (new, non-mathematical)',
    (33, 33): 'ABSTRACT: "Version 2 of the verifier" (RW-5 companion wording)',
    (68, 68): 'RW-5 (orbits sentence; verifier sha256 + Python 3.12.10)',
    (123, 123): 'LABEL sec:reduction (target of the RW-5 cross-reference)',
    (375, 385): 'RW-1/RW-2/RW-3 + producer precisions P1 (rational minw), P2 (exception after VERIFIED)',
    (455, 456): 'RW-4 (+ producer Windows statement, + v2_1 pointer)',
}
sm = difflib.SequenceMatcher(a=t1, b=t2, autojunk=False)
hunks = [(i1 + 1, i2, j1 + 1, j2) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
got = {(a0, a1) for a0, a1, _, _ in hunks}
check('(B) hunk set equals the enumerated list', got == set(EXPECTED),
      f'got {sorted(got)}')
for a0, a1, b0, b1_ in hunks:
    print(f'     v1 {a0}-{a1} -> v2 {b0}-{b1_}: {EXPECTED.get((a0, a1), "UNEXPECTED")}')

# ---------------- (C) math environments untouched ----------------
ENV = ('theorem', 'lemma', 'proposition', 'definition', 'remark', 'proof', 'equation')


def envs(lines):
    out, stack = [], []
    for k, l in enumerate(lines, 1):
        for m in re.finditer(r'\\(begin|end)\{([a-z*]+)\}', l):
            kind, name = m.groups()
            if name not in ENV:
                continue
            if kind == 'begin':
                stack.append((name, k))
            else:
                n0, k0 = stack.pop()
                assert n0 == name, (n0, name, k)
                if not stack:
                    out.append((k0, k, '\n'.join(lines[k0 - 1:k])))
    assert not stack
    return out


e1, e2 = envs(t1), envs(t2)
check('(C) same number of top-level math environments', len(e1) == len(e2), f'{len(e1)} / {len(e2)}')
touched = [(k0, k1) for k0, k1, _ in e1 for a0, a1, _, _ in hunks
           if not (a1 < k0 or a0 > k1) and a1 >= a0]
check('(C) no hunk intersects a v1 theorem/lemma/proposition/proof/... environment', not touched, str(touched))
check('(C) every environment text byte-identical v1 -> v2',
      [x[2] for x in e1] == [x[2] for x in e2])
# the paragraph "Complete-task accounting" is inside a proof?  report where the RW-1..3 hunk lives
host = [(k0, k1) for k0, k1, _ in e1 if k0 <= 375 <= k1]
print(f'     RW-1..3 hunk host environment in v1: {host or "none (descriptive paragraph)"}')

# ---------------- (D) structural LaTeX ----------------
src = b2.decode('utf-8')
# strip verbatim blocks and comments
nov = re.sub(r'\\begin\{verbatim\}.*?\\end\{verbatim\}', '', src, flags=re.S)
nov = re.sub(r'\\verb(.).*?\1', '', nov)
nov = '\n'.join(re.sub(r'(?<!\\)%.*', '', l) for l in nov.split('\n'))
depth, bad = 0, None
for k, ch in enumerate(nov):
    if ch in '{}' and k > 0 and nov[k - 1] == '\\':
        continue
    depth += {'{': 1, '}': -1}.get(ch, 0)
    if depth < 0:
        bad = k
        break
check('(D) braces balanced', depth == 0 and bad is None, f'depth {depth}')
stack, okn = [], True
for m in re.finditer(r'\\(begin|end)\{([a-zA-Z*]+)\}', nov):
    if m.group(1) == 'begin':
        stack.append(m.group(2))
    elif not stack or stack.pop() != m.group(2):
        okn = False
check('(D) begin/end properly nested', okn and not stack)
labels = re.findall(r'\\label\{([^}]*)\}', nov)
refs = re.findall(r'\\(?:eq)?ref\{([^}]*)\}', nov)
check('(D) labels unique', len(labels) == len(set(labels)), str(len(labels)))
check('(D) every ref defined', set(refs) <= set(labels), str(sorted(set(refs) - set(labels))))
KNOWN = set('''documentclass usepackage newtheorem theoremstyle newcommand title normalsize
texttt emph author date begin end sloppy maketitle paragraph seqsplit item section label ref
eqref tfrac frac dfrac sqrt le ge in subseteq lambda theta tau cdot text cap rm pi arctan times
max mathcal sin cos tan mathit mapsto varepsilon to dots ldots xi varnothing pm eta sum rfloor
lfloor ell rho det quad qquad iff cup mathbb operatorname subset notin neq ne inf approx bigl
bigr Bigl Bigr verb'''.split()) | {'tv', 'intr', 'RR', 'ZZ'}
used = set(re.findall(r'\\([a-zA-Z]+)', nov))
check('(D) every control word known or defined', used <= KNOWN, str(sorted(used - KNOWN)))
dollar_bad = []
for n, para in enumerate(re.split(r'\n\s*\n', nov)):
    c = len(re.findall(r'(?<!\\)\$', para))
    if c % 2:
        dollar_bad.append(n)
check('(D) inline $ parity per paragraph', not dollar_bad, str(dollar_bad))
check('(D) seqsplit package loaded', '\\usepackage{seqsplit}' in src)
check('(D) \\label{sec:reduction} precedes no other label named sec:reduction; G defined there',
      'Let $G$ be the group of the eight maps' in src.split('\\label{sec:reduction}')[1])

# ---------------- (E) identity facts ----------------
cert = show('65d74da', 'certs/WP_L1176_256.txt')
v2py = show('65d74da', 'wp_verify_v2.py')
man1 = show('65d74da', 'MANIFEST_WP147.json')
hexes = set(re.findall(r'\\seqsplit\{([0-9a-f]{64})\}', src))
check('(E) inline sha256 strings are exactly {cert, v2 verifier, v1 doc, frozen v1 verifier}',
      hexes == {sha(cert), sha(v2py), sha(b1), '30cd14c96c2ead20792467c635f6ed8ef86f6ecc28cc791c9f848c432b3f6836'},
      f'{len(hexes)} hashes')
wpv1 = show('65d74da', 'wp_verify.py') if True else b''
check('(E) frozen v1 verifier wp_verify.py hash matches the text', sha(wpv1) == '30cd14c96c2ead20792467c635f6ed8ef86f6ecc28cc791c9f848c432b3f6836')
tok = cert.decode('ascii').split()
K, Li, W0, n = map(int, tok[:4])
pts = {}
for i in range(n):
    x, y, w = map(int, tok[4 + 3 * i:7 + 3 * i])
    pts[(x, y)] = w
check('(E) header K=14 Lint=75264 W0=1e9 n=1848 distinct',
      (K, Li, W0, n, len(pts)) == (14, 75264, 10 ** 9, 1848, 1848))
# independent orbit count: orbit size = 8 / |stabiliser|; #orbits of size s = #points of size s / s
maps = [lambda x, y: (x, y), lambda x, y: (Li - x, y), lambda x, y: (x, Li - y),
        lambda x, y: (Li - x, Li - y), lambda x, y: (y, x), lambda x, y: (Li - y, x),
        lambda x, y: (y, Li - x), lambda x, y: (Li - y, Li - x)]
inv = all(g(*p) in pts and pts[g(*p)] == w for p, w in pts.items() for g in maps)
check('(E) G-invariance with weights', inv)
by = Counter(8 // sum(1 for g in maps if g(*p) == p) for p in pts)
orbits = {s: c // s for s, c in by.items()}
check('(E) orbits 227 x 8 + 8 x 4', orbits == {8: 227, 4: 8} and all(c % s == 0 for s, c in by.items()), str(orbits))
tot = sum(pts.values())
check('(E) total 16973646912 = 17 W0 - 26353088', tot == 16973646912 == 17 * W0 - 26353088)
rec = json.loads(show('65d74da', 'certs/v2_replay_WP_L1176_256.json'))
check('(E) recorded replay: python 3.12.10, verifier sha = pinned', rec.get('python') == '3.12.10'
      and rec.get('verifier_sha256') == sha(v2py) and rec.get('status') == 'VERIFIED',
      f"{rec.get('python')}, {rec.get('status')}, exit {rec.get('exit_code')}")
m = json.loads(man1)
print('V2 DOC CHECK OK' if not FAIL else f'V2 DOC CHECK FAILED: {FAIL}')
sys.exit(1 if FAIL else 0)
