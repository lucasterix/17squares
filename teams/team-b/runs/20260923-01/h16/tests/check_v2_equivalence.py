"""Mechanical check that each v2 checker has the same logic as its pinned v1 file (Team A note N1).

For each pair (v1 at producer commit 370fcae, v2) this script
  (a) parses both files with `ast` and normalises them:
        v1: every `assert T, M` becomes `if not (T): raise CertificateError(<msg>)`;
            imported module names h16_exact / r3_certificate become their _v2 names;
            the PASS string literal becomes the v2 PASS string;
        v2: every `raise CertificateError(...)` gets the placeholder message <msg>;
            the added `class CertificateError(Exception)` (or the alias
            `CertificateError = R.CertificateError`) is removed;
        both: the module docstring and the `if __name__ == '__main__':` block are removed;
      and requires the two normalised trees to be identical (ast.dump, no line numbers);
  (b) requires the two `__main__` blocks to be exactly the expected texts below (v2 differs only
      by catching CertificateError, printing a FAIL (v2) line and exiting with status 1);
  (c) runs v1 and v2 (plain `python`, never -O) with the same arguments and requires identical
      stdout except for the final PASS line, which must be the v1 PASS line plus " (v2)".
The v1 files are read from the working tree; tests/../MANIFEST_H16_v2.json pins their
SHA-256 (make_manifest_h16_v2.py --check verifies them against commit 370fcae).

usage (repository root):
  python teams/team-b/runs/20260923-01/h16/tests/check_v2_equivalence.py
Expected last line: V2 EQUIVALENCE PASS
"""
import ast
import os
import subprocess
import sys

TESTS = os.path.dirname(os.path.abspath(__file__))
H = os.path.dirname(TESTS)

PAIRS = [
    # v1, v2, args, v1 PASS line, v1 __main__ call, v2 __main__ call, FAIL label
    ('r3_certificate.py', 'r3_certificate_v2.py', [], 'R3 CERTIFICATE PASS',
     'main(sys.argv)', 'R3 CERTIFICATE FAIL (v2)'),
    ('r2_certificate.py', 'r2_certificate_v2.py', [], 'R2 CERTIFICATE PASS',
     'main()', 'R2 CERTIFICATE FAIL (v2)'),
    ('h16_exact.py', 'h16_exact_v2.py', ['selftest'], 'H16 EXACT SELFTEST PASS',
     'main(sys.argv)', 'H16 EXACT FAIL (v2)'),
    ('controls/random_control.py', 'controls/random_control_v2.py', [], 'RANDOM CONTROL PASS',
     'run(int(sys.argv[1]) if len(sys.argv) > 1 else 40)', 'RANDOM CONTROL FAIL (v2)'),
]
MODULE_MAP = {'h16_exact': 'h16_exact_v2', 'r3_certificate': 'r3_certificate_v2'}
MSG = '<msg>'


class EquivalenceFailure(Exception):
    pass


def check(cond, msg):
    if not cond:
        raise EquivalenceFailure(msg)


def hpath(rel):
    return os.path.join(H, *rel.split('/'))


def is_main_block(node):
    return (isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
            and isinstance(node.test.left, ast.Name) and node.test.left.id == '__name__')


def strip_module(tree):
    body = list(tree.body)
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and isinstance(body[0].value.value, str):
        body = body[1:]
    mains = [n for n in body if is_main_block(n)]
    check(len(mains) == 1, 'expected one __main__ block')
    body = [n for n in body if not is_main_block(n)]
    tree.body = body
    return tree, mains[0]


def raise_node():
    return ast.Raise(exc=ast.Call(func=ast.Name(id='CertificateError', ctx=ast.Load()),
                                  args=[ast.Constant(value=MSG)], keywords=[]), cause=None)


