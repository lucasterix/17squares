#!/usr/bin/env python3
"""wp147-v2-check-f0 / f_static_check.py  (Team A objection resolver; own code).

Static, exact checks for the two cosmetic findings F1 and F2 of wp147-v2-check (item 1),
read directly from the immutable git blobs (git show; read-only):
  v1 document  65d74da:.../WP147_PROOF.tex      sha256 6dec42b0...31aa1
  v2 document  5849d32:.../WP147_PROOF_v2.tex   sha256 03de5608...1bcb
  verifier     65d74da:.../wp_verify_v2.py      sha256 67d20201...f068 (pinned; object only)
  verifier     5849d32:.../wp_verify_v2_1.py    sha256 1d76cf4f...6f3d (object only)
No producer code is imported or executed here; the verifier is only parsed with ast.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/resolve/wp147-v2-check-f0/f_static_check.py
Expected last line: F STATIC CHECK OK
"""
import ast, hashlib, os, re, subprocess, sys
from fractions import Fraction

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), *(['..'] * 6)))
P = 'teams/team-b/runs/20260922-01/wpoint/'
PINS = {
    ('65d74da', P + 'WP147_PROOF.tex'): '6dec42b0f93853bfe52f7b272995577d51d13b1b55ed1529288740dc29431aa1',
    ('5849d32', P + 'WP147_PROOF_v2.tex'): '03de560814764116007c4243835fc2e7283943284273e4859782d921dd721bcb',
    ('65d74da', P + 'wp_verify_v2.py'): '67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068',
    ('5849d32', P + 'wp_verify_v2_1.py'): '1d76cf4fc1f27f166097ad06d6bf7df23026f93c9388550220549837b99f6f3d',
}
N_OK = 0


def ok(cond, msg):
    global N_OK
    if not cond:
        print('FAIL:', msg)
        sys.exit(1)
    N_OK += 1
    print('ok  ', msg)


def blob(commit, path):
    raw = subprocess.run([GIT, '-C', ROOT, 'show', f'{commit}:{path}'], check=True,
                         capture_output=True).stdout
    h = hashlib.sha256(raw).hexdigest()
    ok(h == PINS[(commit, path)], f'sha256 {commit}:{path.split("/")[-1]} = {h[:8]}...{h[-4:]}')
    return raw.decode('ascii')


v1 = blob('65d74da', P + 'WP147_PROOF.tex')
v2 = blob('5849d32', P + 'WP147_PROOF_v2.tex')
src2 = blob('65d74da', P + 'wp_verify_v2.py')
src21 = blob('5849d32', P + 'wp_verify_v2_1.py')

# ---------------------------------------------------------------------------------------
# F1: the status line of the title
# ---------------------------------------------------------------------------------------
print('--- F1 (title status line)')
t1 = v1[v1.index('\\title{'):v1.index('\\author{')]
t2 = v2[v2.index('\\title{'):v2.index('\\author{')]
ok('(status: \\emph{candidate}, independent audits pending)}' in t1, 'v1 title: status candidate, independent audits pending')
ok('(status: \\emph{candidate})\\\\' in t2 and 'audits pending' not in t2, 'v2 title: status candidate, phrase "independent audits pending" absent')
ok('audits pending' not in v2, 'phrase "audits pending" occurs nowhere in v2')
about = v2[v2.index('\\paragraph{About this version'):v2.index('\\begin{abstract}') if '\\begin{abstract}' in v2 else v2.index('\\section')]
ok('The changed places are:' in about, 'v2 "About this version" paragraph enumerates "The changed places are:"')
ok(not re.search(r'title|status|audits? pending', about.split('The changed places are:')[1]),
   'the enumeration mentions neither the title nor the status phrase (unlisted edit)')
tb = 'Its\nacceptance requires the independent non-author analytic and code audits requested by the\nmaster (Team B \\tv{wp147-adv}, Team A cross-audit) and master review.'
ok(tb in v1 and tb in v2, 'body paragraph "Trusted base": acceptance requires independent audits + master review (identical in v1 and v2)')

# ---------------------------------------------------------------------------------------
# F2: the P2 parenthesis, checked against the pinned verifier's AST
# ---------------------------------------------------------------------------------------
print('--- F2 (P2 parenthesis vs wp_verify_v2.py)')
p2 = ('(an exception after it, for instance when the optional \\tv{--log}\n'
      'file cannot be written, only makes the exit code nonzero)')
ok(p2 in v2 and p2 not in v1, 'P2 parenthesis present in v2 (new text), absent in v1')


