#!/usr/bin/env python3
"""static_acceptance_path.py -- Team A's own static (AST) analysis of the acceptance path of
Team B's wp_adv_check_v2.py at 12d1f95 (sha256 7d59987e...9cac).  Written by the non-author
wp2-review; the checker is read with `git show` and parsed, never imported or executed.

It mechanically checks the syntactic facts used by the hand proof in REPORT.txt (Task 2):
 S1  the module-level code is: definitions/constants, and one `if __name__ == '__main__':
     sys.exit(main())`; no other sys.exit / os._exit / exit / quit call anywhere; no assert.
 S2  every `return` in main() returns a call finish(verdict, code, ...); finish returns `code`.
 S3  exactly one finish call has code EXIT_VERIFIED (== 0); it is the LAST top-level statement
     of main(); no other call passes a literal 0 or a name bound to 0.
 S4  the top-level statements of main() preceding it include, in this order, an
     `if a.resume:` whose body ends in `return finish(..., EXIT_CONDITIONAL)` and has no
     else-branch, followed by a try whose body calls require_fresh_provenance(fresh, cached,
     ntask) and whose every handler ends in a return; no top-level statement between them.
 S5  `a` is bound only by `a = ap.parse_args(argv)`; no attribute of `a` is assigned.
 S6  `cached` is bound only by `cached = {}` and by `cached, rejected = load_cache(...)`,
     the latter lexically inside `if a.resume:`; `cached` is never mutated in place.
 S7  `fresh` is bound only by `fresh = {}` and written only by `fresh[rec['id']] = rec`
     inside `for rec in pool.imap_unordered(run_task, todo, ...)`.
 S8  the only print whose text starts with 'VERIFIED' is the one directly before the
     EXIT_VERIFIED finish; every other finish verdict starts with 'NOT VERIFIED' or
     'CONDITIONAL-ON-CACHE'.
 S9  the EXIT_* constants have the documented values and are never rebound.
Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/wp2-review/static_acceptance_path.py
Exit 0 iff all checks hold.
"""
import ast
import hashlib
import subprocess
import sys

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
REV = '12d1f9586f0992017f9b041754e110b9e385676e'
PATH = 'teams/team-b/runs/20260923-01/wp147-adv/wp_adv_check_v2.py'
PIN = '7d59987e6ff22f92ac6df01e1b0b07a10f3fe9d607f6501e59dc6b96a14c9cac'


