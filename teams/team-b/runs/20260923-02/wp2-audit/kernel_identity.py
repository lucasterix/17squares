#!/usr/bin/env python3
"""kernel_identity.py -- wp2-audit's OWN check that wp_adv_check_v2.py keeps v1's kernel.

Independent of tests_v2/ast_identity_v2.py (not imported, not copied).  Three checks:

 (A) AST: for every top-level statement of v1 (module docstring excluded) except
     `def main`, an AST-identical statement (ast.dump, no attributes) occurs in v2, in the
     same relative order.
 (B) NAME BINDING: collect every name bound at module level of v2 by ANY statement
     (assign / aug-assign / ann-assign targets incl. tuples, def, class, import aliases,
     for/with targets, walrus, global declarations inside functions, star-imports) and
     every `global` declaration inside any function of v2.  A name is "kernel-relevant" if
     it is referenced (Load) by a kernel function or is a kernel definition itself.
     Requirement: every kernel-relevant name is bound in v2 only by the statements that
     are AST-identical to v1 (no rebinding, no shadowing of builtins, no `global` writes
     from new code), and no new code writes into the kernel's mutable global `W`
     (subscript/attribute stores on W, or calls of W's mutating methods).
 (C) RUNTIME: import both files as modules (top-level code only; main() is NOT called,
     since __name__ != '__main__') and compare, for each kernel function, the code
     object recursively (bytecode, constants, names, varnames, freevars, cellvars, flags,
     arg counts, exception table; NOT line numbers), the defaults, and the final
     module-level value of every global name the code references (constants equal,
     functions identical by the same recursive comparison, builtins not shadowed).
Exit 0 iff (A), (B), (C) all hold.  Usage: python kernel_identity.py V1 V2 [--json OUT]
"""
import ast
import builtins
import importlib.util
import json
import sys
import types

KERNEL_FUNCS = ('parse_cert', 'data_checks', 'worker_init', 'beyond_sqrt2m1', 'r_floor',
                'box_test', 'run_task', 'pos_int', 'nonneg_int', 'make_tasks')


def load_src(path):
    with open(path, 'rb') as f:
        return f.read().decode('ascii')


def stmts(tree):
    body = list(tree.body)
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        body = body[1:]
    return body


def check_ast(t1, t2):
    s1 = [s for s in stmts(t1) if not (isinstance(s, ast.FunctionDef) and s.name == 'main')]
    d2 = [ast.dump(s, include_attributes=False) for s in stmts(t2)]
    pos = -1
    matched, missing = [], []
    for s in s1:
        d = ast.dump(s, include_attributes=False)
        try:
            j = d2.index(d, pos + 1)
        except ValueError:
            missing.append(ast.unparse(s)[:80])
            continue
        matched.append((ast.unparse(s).split('\n')[0][:60], j))
        pos = j
    return matched, missing


def bound_names_module(tree):
    """[(name, stmt_index)] for every module-level binding in any top-level statement,
    plus names declared global inside any function (index of the enclosing top stmt)."""
    out = []
    body = stmts(tree)
    for idx, st in enumerate(body):
        if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.append((st.name, idx))
            for n in ast.walk(st):
                if isinstance(n, ast.Global):
                    for g in n.names:
                        out.append((g, idx))
            continue
        for n in ast.walk(st):
            if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
                out.append((n.id, idx))
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                for al in n.names:
                    if al.name == '*':
                        out.append(('*', idx))
                    else:
                        out.append(((al.asname or al.name).split('.')[0], idx))
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                out.append((n.name, idx))
            elif isinstance(n, ast.Global):
                out.extend((g, idx) for g in n.names)
    return out


def check_bindings(t1, t2):
    body2 = stmts(t2)
    d1 = {ast.dump(s, include_attributes=False) for s in stmts(t1)
          if not (isinstance(s, ast.FunctionDef) and s.name == 'main')}
    unchanged_idx = {i for i, s in enumerate(body2) if ast.dump(s, include_attributes=False) in d1}
    kern_nodes = [s for s in body2 if isinstance(s, ast.FunctionDef) and s.name in KERNEL_FUNCS]
    refs = set(KERNEL_FUNCS)
    for f in kern_nodes:
        refs |= {n.id for n in ast.walk(f) if isinstance(n, ast.Name)}
    problems = []
    for name, idx in bound_names_module(t2):
        if name == '*':
            problems.append(f'star import in statement {idx}')
        elif name in refs and idx not in unchanged_idx:
            problems.append(f'kernel-relevant name {name!r} bound by new/changed statement {idx}: '
                            f'{ast.unparse(body2[idx]).splitlines()[0][:70]}')
    # writes into W (the worker-state dict) from new/changed code
    for idx, st in enumerate(body2):
        if idx in unchanged_idx:
            continue
        for n in ast.walk(st):
            if isinstance(n, (ast.Subscript, ast.Attribute)) and isinstance(n.ctx, (ast.Store, ast.Del)):
                base = n.value
                if isinstance(base, ast.Name) and base.id == 'W':
                    problems.append(f'new code stores into W in statement {idx}')
            if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                    and isinstance(n.func.value, ast.Name) and n.func.value.id == 'W'):
                problems.append(f'new code calls W.{n.func.attr} in statement {idx}')
            if isinstance(n, ast.Name) and n.id == 'W':
                problems.append(f'new code references W in statement {idx}')
    shadow_builtins = sorted(n for n, _ in bound_names_module(t2) if hasattr(builtins, n))
    return sorted(refs), problems, shadow_builtins


