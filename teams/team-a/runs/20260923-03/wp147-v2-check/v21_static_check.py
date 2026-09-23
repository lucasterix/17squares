#!/usr/bin/env python3
"""v21_static_check.py -- Team A worker wp147-v2-check (non-author).  Item 2, static part.

Compares the pinned wp_verify_v2.py (65d74da, sha256 67d20201...f068) with
wp_verify_v2_1.py (5849d32, sha256 1d76cf4f...6f3d), both read with `git show`.
  (1) every top-level definition: AST-identical, or in the enumerated liveness set;
  (2) the line-diff hunks equal an enumerated list (docstring/usage/imports/VERSION/constants,
      worker_init SIGTERM, new helpers _exited/bounded_shutdown, traverse shutdown call,
      main pool_shutdown record, __main__ os._exit);
  (3) traverse(): after deleting the three inserted statements and restoring the v2 shutdown
      call, its AST equals v2's traverse();
  (4) main(): after deleting the inserted pool_shutdown record/print, its AST equals v2's;
  (5) the EXIT_* constants and the only `return` of main that can yield 0.
Replay (worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp147-v2-check/v21_static_check.py
Expected last line: V21 STATIC CHECK OK
"""
import ast, difflib, hashlib, subprocess, sys

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
P = 'teams/team-b/runs/20260922-01/wpoint/'
FAIL = []


def show(c, f):
    return subprocess.run([GIT, 'show', f'{c}:{P}{f}'], check=True, capture_output=True).stdout


def check(name, cond, detail=''):
    print(('OK   ' if cond else 'FAIL ') + name + (f': {detail}' if detail else ''))
    if not cond:
        FAIL.append(name)


a = show('65d74da', 'wp_verify_v2.py')
b = show('5849d32', 'wp_verify_v2_1.py')
check('sha v2', hashlib.sha256(a).hexdigest() == '67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068')
check('sha v2_1', hashlib.sha256(b).hexdigest() == '1d76cf4fc1f27f166097ad06d6bf7df23026f93c9388550220549837b99f6f3d')
check('v2 unchanged at 5849d32', show('5849d32', 'wp_verify_v2.py') == a)
sa, sb = a.decode(), b.decode()
ta, tb = ast.parse(sa), ast.parse(sb)


def defs(t):
    out = {}
    for n in t.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            out[n.name] = n
        elif isinstance(n, ast.Assign):
            for tg in n.targets:
                if isinstance(tg, ast.Name):
                    out['=' + tg.id] = n
    return out


da, db = defs(ta), defs(tb)
LIVENESS = {'worker_init', 'traverse', 'main', '=VERSION'}
NEW = {'_exited', 'bounded_shutdown', '=SHUTDOWN_GRACE', '=SHUTDOWN_INFO'}
check('no definition removed', set(da) <= set(db), str(sorted(set(da) - set(db))))
check('new definitions are exactly the liveness helpers', set(db) - set(da) == NEW,
      str(sorted(set(db) - set(da))))
diff = sorted(k for k in da if ast.dump(da[k]) != ast.dump(db[k]))
check('AST-changed definitions are exactly worker_init, traverse, main, VERSION',
      set(diff) == LIVENESS, str(diff))
same = sorted(k for k in da if k not in LIVENESS)
print(f'     AST-identical: {len(same)} definitions, incl. decide={("decide" in same)}, '
      f'process_box={("process_box" in same)}, solve_task={("solve_task" in same)}, '
      f'parse_cert_bytes={("parse_cert_bytes" in same)}, exact_checks={("exact_checks" in same)}, '
      f'build_tasks={("build_tasks" in same)}, positive_int={("positive_int" in same)}, '
      f'positive_decimal={("positive_decimal" in same)}, GuardedParser={("GuardedParser" in same)}, '
      f'_on_signal={("_on_signal" in same)}, write_log={("write_log" in same)}, '
      f'=EXIT_FOR={("=EXIT_FOR" in same)}')
for must in ('decide', 'process_box', 'solve_task', 'parse_cert_bytes', 'exact_checks',
             'build_tasks', 'positive_int', 'positive_decimal', 'GuardedParser', '_on_signal',
             'write_log', '=EXIT_FOR', 'init_globals', 'rlow', '=INT_RE', '=INTERRUPTED'):
    if must in da:
        check(f'unchanged: {must}', must in same)