class V1Normaliser(ast.NodeTransformer):
    def __init__(self, pass_v1, pass_v2):
        self.pass_v1, self.pass_v2 = pass_v1, pass_v2

    def visit_Assert(self, node):
        test = self.visit(node.test)
        return ast.If(test=ast.UnaryOp(op=ast.Not(), operand=test), body=[raise_node()], orelse=[])

    def visit_Import(self, node):
        for a in node.names:
            a.name = MODULE_MAP.get(a.name, a.name)
        return node

    def visit_Constant(self, node):
        if node.value == self.pass_v1:
            return ast.Constant(value=self.pass_v2)
        return node


class V2Normaliser(ast.NodeTransformer):
    def visit_Raise(self, node):
        e = node.exc
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and e.func.id == 'CertificateError':
            return raise_node()
        return self.generic_visit(node)


def drop_certificate_error(tree):
    out = []
    removed = 0
    for n in tree.body:
        if isinstance(n, ast.ClassDef) and n.name == 'CertificateError':
            removed += 1
            continue
        if (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id == 'CertificateError'):
            removed += 1
            continue
        out.append(n)
    check(removed == 1, 'expected exactly one CertificateError definition, found %d' % removed)
    tree.body = out
    return tree


def expected_v2_main(call, fail):
    if call.startswith('main('):
        return ("if __name__ == '__main__':\n    try:\n        rc = %s\n"
                "    except CertificateError as exc:\n        print('%s: %%s' %% (exc,))\n"
                "        sys.exit(1)\n    sys.exit(rc)" % (call, fail))
    return ("if __name__ == '__main__':\n    try:\n        %s\n"
            "    except CertificateError as exc:\n        print('%s: %%s' %% (exc,))\n"
            "        sys.exit(1)" % (call, fail))


def expected_v1_main(call):
    if call.startswith('main('):
        return "if __name__ == '__main__':\n    sys.exit(%s)" % call
    return "if __name__ == '__main__':\n    %s" % call


def run(rel, args):
    r = subprocess.run([sys.executable, '-B', hpath(rel)] + list(args), capture_output=True, text=True, timeout=900)
    return r.returncode, r.stdout.splitlines()


def main():
    for v1, v2, args, pass1, call, fail in PAIRS:
        pass2 = pass1 + ' (v2)'
        src1 = open(hpath(v1), encoding='utf-8').read()
        src2 = open(hpath(v2), encoding='utf-8').read()
        t1, m1 = strip_module(ast.parse(src1))
        t2, m2 = strip_module(ast.parse(src2))
        n_assert = sum(isinstance(n, ast.Assert) for n in ast.walk(t1))
        t1 = ast.fix_missing_locations(V1Normaliser(pass1, pass2).visit(t1))
        t2 = ast.fix_missing_locations(V2Normaliser().visit(drop_certificate_error(t2)))
        check(ast.dump(t1) == ast.dump(t2), '%s: normalised AST differs from %s' % (v2, v1))
        # (b) __main__ blocks
        check(ast.get_source_segment(src1, m1) == expected_v1_main(call), '%s: unexpected v1 __main__ block' % v1)
        check(ast.get_source_segment(src2, m2) == expected_v2_main(call, fail), '%s: unexpected v2 __main__ block' % v2)
        # (c) same stdout
        rc1, o1 = run(v1, args)
        rc2, o2 = run(v2, args)
        check(rc1 == 0 and rc2 == 0, '%s / %s: exit codes %d / %d' % (v1, v2, rc1, rc2))
        check(o1[-1] == pass1 and o2[-1] == pass2, '%s: PASS lines %r / %r' % (v2, o1[-1], o2[-1]))
        check(o1[:-1] == o2[:-1], '%s: stdout differs from %s before the PASS line' % (v2, v1))
        print('[ok] %-30s = %-28s AST equal after %2d assert->raise; __main__ as specified; '
              'stdout identical (%d lines) up to "(v2)"' % (v2, v1, n_assert, len(o1)))
    print('V2 EQUIVALENCE PASS')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except EquivalenceFailure as exc:
        print('V2 EQUIVALENCE FAIL: %s' % (exc,))
        sys.exit(1)