def analyse(src, verbose=True):
    ok = {}
    ok['pin'] = hashlib.sha256(src).hexdigest() == PIN
    tree = ast.parse(src.decode('ascii'))
    fn = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    main_fn = fn['main']

    # S9 constants
    consts = {}
    for n in tree.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            nm = n.targets[0].id
            if nm.startswith('EXIT_'):
                consts[nm] = ast.literal_eval(n.value)
    rebinds = [n for n in ast.walk(tree) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign))
               for t in (n.targets if isinstance(n, ast.Assign) else [n.target])
               if isinstance(t, ast.Name) and t.id.startswith('EXIT_')]
    ok['S9'] = consts == {'EXIT_VERIFIED': 0, 'EXIT_NOT_VERIFIED': 1, 'EXIT_BAD_INPUT': 2,
                          'EXIT_INCOMPLETE': 3, 'EXIT_CONDITIONAL': 4} and len(rebinds) == 5
    zero_names = {k for k, v in consts.items() if v == 0}

    # S1 module-level exits and asserts
    exits = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            name = ast.unparse(f)
            if name in ('sys.exit', 'os._exit', 'exit', 'quit', 'os.abort', 'SystemExit'):
                exits.append(ast.unparse(n))
        if isinstance(n, ast.Raise) and n.exc is not None and 'SystemExit' in ast.unparse(n.exc):
            exits.append(ast.unparse(n))
    asserts = [n for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    last = tree.body[-1]
    ok['S1'] = (exits == ['sys.exit(main())'] and not asserts and isinstance(last, ast.If)
                and ast.unparse(last.test) == "__name__ == '__main__'"
                and ast.unparse(last.body[0]) == 'sys.exit(main())' and len(last.body) == 1)
    ok['S1_top_level_only_defs'] = all(isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef,
                                                      ast.ClassDef, ast.Assign, ast.Expr))
                                       for n in tree.body[:-1])

    # finish(): returns its `code` parameter; its only other effects are print and json write
    finish = [n for n in ast.walk(main_fn) if isinstance(n, ast.FunctionDef) and n.name == 'finish'][0]
    ok['finish_returns_code'] = (ast.unparse(finish.body[-1]) == 'return code'
                                 and sum(isinstance(n, ast.Return) for n in ast.walk(finish)) == 1)

    # S2 every return in main (outside finish) is `return finish(...)`
    inner = set(id(n) for n in ast.walk(finish))
    rets = [n for n in ast.walk(main_fn) if isinstance(n, ast.Return) and id(n) not in inner]
    ok['S2'] = all(isinstance(r.value, ast.Call) and ast.unparse(r.value.func) == 'finish' for r in rets)

    # S3 exactly one finish call with a zero code, and it is main's last statement
    calls = [n for n in ast.walk(main_fn) if isinstance(n, ast.Call) and ast.unparse(n.func) == 'finish']

    def code_of(c):
        a = c.args[1]
        if isinstance(a, ast.Constant):
            return a.value
        return consts.get(ast.unparse(a), ast.unparse(a))
    zero = [c for c in calls if code_of(c) == 0]
    body = main_fn.body
    ok['S3'] = (len(zero) == 1 and isinstance(body[-1], ast.Return) and body[-1].value is zero[0]
                and all(isinstance(code_of(c), int) for c in calls))
    ok['S3_codes'] = sorted({code_of(c) for c in calls})

    # S4 the two guards directly before the final statements
    idx_if = [i for i, n in enumerate(body) if isinstance(n, ast.If) and ast.unparse(n.test) == 'a.resume'
              and isinstance(n.body[-1], ast.Return)]
    idx_try = [i for i, n in enumerate(body) if isinstance(n, ast.Try)
               and any('require_fresh_provenance(fresh, cached, ntask)' == ast.unparse(s) for s in n.body)]
    s4 = False
    if len(idx_if) == 1 and len(idx_try) == 1:
        gi, ti = idx_if[0], idx_try[0]
        g, t = body[gi], body[ti]
        s4 = (ti == gi + 1 and not g.orelse and code_of(g.body[-1].value) == 4
              and all(isinstance(h.body[-1], ast.Return) and code_of(h.body[-1].value) != 0 for h in t.handlers)
              and not t.orelse and not t.finalbody and len(t.body) == 1
              and ti == len(body) - 3)          # then: print VERIFIED ..., return finish('VERIFIED', 0)
        # no `return` or `break`/`continue` inside the guard's body other than the final return
        s4 = s4 and sum(isinstance(n, ast.Return) for n in ast.walk(g)) == 1
    ok['S4'] = s4

    # S5 `a` bound once, attributes never assigned
    a_binds = [n for n in ast.walk(main_fn) if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign,
                                                                ast.For, ast.With, ast.NamedExpr))
               for t in ([n.target] if not isinstance(n, (ast.Assign, ast.With)) else
                         (n.targets if isinstance(n, ast.Assign) else [i.optional_vars for i in n.items]))
               if t is not None and any(isinstance(x, ast.Name) and x.id == 'a' for x in ast.walk(t))]
    a_attr = [n for n in ast.walk(main_fn) if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store)]
    ok['S5'] = len(a_binds) == 1 and ast.unparse(a_binds[0]) == 'a = ap.parse_args(argv)' and not a_attr
    ok['S5_no_global_nonlocal'] = not any(isinstance(n, (ast.Global, ast.Nonlocal)) for n in ast.walk(tree))

    # S6 / S7 writers of cached and fresh
    parents = {}
    for p in ast.walk(main_fn):
        for c in ast.iter_child_nodes(p):
            parents[id(c)] = p

    def ancestors(n):
        while id(n) in parents:
            n = parents[id(n)]
            yield n

    def writers(name):
        out = []
        for n in ast.walk(main_fn):
            tgts = []
            if isinstance(n, ast.Assign):
                tgts = n.targets
            elif isinstance(n, (ast.AugAssign, ast.AnnAssign)):
                tgts = [n.target]
            elif isinstance(n, ast.Delete):
                tgts = n.targets
            for t in tgts:
                for x in ast.walk(t):
                    if isinstance(x, ast.Name) and x.id == name:
                        out.append(n)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and \
                    isinstance(n.func.value, ast.Name) and n.func.value.id == name and \
                    n.func.attr in ('update', 'setdefault', 'pop', 'popitem', 'clear', '__setitem__'):
                out.append(n)
        return out
    wc = writers('cached')
    ok['S6'] = (sorted(ast.unparse(w) for w in wc) ==
                sorted(['cached = {}', 'cached, rejected = load_cache(a.progress, sig, tasks, a.maxdepth)'])
                and all(any(isinstance(p, ast.If) and ast.unparse(p.test) == 'a.resume' for p in ancestors(w))
                        for w in wc if 'load_cache' in ast.unparse(w)))
    wf = writers('fresh')
    fr = [w for w in wf if ast.unparse(w) != 'fresh = {}']
    ok['S7'] = (len(wf) == 2 and len(fr) == 1 and ast.unparse(fr[0]) == "fresh[rec['id']] = rec"
                and any(isinstance(p, ast.For) and ast.unparse(p.target) == 'rec'
                        and ast.unparse(p.iter).startswith('pool.imap_unordered(run_task, todo')
                        for p in ancestors(fr[0])))
    # `fresh` / `cached` passed only to require_fresh_provenance / dict() / membership tests
    # (i.e. not handed to any function that could mutate them other than read-only uses)
    uses = []
    for n in ast.walk(main_fn):
        if isinstance(n, ast.Call):
            for arg in n.args:
                if isinstance(arg, ast.Name) and arg.id in ('fresh', 'cached'):
                    uses.append(ast.unparse(n))
    ok['S6_S7_calls_with_fresh_or_cached'] = sorted(set(uses))

    # S8 VERIFIED texts
    texts = []
    for n in ast.walk(main_fn):
        if isinstance(n, ast.Call) and ast.unparse(n.func) in ('print', 'finish') and n.args:
            a0 = n.args[0]
            if isinstance(a0, ast.Constant) and isinstance(a0.value, str):
                texts.append((ast.unparse(n.func), a0.value))
            elif isinstance(a0, ast.JoinedStr):
                s = ''.join(v.value if isinstance(v, ast.Constant) else '{}' for v in a0.values)
                texts.append((ast.unparse(n.func), s))
    ver_prints = [t for t in texts if t[1].startswith('VERIFIED')]
    fin = [t[1] for t in texts if t[0] == 'finish']
    ok['S8'] = (len(ver_prints) == 2 and ver_prints[0][0] == 'print' and ver_prints[1] == ('finish', 'VERIFIED')
                and ast.unparse(body[-2]).startswith("print(f'VERIFIED: ")
                and all(v == 'VERIFIED' or v.startswith(('NOT VERIFIED', 'CONDITIONAL-ON-CACHE')) for v in fin))
    must = ['pin', 'S1', 'S1_top_level_only_defs', 'finish_returns_code', 'S2', 'S3', 'S4', 'S5',
            'S5_no_global_nonlocal', 'S6', 'S7', 'S8', 'S9']
    if verbose:
        for k in must + ['S3_codes', 'S6_S7_calls_with_fresh_or_cached']:
            print(f'{k}: {ok[k]}')
    return all(ok[k] is True for k in must[1:]), [k for k in must[1:] if ok[k] is not True]


