#!/usr/bin/env python3
"""wp147-v2-check-f0 / make_repair.py  (Team A objection resolver; own code).

Builds the PROPOSED repaired text WP147_PROOF_v2_repaired.tex (a proposal for Team B; it does
not replace Team B's file) from the immutable v2 blob by exactly two literal replacements
(F1, F2), writes repair.diff, and checks the result structurally (no TeX engine here):
  - each replacement matches exactly once;
  - every top-level theorem/lemma/proposition/definition/remark/proof/equation environment of
    v1 (65d74da) occurs byte-identically in the repaired text, and in the same order;
  - braces balance (ignoring \\{ \\} and comments), \\begin/\\end nest, labels are unique and every
    \\ref/\\eqref target is defined, the number of unescaped $ is even in every paragraph;
  - the repaired title status text equals v1's status text (only the closing brace differs);
  - the only differences from v2 are the two replaced passages.

Replay (worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/resolve/wp147-v2-check-f0/make_repair.py
Expected last line: REPAIR STRUCTURE OK
"""
import difflib, hashlib, os, re, subprocess, sys

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 6)))
P = 'teams/team-b/runs/20260922-01/wpoint/'


def blob(c, p, pin):
    raw = subprocess.run([GIT, '-C', ROOT, 'show', f'{c}:{p}'], check=True, capture_output=True).stdout
    assert hashlib.sha256(raw).hexdigest() == pin
    return raw.decode('ascii')


v1 = blob('65d74da', P + 'WP147_PROOF.tex', '6dec42b0f93853bfe52f7b272995577d51d13b1b55ed1529288740dc29431aa1')
v2 = blob('5849d32', P + 'WP147_PROOF_v2.tex', '03de560814764116007c4243835fc2e7283943284273e4859782d921dd721bcb')

F1_OLD = '(status: \\emph{candidate})\\\\\n'
F1_NEW = '(status: \\emph{candidate}, independent audits pending)\\\\\n'
F2_OLD = ('acceptance rule has passed (an exception after it, for instance when the optional \\tv{--log}\n'
          'file cannot be written, only makes the exit code nonzero). Early termination of the pool is\n')
F2_NEW = ('acceptance rule has passed (an uncaught exception after it can arise, apart from failures of\n'
          'the interpreter itself such as memory exhaustion, only while the final record of the optional\n'
          '\\tv{--log} file is written to \\tv{<log>.tmp} and renamed onto the log file, for instance when\n'
          'the disk has become full, or on POSIX systems the directory of the log file read-only, after\n'
          'the initial \\tv{RUNNING} record was written; it prints a traceback, ends the run with exit\n'
          'code $1$ and, if \\tv{--log} was given, leaves that \\tv{RUNNING} record in place). Early\n'
          'termination of the pool is\n')

NOK = 0


def ok(c, m):
    global NOK
    if not c:
        print('FAIL:', m); sys.exit(1)
    NOK += 1
    print('ok  ', m)


ok(v2.count(F1_OLD) == 1, 'F1 target occurs exactly once in v2')
ok(v2.count(F2_OLD) == 1, 'F2 target occurs exactly once in v2')
v3 = v2.replace(F1_OLD, F1_NEW).replace(F2_OLD, F2_NEW)
out = os.path.join(HERE, 'WP147_PROOF_v2_repaired.tex')
with open(out, 'w', newline='\n') as f:
    f.write(v3)
diff = list(difflib.unified_diff(v2.splitlines(True), v3.splitlines(True),
                                 'WP147_PROOF_v2.tex (5849d32)', 'WP147_PROOF_v2_repaired.tex (proposed)', n=1))
with open(os.path.join(HERE, 'repair.diff'), 'w', newline='\n') as f:
    f.writelines(diff)
hunks = [l for l in diff if l.startswith('@@')]
ok(len(hunks) == 2, f'repair.diff has exactly 2 hunks (F1, F2); sha256 of repaired text '
   f'{hashlib.sha256(v3.encode()).hexdigest()[:16]}...')

# F1: status line identical to v1's
st1 = [l for l in v1.splitlines() if l.startswith('(status:')]
st3 = [l for l in v3.splitlines() if l.startswith('(status:')]
ok(len(st1) == 1 and len(st3) == 1 and st1[0].endswith(')}') and st3[0].endswith(')\\\\')
   and st3[0][:-2] == st1[0][:-1], 'repaired status text = v1 status text (v1 closes the title with }, v2 continues with \\\\)')


def strip_comments(t):
    return '\n'.join(re.sub(r'(?<!\\)%.*$', '', l) for l in t.splitlines())


def envs(t):
    names = 'theorem|lemma|proposition|definition|remark|proof|equation|equation\\*'
    res, stack, start = [], [], None
    for m in re.finditer(r'\\(begin|end)\{([a-zA-Z*]+)\}', t):
        kind, name = m.groups()
        if kind == 'begin':
            if not stack and re.fullmatch(names, name):
                start = m.start()
            stack.append(name)
        else:
            ok_ = stack and stack[-1] == name
            if not ok_:
                return None
            stack.pop()
            if not stack and start is not None:
                res.append(t[start:m.end()]); start = None
    return res if not stack else None


# \begin{document} ... \end{document} wraps everything: take environments inside document
def body(t):
    return t[t.index('\\begin{document}') + len('\\begin{document}'):t.index('\\end{document}')]


e1, e3 = envs(body(v1)), envs(body(v3))
ok(e1 is not None and e3 is not None, '\\begin/\\end nest correctly in v1 and in the repaired text')
ok(len(e1) == 26 and e1 == e3, f'all {len(e1)} top-level math/proof environments of v1 are byte-identical, same order')

t = strip_comments(v3)
tt = t.replace('\\\\', '').replace('\\{', '').replace('\\}', '')
depth, okb = 0, True
for ch in tt:
    depth += (ch == '{') - (ch == '}')
    okb = okb and depth >= 0
ok(okb and depth == 0, 'braces balance in the repaired text')
labels = re.findall(r'\\label\{([^}]*)\}', t)
refs = set(re.findall(r'\\(?:eq)?ref\{([^}]*)\}', t))
ok(len(labels) == len(set(labels)), f'{len(labels)} labels, all unique')
ok(refs <= set(labels), f'all {len(refs)} \\ref/\\eqref targets are defined')
doc = body(t)
paras = re.split(r'\n\s*\n', doc)
bad = [i for i, p in enumerate(paras)
       if (len(re.findall(r'(?<!\\)\$', re.sub(r'\\begin\{verbatim\}.*?\\end\{verbatim\}', '', p, flags=re.S))) % 2)]
ok(not bad, f'unescaped $ count is even in all {len(paras)} paragraphs')
new_words = set(re.findall(r'\\([A-Za-z]+)', F1_NEW + F2_NEW))
ok(new_words <= {'emph', 'tv'}, f'the repair uses only the control words {sorted(new_words)} (\\tv is defined in the preamble)')
ok('\\newcommand{\\tv}{\\texttt}' in v3, '\\tv is defined as \\texttt')
ok('<reason>' in v2 and '\\tv{NOT VERIFIED: <reason>}' in v2,
   'angle brackets inside \\tv{...} are already used by v2 (\\tv{NOT VERIFIED: <reason>}); same usage in the repair')
ok('Proposition~\\ref{prop:verifier}' in v3 and 'prop:verifier' in labels, 'prop:verifier still defined and referenced')
print(f'{NOK} checks passed')
print('REPAIR STRUCTURE OK')
