#!/usr/bin/env python3
"""kernel_diff_own.py -- Team A's own v1 -> v2 comparison of Team B's independent WP checker
(Task 3 of wp2-review).  Reads v1 (0759458b...) and v2 (7d59987e...) at 12d1f95 with `git show`;
parses, never imports or executes them.  Independent of Team B's ast_identity_v2.py (whose
blind spots for rebinding mutants are reported by Team B's own internal audit, F1).

 K1  byte region from 'import argparse' to the end of make_tasks(): identical up to trailing
     blank lines (the geometry decision path: parser, data checks, worker_init,
     beyond_sqrt2m1, r_floor, box_test, run_task, option parsers, top grid).
 K2  every v1 top-level statement other than the docstring and main() has an AST-identical
     counterpart in v2, in the same order.
 K3  NEW code in v2 (all module-level statements not in v1, and the whole of main() and the
     new helpers) never binds, deletes, imports over or stores into (attribute / subscript)
     any kernel name; no `global`/`nonlocal` anywhere; no star import; no `exec`/`eval`/
     `setattr`/`globals()`/`__code__` use.
 K4  the calls through which main() drives the kernel are textually identical in v1 and v2
     (parse_cert, data_checks, make_tasks, Pool(... initializer=worker_init ...),
     pool.imap_unordered(run_task, todo, chunksize=1)).
 K5  the ordered list of main()'s top-level guards `if COND: return finish(..., CODE)` from
     the traversal onwards: v2 = v1 (same conditions and codes) followed by the WP-2 guards
     `if a.resume -> 4` and `require_fresh_provenance -> 3`.
Self-test: 6 kernel-altering mutants of v2 (including Team B F1's rebinding kinds) must be
flagged.  Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/wp2-review/kernel_diff_own.py
"""
import ast
import hashlib
import subprocess
import sys

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
REV = '12d1f9586f0992017f9b041754e110b9e385676e'
D = 'teams/team-b/runs/20260923-01/wp147-adv/'
PIN1 = '0759458b734b37614c759b45a91be683b3d9ce6c3c425d324e182c6ee5c5f3d2'
PIN2 = '7d59987e6ff22f92ac6df01e1b0b07a10f3fe9d607f6501e59dc6b96a14c9cac'


def show(p):
    return subprocess.run([GIT, 'show', f'{REV}:{D}{p}'], capture_output=True, check=True).stdout


def region(s):
    a = s.index('\nimport argparse\n') + 1
    b = s.index('\ndef make_tasks(')
    c = s.index('\n    return tasks, H, TMS, ok\n', b) + len('\n    return tasks, H, TMS, ok\n')
    return s[a:c]


def kernel_names(t1):
    names = set()
    for n in t1.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name != 'main':
            names.add(n.name)
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                for x in ast.walk(t):
                    if isinstance(x, ast.Name):
                        names.add(x.id)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for al in n.names:
                names.add((al.asname or al.name).split('.')[0])
    return names


def top_guards(fn):
    out = []
    for n in fn.body:
        if isinstance(n, ast.If) and isinstance(n.body[-1], ast.Return) and isinstance(n.body[-1].value, ast.Call) \
                and ast.unparse(n.body[-1].value.func) == 'finish':
            out.append((ast.unparse(n.test), ast.unparse(n.body[-1].value.args[1])))
        if isinstance(n, ast.Try):
            for s in n.body:
                if 'require_fresh_provenance' in ast.unparse(s):
                    out.append(('require_fresh_provenance', ast.unparse(n.handlers[0].body[-1].value.args[1])))
    return out


