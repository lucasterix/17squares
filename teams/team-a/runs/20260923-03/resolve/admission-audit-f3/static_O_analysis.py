"""Static (non-executing) analysis of what `python -O` removes from a test file.

Usage: /opt/homebrew/bin/python3 static_O_analysis.py FILE [FILE ...]
       /opt/homebrew/bin/python3 static_O_analysis.py --show-stripped FILE

Nothing in FILE is executed. For each file this script
  1. parses the AST and lists every `assert` statement with the calls it contains
     (calls inside an assert are not evaluated at all under -O);
  2. lists the explicit `raise` statements and the uses of `__debug__`;
  3. compiles the source twice WITHOUT executing it, with optimize=0 and optimize=1
     (optimize=1 is the compile-time level that -O selects), and compares the code
     objects recursively on co_code, co_names and non-code constants;
  4. counts assert-only instructions (LOAD_ASSERTION_ERROR, or LOAD_COMMON_CONSTANT
     AssertionError on 3.14), emitted only by assert statements.

Language fact used (Python reference, 'The assert statement'): `assert e` is
equivalent to `if __debug__: if not e: raise AssertionError`, and no code is emitted
for it when optimization is requested at compile time. Step 3 confirms this
mechanically for the given file. If the two compilations are identical, running
the file with or without -O executes the same bytecode.

The script never runs python -O and never executes the analysed file.
Exit 0 always (it is a report), exit 2 on unreadable input.
"""
import ast
import dis
import hashlib
import sys
import types


def calls_in(node):
    out = []
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call):
            out.append(ast.unparse(sub.func))
    return out


def code_signature(co):
    """Recursive signature: bytecode, names, non-code constants, nested code."""
    consts = []
    nested = []
    for c in co.co_consts:
        if isinstance(c, types.CodeType):
            nested.append(code_signature(c))
        else:
            consts.append(repr(c))
    return (co.co_name, co.co_code, tuple(co.co_names), tuple(consts), tuple(nested))


def diff_names(a, b, path=''):
    """Names of code objects whose signatures differ."""
    out = []
    here = path + '/' + a[0]
    if a[:4] != b[:4]:
        out.append(here)
    for x, y in zip(a[4], b[4]):
        out.extend(diff_names(x, y, here))
    if len(a[4]) != len(b[4]):
        out.append(here + ' (nested count differs)')
    return out


def is_assert_load(ins):
    # Python <= 3.13: LOAD_ASSERTION_ERROR; Python 3.14: LOAD_COMMON_CONSTANT AssertionError.
    # An explicit `raise AssertionError(...)` uses LOAD_GLOBAL and is NOT counted.
    return (ins.opname == 'LOAD_ASSERTION_ERROR' or
            (ins.opname == 'LOAD_COMMON_CONSTANT' and 'AssertionError' in (ins.argrepr or '')))


def count_assertion_loads(co):
    n = sum(1 for ins in dis.get_instructions(co) if is_assert_load(ins))
    for c in co.co_consts:
        if isinstance(c, types.CodeType):
            n += count_assertion_loads(c)
    return n


def analyse(path):
    try:
        raw = open(path, 'rb').read()
        src = raw.decode('utf-8')
    except OSError as exc:
        print('cannot read', path, exc)
        return 2
    tree = ast.parse(src)
    asserts = [n for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    raises = [n for n in ast.walk(tree) if isinstance(n, ast.Raise)]
    debug_uses = [n for n in ast.walk(tree)
                  if isinstance(n, ast.Name) and n.id == '__debug__']
    print('FILE', path)
    print('  sha256', hashlib.sha256(raw).hexdigest())
    print('  assert statements:', len(asserts))
    for n in asserts:
        c = calls_in(n.test)
        print('    line %d: calls inside = %s' % (n.lineno, ', '.join(c) if c else '(none)'))
    print('  explicit raise statements:', len(raises))
    for n in raises:
        print('    line %d: %s' % (n.lineno, ast.unparse(n)[:90]))
    print('  uses of __debug__:', len(debug_uses))
    co0 = compile(src, path, 'exec', optimize=0)
    co1 = compile(src, path, 'exec', optimize=1)
    s0, s1 = code_signature(co0), code_signature(co1)
    same = (s0 == s1)
    print('  assert-only AssertionError loads: optimize=0 -> %d, optimize=1 -> %d'
          % (count_assertion_loads(co0), count_assertion_loads(co1)))
    print('  compiled code identical at optimize=0 and optimize=1:', same)
    if not same:
        print('  code objects that differ:', ', '.join(diff_names(s0, s1)))
    return 0


class _StripAsserts(ast.NodeTransformer):
    """Delete assert statements (what optimize>=1 does); keep bodies non-empty."""

    def visit_Assert(self, node):
        return None

    def generic_visit(self, node):
        super().generic_visit(node)
        for field in ('body', 'orelse', 'finalbody'):
            seq = getattr(node, field, None)
            if isinstance(seq, list) and field == 'body' and not seq:
                setattr(node, field, [ast.Pass()])
        return node


def show_stripped(path):
    """Print the source with every assert removed: the statements that still run under -O."""
    src = open(path, encoding='utf-8').read()
    tree = _StripAsserts().visit(ast.parse(src))
    ast.fix_missing_locations(tree)
    print(ast.unparse(tree))
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] == '--show-stripped':
        return show_stripped(argv[2])
    rc = 0
    for p in argv[1:]:
        rc = max(rc, analyse(p))
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv))
