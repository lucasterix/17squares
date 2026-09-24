"""Non-author static checks of v1 against the frozen prototype (00050cf). Standard library, no assert.
(1) Functions trim, evaluate, remainder, sturm, variations, compare_reference, vertices: identical
    source text and identical AST.  verify(): identical AST after deleting exactly the one inserted
    `if` statement (the A7b member check) at the top of the rows loop.
(2) The embedded U: PINNED_COEFFICIENTS_DESC / PINNED_INTERVAL (read by ast from v1, not imported)
    equal the frozen reference_U.json (git show 00050cf) and archive PL_c (ast); digest recomputed;
    my own Sturm chain (primitive integer pseudo-remainders, independent of the producer) shows
    exactly one real root in (9351/2000, 11689/2500), PL square-free, and the root lies in
    (4.67553009360455, 4.67553009360456); V=11689/2500 lies above it.
Usage: python3 -B my_static_diff.py ; last line STATIC OK / STATIC PROBLEMS."""
import ast, json, hashlib, subprocess, sys
from fractions import Fraction as F
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
probs = []
proto_src = (HERE/'proto'/'verify_rational_packing.py').read_text()
v1_src = (HERE/'work'/'v1'/'verify_rational_packing_v1.py').read_text()
P, Q = ast.parse(proto_src), ast.parse(v1_src)
fp = {n.name: n for n in P.body if isinstance(n, ast.FunctionDef)}
fq = {n.name: n for n in Q.body if isinstance(n, ast.FunctionDef)}
for name in ('trim', 'evaluate', 'remainder', 'sturm', 'variations', 'compare_reference', 'vertices'):
    same_src = ast.get_source_segment(proto_src, fp[name]) == ast.get_source_segment(v1_src, fq[name])
    same_ast = ast.dump(fp[name]) == ast.dump(fq[name])
    print('%-18s source identical %s, AST identical %s' % (name, same_src, same_ast))
    if not (same_src and same_ast): probs.append(name)
# decorators: reference keeps lru_cache
print('reference() decorators proto/v1:', [ast.unparse(d) for d in fp['reference'].decorator_list], [ast.unparse(d) for d in fq['reference'].decorator_list])
vq = fq['verify']
loops = [n for n in ast.walk(vq) if isinstance(n, ast.For) and ast.unparse(n.target) == 'row']
body = loops[0].body
inserted = body[0]
print('inserted statement in rows loop:', ast.unparse(inserted).splitlines()[0])
loops[0].body = body[1:]
same_verify = ast.dump(vq) == ast.dump(fp['verify'])
print('verify() AST identical after removing the one inserted if:', same_verify)
if not same_verify: probs.append('verify')
# (2) embedded U
consts = {}
for node in Q.body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        if node.targets[0].id in ('PINNED_COEFFICIENTS_DESC', 'PINNED_INTERVAL', 'PINNED_U_DEFINITION_SHA256',
                                  'PINNED_REFERENCE_FILE_SHA256', 'MAX_DIGITS'):
            consts[node.targets[0].id] = ast.literal_eval(node.value)
coef, interval = list(consts['PINNED_COEFFICIENTS_DESC']), list(consts['PINNED_INTERVAL'])
ref_raw = (HERE/'proto'/'reference_U.json').read_bytes()
ref = json.loads(ref_raw)
ok = (hashlib.sha256(ref_raw).hexdigest() == consts['PINNED_REFERENCE_FILE_SHA256']
      and [int(c) for c in ref['coefficients_descending']] == coef
      and [F(x) for x in ref['isolating_interval']] == [F(x) for x in interval] and list(ref['isolating_interval']) == interval)
print('embedded constants equal frozen reference_U.json (and its sha256 is the pinned one):', ok); ok or probs.append('ref')
arch = ROOT/'archive'/'legacy_workspace'/'root_exact3.py'
pl = None
for node in ast.walk(ast.parse(arch.read_text())):
    if isinstance(node, ast.Assign) and any(getattr(t, 'id', None) == 'PL_c' for t in node.targets):
        pl = ast.literal_eval(node.value)
ok = pl == coef and hashlib.sha256(arch.read_bytes()).hexdigest().startswith('e09308b6')
print('archive PL_c equals embedded coefficients; archive sha256 e09308b6...:', ok); ok or probs.append('arch')
canon = json.dumps({'coefficients_descending': coef, 'isolating_interval': interval}, separators=(',', ':'))
dg = hashlib.sha256(canon.encode('ascii')).hexdigest()
print('recomputed U digest', dg, '== pinned:', dg == consts['PINNED_U_DEFINITION_SHA256']); dg == consts['PINNED_U_DEFINITION_SHA256'] or probs.append('digest')
# own Sturm with integer (primitive) pseudo-remainders
def ev(c, x):  # ascending
    y = F(0)
    for a in reversed(c): y = y*x + a
    return y
def prem(a, b):  # remainder of a by b over Q, ascending lists of Fractions
    a = a[:]
    while len(a) >= len(b) and any(a):
        k = len(a)-len(b); q = a[-1]/b[-1]
        for i, bb in enumerate(b): a[i+k] -= q*bb
        while a and a[-1] == 0: a.pop()
    return a
p = [F(c) for c in reversed(coef)]
chain = [p, [i*p[i] for i in range(1, len(p))]]
while True:
    r = prem(chain[-2], chain[-1])
    if not r: break
    chain.append([-x for x in r])
def var(x):
    s = [ev(c, x) for c in chain]; s = [v for v in s if v != 0]
    return sum((a > 0) != (b > 0) for a, b in zip(s, s[1:]))
lo, hi = F(interval[0]), F(interval[1])
sqfree = len(chain[-1]) == 1
n_in = var(lo) - var(hi)
n_dec = var(F('4.67553009360455')) - var(F('4.67553009360456'))
n_real = var(F(-10**6)) - var(F(10**6))
print('square-free:', sqfree, '| roots in bracket:', n_in, '| roots in (4.67553009360455, 4.67553009360456):', n_dec,
      '| real roots total:', n_real, '| hi == V:', hi == F(11689, 2500))
if not (sqfree and n_in == 1 and n_dec == 1 and hi == F(11689, 2500)): probs.append('sturm')
print('STATIC OK' if not probs else 'STATIC PROBLEMS %s' % probs)
sys.exit(0 if not probs else 1)
