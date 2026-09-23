#!/usr/bin/env python3
"""ast_identity_v2.py -- show that wp_adv_check_v2.py keeps the geometric kernel of v1.

Checks (exact, deterministic; stdlib only):
  (1) TEXT: the block of v1 from the line 'import argparse' up to (excluding) 'def main('
      occurs verbatim, once, in v2.
  (2) AST: every top-level statement of v1 other than the module docstring and main() has
      an identical ast.dump (no attributes) in v2, under the same name, in the same order;
      the names compared are listed in the output.
  (3) v2-only top-level names are listed (expected: the WP-2 helpers and constants), and
      main() is reported as the one changed definition.
  (4) neither file contains an `assert` statement;
  (5) no v2-only top-level name is referenced inside an unchanged function/class of v2.
Usage: python tests_v2/ast_identity_v2.py [--json OUT]
Exit 0 iff (1), (2), (4) and (5) hold and main is the only common name whose AST differs.
"""
import argparse
import ast
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
V1 = os.path.join(TOP, 'wp_adv_check.py')
V2 = os.path.join(TOP, 'wp_adv_check_v2.py')


def lf_text(path):
    return open(path, 'rb').read().decode('ascii').replace('\r\n', '\n')


def top_level(tree):
    """[(name, dump)] for top-level statements (docstring skipped)."""
    out = []
    for i, node in enumerate(tree.body):
        if i == 0 and isinstance(node, ast.Expr) and isinstance(getattr(node, 'value', None), ast.Constant):
            continue
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            name = node.name
        elif isinstance(node, ast.Assign):
            name = ','.join(ast.unparse(t) for t in node.targets)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            name = 'import:' + ast.unparse(node)
        elif isinstance(node, ast.If):
            name = 'if:' + ast.unparse(node.test)
        else:
            name = type(node).__name__ + ':' + ast.unparse(node)[:40]
        out.append((name, ast.dump(node, include_attributes=False)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default=None)
    a = ap.parse_args()
    t1, t2 = lf_text(V1), lf_text(V2)
    l1 = t1.split('\n')
    i0 = l1.index('import argparse')
    i1 = l1.index('def main(argv=None):')
    block = '\n'.join(l1[i0:i1])
    text_ok = t2.count(block) == 1
    a1, a2 = ast.parse(t1), ast.parse(t2)
    n1, n2 = top_level(a1), top_level(a2)
    d2 = {}
    for name, dump in n2:
        d2.setdefault(name, []).append(dump)
    identical, changed, missing = [], [], []
    for name, dump in n1:
        if name not in d2:
            missing.append(name)
        elif dump in d2[name]:
            identical.append(name)
        else:
            changed.append(name)
    names1 = {n for n, _ in n1}
    v2_only = [n for n, _ in n2 if n not in names1]
    order1 = [n for n, _ in n1 if n in identical]
    order2 = [n for n, _ in n2 if n in identical]
    order_ok = order1 == order2
    no_assert = all(not isinstance(node, ast.Assert) for tree in (a1, a2) for node in ast.walk(tree))
    # (5) no v2-only top-level name is referenced by (hence can alter) an unchanged definition
    kernel_refs = set()
    for node in a2.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in identical:
            kernel_refs |= {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
    shadow = sorted(kernel_refs & set(v2_only))
    ok = text_ok and not missing and changed == ['main'] and order_ok and no_assert and not shadow
    res = {'v1': os.path.relpath(V1, TOP), 'v2': os.path.relpath(V2, TOP),
           'text_block_lines': [i0 + 1, i1], 'text_block_verbatim_once_in_v2': text_ok,
           'ast_identical_top_level': identical, 'ast_changed_top_level': changed,
           'missing_in_v2': missing, 'v2_only_top_level': v2_only,
           'identical_names_same_order': order_ok, 'no_assert_statements': no_assert,
           'v2_only_names_referenced_by_unchanged_definitions': shadow,
           'verdict': 'KERNEL IDENTICAL (only main changed)' if ok else 'MISMATCH'}
    print(json.dumps(res, indent=2))
    if a.json:
        with open(a.json, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(res, indent=2) + '\n')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