def analyse(v1, v2):
    ok = {}
    s1, s2 = v1.decode('ascii'), v2.decode('ascii')
    ok['K1_region_identical'] = region(s1).rstrip('\n') == region(s2).rstrip('\n')
    t1, t2 = ast.parse(s1), ast.parse(s2)
    old = [n for n in t1.body[1:] if not (isinstance(n, ast.FunctionDef) and n.name == 'main')]
    dumps2 = [ast.dump(n) for n in t2.body[1:]]
    pos, k2 = -1, True
    for n in old:
        d = ast.dump(n)
        try:
            j = dumps2.index(d, pos + 1)
        except ValueError:
            k2 = False
            break
        pos = j
    ok['K2_ast_identical_in_order'] = k2
    kn = kernel_names(t1)
    old_d = set(ast.dump(n) for n in old)
    new_nodes = [n for n in t2.body[1:] if ast.dump(n) not in old_d]
    bad = []
    for top in new_nodes:
        is_fn = isinstance(top, (ast.FunctionDef, ast.ClassDef))
        if is_fn and top.name in kn:
            bad.append(f'redefines {top.name}')
        for n in ast.walk(top):
            if isinstance(n, (ast.Global, ast.Nonlocal)):
                bad.append('global/nonlocal')
            if isinstance(n, ast.ImportFrom) and any(al.name == '*' for al in n.names):
                bad.append('star import')
            if isinstance(n, (ast.Import, ast.ImportFrom)) and not is_fn:
                for al in n.names:
                    if (al.asname or al.name).split('.')[0] in kn:
                        bad.append(f'import rebinds {al.name}')
            if isinstance(n, (ast.Name,)) and isinstance(n.ctx, (ast.Store, ast.Del)) and n.id in kn:
                # module-level stores rebind kernel names; function-level stores are local unless global
                if not is_fn:
                    bad.append(f'module-level store to {n.id}')
            if isinstance(n, (ast.Attribute, ast.Subscript)) and isinstance(n.ctx, (ast.Store, ast.Del)):
                base = n.value
                while isinstance(base, (ast.Attribute, ast.Subscript)):
                    base = base.value
                if isinstance(base, ast.Name) and base.id in kn:
                    bad.append(f'store into {ast.unparse(n)}')
            if isinstance(n, ast.Call) and ast.unparse(n.func) in ('exec', 'eval', 'setattr', 'globals', 'vars',
                                                                    'delattr', '__import__', 'compile'):
                bad.append(f'call {ast.unparse(n.func)}')
            if isinstance(n, ast.Attribute) and n.attr in ('__code__', '__globals__', '__dict__', '__defaults__'):
                bad.append(f'dunder {n.attr}')
    ok['K3_new_code_touches_no_kernel_name'] = not bad
    ok['K3_findings'] = sorted(set(bad))
    main1 = [n for n in t1.body if isinstance(n, ast.FunctionDef) and n.name == 'main'][0]
    main2 = [n for n in t2.body if isinstance(n, ast.FunctionDef) and n.name == 'main'][0]

    def kcalls(fn):
        out = set()
        for n in ast.walk(fn):
            if isinstance(n, ast.Call):
                u = ast.unparse(n)
                if any(u.startswith(k + '(') for k in ('parse_cert', 'data_checks', 'make_tasks', 'Pool',
                                                        'pool.imap_unordered')):
                    out.add(u)
        return out
    c1, c2 = kcalls(main1), kcalls(main2)
    ok['K4_kernel_calls_identical'] = c1 == c2 and len(c1) == 5
    g1, g2 = top_guards(main1), top_guards(main2)
    # map numeric v1 codes to v2 constant names
    names = {'0': 'EXIT_VERIFIED', '1': 'EXIT_NOT_VERIFIED', '2': 'EXIT_BAD_INPUT', '3': 'EXIT_INCOMPLETE'}
    g1n = [(c, names.get(k, k)) for c, k in g1]
    ok['K5_guard_sequence'] = (g2[:len(g1n)] == g1n and
                               g2[len(g1n):] == [('a.resume', 'EXIT_CONDITIONAL'),
                                                 ('require_fresh_provenance', 'EXIT_INCOMPLETE')])
    ok['K5_v1_guards'] = g1n
    return ok


MUTANTS = {
    'module_rebind_tuple': ("MAX_DEC_DIGITS = 400", "MAX_DEC_DIGITS = 400\nEXX, _z = 31, 0"),
    'module_augassign': ("MAX_DEC_DIGITS = 400", "MAX_DEC_DIGITS = 400\nEXX += 1"),
    'global_in_main': ("    mode = 'resume' if a.resume else 'fresh'\n",
                       "    mode = 'resume' if a.resume else 'fresh'\n    global EXX\n    EXX = 31\n"),
    'code_swap': ("MAX_DEC_DIGITS = 400", "MAX_DEC_DIGITS = 400\nr_floor.__code__ = beyond_sqrt2m1.__code__"),
    'store_into_W': ("    mode = 'resume' if a.resume else 'fresh'\n",
                     "    mode = 'resume' if a.resume else 'fresh'\n    W['h'] = 0\n"),
    'box_test_changed': ("                    if A * a0 + B * b0 + C * E > 0 or A * a1 + B * b1 + C * E > 0:",
                         "                    if A * a0 + B * b0 + C * E > 1 or A * a1 + B * b1 + C * E > 0:"),
    'imap_changed': ("pool.imap_unordered(run_task, todo, chunksize=1)", "pool.imap_unordered(run_task, todo[1:], chunksize=1)"),
}
MUST = ['K1_region_identical', 'K2_ast_identical_in_order', 'K3_new_code_touches_no_kernel_name',
        'K4_kernel_calls_identical', 'K5_guard_sequence']


def main():
    if not __debug__:
        raise RuntimeError('do not run with -O')
    v1, v2 = show('wp_adv_check.py'), show('wp_adv_check_v2.py')
    pins = hashlib.sha256(v1).hexdigest() == PIN1 and hashlib.sha256(v2).hexdigest() == PIN2
    ok = analyse(v1, v2)
    print('pins:', pins)
    for k in MUST + ['K3_findings', 'K5_v1_guards']:
        print(f'{k}: {ok[k]}')
    good = pins and all(ok[k] is True for k in MUST)
    print('KERNEL DIFF (own):', 'GEOMETRY PATH UNCHANGED; main adds only the WP-2 guards' if good else 'FAILED')
    s2 = v2.decode('ascii')
    flagged = 0
    for name, (old, new) in MUTANTS.items():
        if s2.count(old) != 1:
            raise RuntimeError(f'{name}: pattern count {s2.count(old)}')
        m = analyse(v1, s2.replace(old, new).encode('ascii'))
        bad = [k for k in MUST if m[k] is not True]
        flagged += bool(bad)
        print(f'  self-test mutant {name}: {"FLAGGED by " + ",".join(bad) if bad else "NOT FLAGGED"}')
    print(f'self-test: {flagged}/{len(MUTANTS)} mutants flagged')
    return 0 if good and flagged == len(MUTANTS) else 1


if __name__ == '__main__':
    sys.exit(main())