# Self-test mutants (in memory, own choice): each weakens the acceptance path and must be
# flagged by at least one of S1-S9 (the pin check is excluded for mutants).
MUTANTS = {
    'drop_static_guard': [("    if a.resume:\n        # WP-2 guard 1", "    if False:\n        # WP-2 guard 1")],
    'drop_dynamic_guard': [("        require_fresh_provenance(fresh, cached, ntask)\n", "        pass\n")],
    'fresh_reads_cache': [("    if a.resume:\n        if os.path.exists(a.progress):",
                           "    if a.progress:\n        if os.path.exists(a.progress):")],
    'conditional_exit_0': [("return finish('CONDITIONAL-ON-CACHE (not a proof; rerun without --resume)', EXIT_CONDITIONAL)",
                            "return finish('CONDITIONAL-ON-CACHE (not a proof; rerun without --resume)', 0)")],
    'cache_into_fresh': [("    results = dict(cached)\n", "    fresh.update(cached)\n    results = dict(cached)\n")],
    'resume_flag_cleared': [("    mode = 'resume' if a.resume else 'fresh'\n",
                             "    mode = 'resume' if a.resume else 'fresh'\n    a.resume = False\n")],
    'guard_else_branch': [("        return finish('CONDITIONAL-ON-CACHE (not a proof; rerun without --resume)', EXIT_CONDITIONAL)\n",
                           "        return finish('CONDITIONAL-ON-CACHE (not a proof; rerun without --resume)', EXIT_CONDITIONAL)\n    else:\n        pass\n")],
    'early_verified_exit': [("    if a.max_tasks is not None or a.fault_task is not None:\n",
                             "    if a.progress == 'x':\n        return finish('VERIFIED', EXIT_VERIFIED)\n"
                             "    if a.max_tasks is not None or a.fault_task is not None:\n")],
}


def main():
    if not __debug__:
        raise RuntimeError('do not run with -O')
    src = subprocess.run([GIT, 'show', f'{REV}:{PATH}'], capture_output=True, check=True).stdout
    pin_ok = hashlib.sha256(src).hexdigest() == PIN
    allok, bad = analyse(src)
    print('pinned bytes:', pin_ok)
    print('STATIC ACCEPTANCE PATH:', 'ALL CHECKS HOLD' if (allok and pin_ok) else f'FAILED {bad}')
    text = src.decode('ascii')
    flagged = 0
    for name, reps in MUTANTS.items():
        m = text
        for old, new in reps:
            if m.count(old) != 1:
                raise RuntimeError(f'mutant {name}: pattern count {m.count(old)}')
            m = m.replace(old, new)
        mok, mbad = analyse(m.encode('ascii'), verbose=False)
        flagged += (not mok)
        print(f'  self-test mutant {name}: {"FLAGGED by " + ",".join(mbad) if not mok else "NOT FLAGGED"}')
    print(f'self-test: {flagged}/{len(MUTANTS)} mutants flagged')
    return 0 if (allok and pin_ok and flagged == len(MUTANTS)) else 1


if __name__ == '__main__':
    sys.exit(main())
