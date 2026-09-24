"""Own static check (non-author): for each release .py, count assert statements / __debug__ uses
(AST) and compare the marshalled code objects compiled at optimize=0 and optimize=1 (docstrings kept
at both levels, so equality means -O removes nothing).  Standard library only; nothing executed."""
import ast, marshal, sys
from pathlib import Path
ok = True
for p in sorted(Path(sys.argv[1]).glob('*.py')):
    src = p.read_text()
    tree = ast.parse(src)
    asserts = sum(isinstance(n, ast.Assert) for n in ast.walk(tree))
    debug = sum(isinstance(n, ast.Name) and n.id == '__debug__' for n in ast.walk(tree))
    c0 = marshal.dumps(compile(src, str(p), 'exec', optimize=0))
    c1 = marshal.dumps(compile(src, str(p), 'exec', optimize=1))
    same = c0 == c1
    ok &= same and asserts == 0 and debug == 0
    print('%-40s asserts=%d __debug__=%d code(opt0)==code(opt1): %s' % (p.name, asserts, debug, same))
print('O-INVARIANCE', 'OK' if ok else 'DIFFERS')