# (2) hunks
la, lb = sa.split('\n'), sb.split('\n')
sm = difflib.SequenceMatcher(a=la, b=lb, autojunk=False)
h = [(op, i1 + 1, i2, j1 + 1, j2) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
for op, i1, i2, j1, j2 in h:
    print(f'     {op:7s} v2 {i1}-{i2} -> v2_1 {j1}-{j2}')
for op, i1, i2, j1, j2 in h:
    old = '\n'.join(la[i1 - 1:i2])
    new = '\n'.join(lb[j1 - 1:j2])
    print(f'     --- v2[{i1}-{i2}] {old[:90]!r}\n     +++ v2_1[{j1}-{j2}] {new[:90]!r}')


# (3) traverse with the liveness edits undone
def fn(t, name):
    return next(n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == name)


class Undo(ast.NodeTransformer):
    def visit_Expr(self, node):
        s = ast.unparse(node)
        if s.startswith('SHUTDOWN_INFO.clear()'):
            return None
        if s.startswith('SHUTDOWN_INFO.update(bounded_shutdown('):
            return ast.parse('ex.shutdown(wait=True, cancel_futures=True)').body[0]
        if s.startswith('print(f\'pool shutdown') or s.startswith('print(f"pool shutdown'):
            return None
        return node

    def visit_Assign(self, node):
        s = ast.unparse(node)
        if s == "rec['pool_shutdown'] = dict(SHUTDOWN_INFO)":
            return None
        return node

    def visit_If(self, node):
        self.generic_visit(node)
        if "SHUTDOWN_INFO.get('killed')" in ast.unparse(node.test):
            return None
        return node


tr_b = fn(tb, 'traverse')
tr_b.body = [s for s in tr_b.body]
# drop the docstring difference and the leading `pending = set()` inserted before try
tr_b_u = Undo().visit(ast.parse(ast.unparse(tr_b)))
body = tr_b_u.body[0].body
body = [s for s in body if not (isinstance(s, ast.Assign) and ast.unparse(s) == 'pending = set()')]
tr_a = fn(ta, 'traverse')
body_a = tr_a.body[1:]   # without docstring
body_b = body[1:]
check('traverse: identical AST after undoing the liveness edits (docstring excluded)',
      [ast.dump(s) for s in body_a] == [ast.dump(s) for s in body_b])
mn_b = Undo().visit(ast.parse(ast.unparse(fn(tb, 'main'))))
check('main: identical AST after removing the pool_shutdown record and print',
      ast.dump(mn_b.body[0]) == ast.dump(ast.parse(ast.unparse(fn(ta, 'main'))).body[0]))
wi_a = ast.unparse(fn(ta, 'worker_init'))
wi_b = ast.unparse(fn(tb, 'worker_init'))
check('worker_init: v2 ignores SIGINT,SIGBREAK,SIGTERM; v2_1 ignores SIGINT,SIGBREAK and sets SIGTERM default',
      "('SIGINT', 'SIGBREAK', 'SIGTERM')" in wi_a and "('SIGINT', 'SIGBREAK')" in wi_b
      and 'signal.SIG_DFL' in wi_b and 'init_globals(pts, K, Lint, W0)' in wi_b)
# (5) exit constants; the only 0-returning path
consts = {}
for n in tb.body:
    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Tuple) and \
            all(isinstance(e, ast.Name) and e.id.startswith('EXIT_') for e in n.targets[0].elts):
        consts.update(zip([e.id for e in n.targets[0].elts], ast.literal_eval(n.value)))
print(f'     exit constants: {consts}')
check('only EXIT_OK is 0', [k for k, v in consts.items() if v == 0] == ['EXIT_OK'])
src_main = ast.unparse(fn(tb, 'main'))
check('EXIT_OK used once in main, in finish(True, ...) right after the VERIFIED print',
      src_main.count('EXIT_OK') == 1 and "return finish(True, 'verified', detail, EXIT_OK, stats)" in src_main
      and src_main.index("print(f'VERIFIED") < src_main.index('EXIT_OK'))
tail = ast.unparse(tb.body[-1])
check('__main__: exit code is main()\'s return value (os._exit only when the pool thread did not stop)',
      "_code = main()" in tail and 'os._exit(_code)' in tail and 'sys.exit(_code)' in tail)
print('V21 STATIC CHECK OK' if not FAIL else f'V21 STATIC CHECK FAILED: {FAIL}')
sys.exit(1 if FAIL else 0)