def analyse(src, label):
    tree = ast.parse(src)
    fns = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    main = fns['main']
    # (a) the VERIFIED print and what follows it in main
    idx = [i for i, s in enumerate(main.body)
           if isinstance(s, ast.Expr) and isinstance(s.value, ast.Call)
           and getattr(s.value.func, 'id', None) == 'print'
           and isinstance(s.value.args[0], ast.JoinedStr)
           and isinstance(s.value.args[0].values[0], ast.Constant)
           and str(s.value.args[0].values[0].value).startswith('VERIFIED:')]
    ok(len(idx) == 1, f'{label}: exactly one VERIFIED print, at top level of main (not inside try/if/loop)')
    rest = main.body[idx[0] + 1:]
    ok(len(rest) == 1 and isinstance(rest[0], ast.Return) and isinstance(rest[0].value, ast.Call)
       and rest[0].value.func.id == 'finish'
       and isinstance(rest[0].value.args[0], ast.Constant) and rest[0].value.args[0].value is True
       and ast.unparse(rest[0].value.args[3]) == 'EXIT_OK',
       f'{label}: the only statement after VERIFIED is "return finish(True, ..., EXIT_OK, ...)"')
    # (b) finish is called only as the value of a return statement (so at most once per run)
    calls = [n for n in ast.walk(main) if isinstance(n, ast.Call) and getattr(n.func, 'id', None) == 'finish']
    rets = [n.value for n in ast.walk(main) if isinstance(n, ast.Return) and isinstance(n.value, ast.Call)
            and getattr(n.value.func, 'id', None) == 'finish']
    ok(len(calls) == len(rets) and all(any(c is r for r in rets) for c in calls),
       f'{label}: all {len(calls)} calls of finish are "return finish(...)" (finish runs at most once)')
    # (c) body of finish
    fin = [n for n in main.body if isinstance(n, ast.FunctionDef) and n.name == 'finish'][0]
    kinds = [type(s).__name__ for s in fin.body]
    ok(kinds == ['Expr', 'If', 'Expr', 'Return'] and ast.unparse(fin.body[2]) == 'write_log(a.log, rec)'
       and ast.unparse(fin.body[3]) == 'return exit_code',
       f'{label}: finish = rec.update(...); [stats]; write_log(a.log, rec); return exit_code (no try)')
    # (d) write_log: tmp file then os.replace as the LAST statement
    wl = fns['write_log']
    ok([ast.unparse(s).split('\n')[0] for s in wl.body] ==
       ['if not path:', "tmp = path + '.tmp'", "with open(tmp, 'w', encoding='utf-8', newline='\\n') as f:",
        'os.replace(tmp, path)'],
       f'{label}: write_log = [return if no path]; write <log>.tmp; os.replace(<log>.tmp, <log>) last')
    # (e) write_log calls in main: one initial (RUNNING) and one inside finish
    wcalls = [n for n in ast.walk(main) if isinstance(n, ast.Call) and getattr(n.func, 'id', None) == 'write_log']
    ok(len(wcalls) == 2, f'{label}: write_log is called exactly twice in main (initial RUNNING record; finish)')
    init = [s for s in main.body if isinstance(s, ast.Expr) and ast.unparse(s) == 'write_log(a.log, rec)']
    ok(len(init) == 1 and main.body.index(init[0]) < idx[0], f'{label}: the initial write_log precedes the VERIFIED print')
    rec_assign = [s for s in main.body if isinstance(s, ast.Assign) and ast.unparse(s.targets[0]) == 'rec']
    ok(len(rec_assign) == 1 and "'status': 'RUNNING'" in ast.unparse(rec_assign[0]),
       f'{label}: the initial record has status RUNNING')
    # (f) no try statement in main encloses the VERIFIED print or the final return
    for t in ast.walk(main):
        if isinstance(t, ast.Try):
            inside = any(n is main.body[idx[0]] or n is rest[0] for n in ast.walk(t))
            ok(not inside, f'{label}: try at line {t.lineno} does not enclose VERIFIED/return finish')
    # (g) no excepthook override, SIGINT handler replaced by a recorder
    ok('excepthook' not in src, f'{label}: sys.excepthook is not overridden (default traceback printer)')
    onsig = fns['_on_signal']
    ok([ast.unparse(s) for s in onsig.body] == ['INTERRUPTED.append(signum)'],
       f'{label}: _on_signal only records the signal (no KeyboardInterrupt after installation)')
    loop = [s for s in main.body if isinstance(s, ast.For) and "'SIGINT'" in ast.unparse(s.iter)]
    ok(len(loop) == 1 and main.body.index(loop[0]) < idx[0] and 'signal.signal(sig, _on_signal)' in ast.unparse(loop[0]),
       f'{label}: SIGINT/SIGBREAK/SIGTERM handlers installed before the VERIFIED print')
    return tree


t2tree = analyse(src2, 'v2')
ok(src2.rstrip().endswith("if __name__ == '__main__':\n    sys.exit(main())"),
   'v2: module ends with sys.exit(main()) (an exception in main propagates uncaught)')
analyse(src21, 'v2_1')
tail21 = src21[src21.index("if __name__ == '__main__':"):]
ok(tail21.startswith("if __name__ == '__main__':\n    _code = main()\n"),
   'v2_1: _code = main() is the first statement (an exception in main propagates uncaught)')

# ---------------------------------------------------------------------------------------
# P1 (not disputed; rechecked for completeness): Fraction(s.strip()) and v > 0
# ---------------------------------------------------------------------------------------
print('--- P1 (give-up width), stdlib Fraction semantics on this interpreter')
pd = [n for n in t2tree.body if isinstance(n, ast.FunctionDef) and n.name == 'positive_decimal'][0]
ok('v = Fraction(s.strip())' in ast.unparse(pd) and 'if v <= 0:' in ast.unparse(pd)
   and 'except (ValueError, ZeroDivisionError):' in ast.unparse(pd),
   'v2: positive_decimal = Fraction(s.strip()), rejects ValueError/ZeroDivisionError and v <= 0')
acc = {'1/3': Fraction(1, 3), '0.25': Fraction(1, 4), '1e-7': Fraction(1, 10 ** 7)}
for s, v in acc.items():
    ok(Fraction(s.strip()) == v and v > 0, f'Fraction({s!r}) = {v} > 0 (accepted, exact)')
for s in ('0', '-1/3'):
    ok(Fraction(s) <= 0, f'Fraction({s!r}) <= 0 (rejected)')
for s in ('1/0', 'nan', 'inf'):
    try:
        Fraction(s)
        ok(False, f'Fraction({s!r}) should raise')
    except (ValueError, ZeroDivisionError) as e:
        ok(True, f'Fraction({s!r}) raises {type(e).__name__} (rejected)')

print(f'{N_OK} checks passed')
print('F STATIC CHECK OK')
