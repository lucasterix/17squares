"""Exact checks for objection audit46198 item 9 (frozen evidence of EXT46198).
Inputs: inputs/ (byte copies via git show a0672b0:research/master/global-geometry-20260925/<file>).
Replay: /opt/homebrew/bin/python3 check_item9.py   -> ITEM9_CHECKS_PASS
Fractions only; no floats.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib, json, re
B = Path(__file__).resolve().parent; I = B/'inputs'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
RAT = re.compile(r'^[1-9][0-9]*/[1-9][0-9]*$')
out = {}
cert = I/'candidate_46198.json'; CS = sha(cert)
assert CS == '55bd4599a2b343456f375b977f82bac71fa1800d5803b4139f33e7036b610056'
assert sha(I/'scan_bounded_L.js') == '78b6322d485246c7d99e433f95a7702f2425305f6956ae817f14fbb450527772'
c = json.loads(cert.read_text())
# 9b: certificate L, A, bound are strict p/q with p,q>0; exact relations
for k in ('L', 'A', 'bound'):
    assert isinstance(c[k], str) and RAT.match(c[k]), k
L, A, bound = F(c['L']), F(c['A']), F(c['bound'])
assert A == F(99853, 100000) and bound == F(23099, 5000) and L == A*bound
D = c['coordinate_denominator']; assert D == 10**9
LN, LD = map(int, c['L'].split('/'))
assert LN*D % LD == 0; LONG = LN*D//LD
assert LONG == 4613008894 and LONG < 2**53 and F(LONG, D) == L
M, Gc = c['budget_units'], c['minimum_units']
assert 17*Gc - M == 8 > 0                      # 9d: certificate threshold suffices
out['cert'] = dict(L=c['L'], A=c['A'], bound=c['bound'], LONG=LONG, M=M, threshold=Gc)
# 9a: the frozen runs were made with A = c.A exactly
DEFAULT_A = F(99974999999, 10**11)
rows = {}
for lo, hi in [(0, 3926), (3926, 7853)]:
    r = json.loads((I/f'global_gate/range-{lo}-{hi}.json').read_text())
    run = json.loads((I/f'global_gate/range-{lo}-{hi}.run.json').read_text())
    cmd = run['command']
    assert run['exit_code'] == 0 and run['timeout'] is False and run['range'] == [lo, hi]
    assert cmd[1].endswith('/scan_bounded_L.js') and cmd[3].endswith('/candidate_46198.json')
    opt = dict(zip(cmd[2::2], cmd[3::2]))
    assert opt['--A'] == '99853/100000' and F(opt['--A']) == A
    assert opt['--expected-sha'] == CS and int(opt['--start']) == lo and int(opt['--stop']) == hi
    assert RAT.match(r['parent_side']) and F(r['parent_side']) == A and r['parent_side'] == opt['--A']
    assert r['certificate_sha256'] == CS and r['status'] == 'PASS_EXACT_MOVABLE_SUPPORT_SCAN'
    assert r['complete'] is True and r['range'] == r['requested_range'] == [lo, hi] and r['escape_rows'] == []
    assert [x['row'] for x in r['rows']] == list(range(lo, hi))
    assert r['budget_units'] == M and r['atoms'] == 8988 and r['thresholds'] == 2008
    for x in r['rows']:
        assert x['minimum_units'] >= Gc; rows[x['row']] = x['minimum_units']
    assert r['minimum_units'] == min(x['minimum_units'] for x in r['rows'])
assert sorted(rows) == list(range(len(c['entries']))) == list(range(7853))
Gamma = min(rows.values()); assert Gamma == 1000020517 and 17*Gamma - M == 1921433
RUN = json.loads((I/'global_gate/RUN.json').read_text())
assert RUN['certificate_sha256'] == CS and [x['command'] for x in RUN['runs']] == [
    json.loads((I/f'global_gate/range-{a}-{b}.run.json').read_text())['command'] for a, b in [(0, 3926), (3926, 7853)]]
out['frozen'] = dict(parent_side='99853/100000 in both ranges and both commands', rows=7853, Gamma=Gamma, surplus=17*Gamma-M)
# Static: in the frozen scanner, ASTR is the ONLY source of A, and parent_side echoes ASTR
js = (I/'scan_bounded_L.js').read_text()
assert js.count("ASTR=arg('--A','99974999999/100000000000')") == 1
assert len(re.findall(r'\bASTR\b', js)) == 3                 # definition, A=F(ASTR), parent_side:ASTR
assert js.count('A=F(ASTR)') == 1 and js.count('parent_side:ASTR') == 1
assert len(re.findall(r'(?<![\w.])A\.', js)) == 1 and js.count('rr=A.mul(m).div(TWO)') == 1
assert 'c.A' not in js and "c['A']" not in js
# Domain monotonicity in A (exact, all rows): H_j(A) = L/2 - (A/2) min(w(a), w(b)), w(u)=((1-u^2)+2u)/(1+u^2)
def w(u): return (1 - u*u + 2*u) / (1 + u*u)
unsafe = 0; minH = None
for e in c['entries']:
    a, b = F(e[0]), F(e[1]); m = min(w(a), w(b)); assert m > 0
    H = L/2 - A*m/2; Hd = L/2 - DEFAULT_A*m/2
    assert H > 0 and Hd < H; unsafe += 1
    minH = H if minH is None or H < minH else minH
out['monotone'] = dict(rows_where_default_A_shrinks_domain=unsafe, note='dH/dA = -min w/2 < 0: A_used > A is unsafe, A_used <= A is safe; frozen A_used = A')
# Gate cross-guard: GLOBAL_CANDIDATE_CHECKS independent rows (kernel reads A from the certificate) equal frozen rows
g = json.loads((I/'GLOBAL_CANDIDATE_CHECKS.json').read_text())
sel = {x['row']: x['min_units'] for x in g['independent_selected_rows']}
assert all(rows[k] == v for k, v in sel.items()) and 2474 in sel
out['gate_selected_rows_agree'] = sel
(B/'check_item9.out.json').write_text(json.dumps(out, indent=1) + '\n')
print('ITEM9_CHECKS_PASS')