def code_eq(c1, c2, path, diffs):
    for attr in ('co_code', 'co_names', 'co_varnames', 'co_freevars', 'co_cellvars', 'co_argcount',
                 'co_posonlyargcount', 'co_kwonlyargcount', 'co_flags', 'co_nlocals',
                 'co_stacksize', 'co_exceptiontable', 'co_name', 'co_qualname'):
        if getattr(c1, attr) != getattr(c2, attr):
            diffs.append(f'{path}.{attr}')
    k1, k2 = c1.co_consts, c2.co_consts
    if len(k1) != len(k2):
        diffs.append(f'{path}.co_consts(len)')
        return
    for i, (a, b) in enumerate(zip(k1, k2)):
        if isinstance(a, types.CodeType) and isinstance(b, types.CodeType):
            code_eq(a, b, f'{path}.<{a.co_name}>', diffs)
        elif type(a) is not type(b) or a != b:
            diffs.append(f'{path}.co_consts[{i}]')


def all_names(c):
    s = set(c.co_names)
    for k in c.co_consts:
        if isinstance(k, types.CodeType):
            s |= all_names(k)
    return s


def import_as(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def check_runtime(p1, p2):
    m1 = import_as(p1, 'wp2audit_v1')
    m2 = import_as(p2, 'wp2audit_v2')
    diffs = []
    seen = set()
    todo = list(KERNEL_FUNCS)
    while todo:
        fn = todo.pop()
        if fn in seen:
            continue
        seen.add(fn)
        f1, f2 = getattr(m1, fn), getattr(m2, fn)
        code_eq(f1.__code__, f2.__code__, fn, diffs)
        if f1.__defaults__ != f2.__defaults__:
            diffs.append(f'{fn}.__defaults__')
        for g in sorted(all_names(f1.__code__)):
            in1, in2 = hasattr(m1, g), hasattr(m2, g)
            if in1 != in2:
                diffs.append(f'{fn}: global {g!r} bound in one module only')
                continue
            if not in1:
                continue   # builtin or attribute name; not shadowed in either module
            v1, v2 = getattr(m1, g), getattr(m2, g)
            if isinstance(v1, types.FunctionType):
                if isinstance(v2, types.FunctionType) and v1.__name__ == g:
                    todo.append(g)
                else:
                    diffs.append(f'{fn}: global {g!r} differs in kind')
            elif isinstance(v1, types.ModuleType):
                if v1 is not v2:
                    diffs.append(f'{fn}: module {g!r} differs')
            elif isinstance(v1, type):
                if v1.__name__ != v2.__name__ or v1.__mro__[1:] != v2.__mro__[1:] \
                        and not (issubclass(v1, Exception) and issubclass(v2, Exception)):
                    diffs.append(f'{fn}: class {g!r} differs')
            elif isinstance(v1, dict):
                if v1 != v2 or v1 is v2:
                    diffs.append(f'{fn}: dict {g!r} differs (or shared)')
            elif callable(v1):
                if v1 is not v2:
                    diffs.append(f'{fn}: callable {g!r} differs ({v1!r} vs {v2!r})')
            else:
                if type(v1) is not type(v2) or v1 != v2:
                    diffs.append(f'{fn}: value of {g!r} differs')
    return sorted(seen), diffs


def main(argv):
    p1, p2 = argv[1], argv[2]
    out = argv[argv.index('--json') + 1] if '--json' in argv else None
    s1, s2 = load_src(p1), load_src(p2)
    t1, t2 = ast.parse(s1), ast.parse(s2)
    matched, missing = check_ast(t1, t2)
    refs, bind_problems, shadow = check_bindings(t1, t2)
    funcs, rt_diffs = check_runtime(p1, p2)
    asserts = [p for p, t in ((p1, t1), (p2, t2)) if any(isinstance(n, ast.Assert) for n in ast.walk(t))]
    ok = not missing and not bind_problems and not rt_diffs and not shadow
    res = {'v1': p1, 'v2': p2, 'A_ast_matched_in_order': len(matched), 'A_missing': missing,
           'A_matched': [m for m, _ in matched],
           'B_kernel_relevant_names': refs, 'B_problems': bind_problems,
           'B_module_names_shadowing_builtins': shadow,
           'C_functions_compared': funcs, 'C_diffs': rt_diffs,
           'files_with_assert': asserts,
           'verdict': 'KERNEL IDENTICAL' if ok else 'KERNEL DIFFERS'}
    txt = json.dumps(res, indent=1)
    print(txt)
    if out:
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            f.write(txt + '\n')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
