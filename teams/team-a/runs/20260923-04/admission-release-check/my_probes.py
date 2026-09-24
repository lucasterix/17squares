"""Non-author CLI probes of release v1 (and crosscheck_v1) beyond the release suite.
Standard library only; no assert; expectations are derived here, not taken from the release.
Usage: python3 -B my_probes.py ; last line PROBES OK / PROBES PROBLEMS n."""
import json, subprocess, sys, time, hashlib
from fractions import Fraction as F
from pathlib import Path
HERE = Path(__file__).resolve().parent
V1 = HERE/'work'/'v1'
PY = '/opt/homebrew/bin/python3'
T = HERE/'tmp'/'probes'; T.mkdir(parents=True, exist_ok=True)
probs = []
sys.set_int_max_str_digits(0)

def cli(prog, args, **kw):
    t0 = time.time()
    r = subprocess.run([PY, '-I', '-B', str(prog)] + [str(a) for a in args], capture_output=True, timeout=1800, **kw)
    try:
        out = json.loads(r.stdout)
    except Exception:
        out = None
    return r.returncode, out, round(time.time()-t0, 2), r.stdout

def put(name, content):
    p = T/name
    p.write_bytes(content if isinstance(content, bytes) else content.encode('utf-8'))
    return p

def expect(label, got, want):
    ok = got == want
    print('%-72s got %-10s want %-10s %s' % (label, got, want, 'ok' if ok else 'PROBLEM'))
    if not ok: probs.append(label)

def grid():
    return {'L': '5', 'squares': [{'x': str(F(2*(i % 5)+1, 2)), 'y': str(F(2*(i//5)+1, 2)), 'cos': '1', 'sin': '0'} for i in range(17)]}
g = json.dumps(grid())
P1 = V1/'verify_rational_packing_v1.py'
# 1. format-rule boundaries not in the release suite
expect('note with a negative 4300-digit JSON integer (rule 2: <=4300 digits) exit',
       cli(P1, [put('p1.json', g[:-1] + ', "note": -' + '1'*4300 + '}')])[0], 0)
expect('note with a 4301-digit JSON integer exit', cli(P1, [put('p2.json', g[:-1] + ', "note": ' + '1'*4301 + '}')])[0], 2)
expect('numerator of 4001 digits over a 1-digit denominator (L) exit', cli(P1, [put('pn1.json', g.replace('"L": "5"', '"L": "%s/2"' % ('1' + '0'*4000), 1))])[0], 2)
expect('string integer of 4001 digits (L) exit', cli(P1, [put('pn2.json', g.replace('"L": "5"', '"L": "%s"' % ('1' + '0'*4000), 1))])[0], 2)
expect('string integer of exactly 4000 digits (L) exit', cli(P1, [put('pn3.json', g.replace('"L": "5"', '"L": "%s"' % ('1' + '0'*3999), 1))])[0], 0)
expect('trailing garbage after the object exit', cli(P1, [put('p3.json', g + 'x')])[0], 2)
expect('two concatenated objects exit', cli(P1, [put('p4.json', g + g)])[0], 2)
expect('lone-surrogate top-level member name exit', cli(P1, [put('p5.json', g[:-1] + ', "\\ud800": 1}')])[0], 0)
c, o, _, raw = cli(P1, [put('p5.json', g[:-1] + ', "\\ud800": 1}')])
expect('  ... output parses and reports the member', (o or {}).get('undocumented_top_level_members'), ['\ud800'])
expect('"-0/5" as sin exit', cli(P1, [put('p6.json', g.replace('"sin": "0"', '"sin": "-0/5"', 1))])[0], 0)
expect('"-0" as L (L = 0) exit', cli(P1, [put('p7.json', g.replace('"L": "5"', '"L": "-0"', 1))])[0], 2)
expect('JSON integer 5 as L exit', cli(P1, [put('p8.json', g.replace('"L": "5"', '"L": 5', 1))])[0], 0)
expect('--require-improvement=yes exit', cli(P1, ['--require-improvement=yes', put('p9.json', g)])[0], 2)
expect('--require-improvement twice exit', cli(P1, ['--require-improvement', '--require-improvement', put('p9.json', g)])[0], 1)
expect('--requ (abbreviation) exit', cli(P1, ['--requ', put('p9.json', g)])[0], 2)
expect('no argument exit', cli(P1, [])[0], 2)
expect('UTF-8 BOM + valid grid exit', cli(P1, [put('p10.json', b'\xef\xbb\xbf' + g.encode())])[0], 2)
expect('UTF-32 encoding exit', cli(P1, [put('p11.json', g.encode('utf-32'))])[0], 2)
expect('cos/sin swapped roles (-sin, cos) quarter turn of grid exit', cli(P1, [put('p12.json', g.replace('"cos": "1", "sin": "0"', '"cos": "0", "sin": "-1"'))])[0], 0)
# 2. single stdout JSON document in every mode
for name, args in (('pass', [put('q1.json', g)]), ('fail', [put('q2.json', g.replace('"x": "3/2"', '"x": "7/5"', 1))]),
                   ('rejected', [put('q3.json', '{')])):
    c, o, _, raw = cli(P1, args)
    expect('stdout is one JSON object (%s), exit %s' % (name, c), isinstance(o, dict), True)
# 3. maximal-size exact input: every part near 4000 digits, admissible at L=6 (adversary-f0 style
#    cell proof: |c|+|s| < 1+2t < 6/5, so each square lies in its own 6/5-cell) and infeasible at L=467/100.
m = 1999
sq = []
for k in range(17):
    t = F(k+1, 10**m)
    c, s = (1-t*t)/(1+t*t), 2*t/(1+t*t)
    x = F(3, 5) + F(6, 5)*(k % 5) + F(1, 7**4700)
    y = F(3, 5) + F(6, 5)*(k // 5) - F(1, 3**8300)
    sq.append((x, y, c, s))
maxd = max(len(str(abs(q.numerator))) for s4 in sq for q in s4)
maxd = max(maxd, max(len(str(q.denominator)) for s4 in sq for q in s4))
# my own feasibility certificate: box a +- w with w = (|c|+|s|)/2 inside the cell (closed), cells disjoint
cert = all(F(6, 5)*(k % 5) <= x-(abs(c)+abs(s))/2 and x+(abs(c)+abs(s))/2 <= F(6, 5)*(k % 5+1) and
           F(6, 5)*(k//5) <= y-(abs(c)+abs(s))/2 and y+(abs(c)+abs(s))/2 <= F(6, 5)*(k//5+1) and c*c+s*s == 1
           for k, (x, y, c, s) in enumerate(sq))
print('max digits per part %d; own cell certificate: %s' % (maxd, cert))
if not (cert and maxd <= 4000): probs.append('big certificate')
big = {'L': '6', 'squares': [{'x': str(x), 'y': str(y), 'cos': str(c), 'sin': str(s)} for x, y, c, s in sq]}
pb = put('big_feasible.json', json.dumps(big))
c, o, secs, _ = cli(P1, [pb]); expect('max-size admissible packing at L=6: v1 exit (%ss)' % secs, c, 0)
c, o, secs, _ = cli(P1, ['--require-improvement', pb]); expect('  ... flagged exit', c, 1)
c, o, secs, _ = cli(V1/'crosscheck_v1.py', [pb]); expect('  ... crosscheck exit / status (%ss)' % secs, (c, (o or {}).get('crosscheck')), (0, 'AGREE'))
low = dict(big, L='467/100')
pl = put('big_below_U.json', json.dumps(low))
c, o, secs, _ = cli(P1, [pl]); expect('same squares at L=467/100 < U: v1 exit (wall violation)', (c, (o or {}).get('reason')), (1, 'wall violation'))
c, o, secs, _ = cli(V1/'crosscheck_v1.py', ['--require-improvement', pl]); expect('  ... crosscheck flagged', (c, (o or {}).get('crosscheck')), (1, 'AGREE'))
# 4. crosscheck on the two controls and an E1 control, and the metadata policy difference
for name, p, flag, want in (('V-control', V1/'control_packing_at_V.json', [], (0, 'AGREE')),
                            ('V-control flagged', V1/'control_packing_at_V.json', ['--require-improvement'], (1, 'AGREE')),
                            ('E1 rational control', V1/'control_E1_rational_L_4.6755301.json', [], (0, 'AGREE')),
                            ('E1 rational control flagged', V1/'control_E1_rational_L_4.6755301.json', ['--require-improvement'], (1, 'AGREE'))):
    c, o, secs, _ = cli(V1/'crosscheck_v1.py', flag + [p])
    expect('crosscheck %s' % name, (c, (o or {}).get('crosscheck')), want)
    if o and not flag:
        expect('  ... %s L_vs_U / improvement / digest' % name, (o.get('L_vs_U'), o.get('improvement'), o.get('U_definition_sha256', '')[:8]), ('greater', False, 'f7191578'))
c, o, _, _ = cli(V1/'crosscheck_v1.py', [put('meta.json', g.replace('"sin": "0"', '"sin": "0", "id": 3', 1))])
expect('per-square "id" (documented policy difference): crosscheck', (c, (o or {}).get('crosscheck')), (3, 'DISAGREE'))
# 5. crosscheck refuses a tampered checker (copy of the release with one byte changed in admit_indep_R2.py)
import shutil
tam = T/'tampered'; shutil.rmtree(tam, ignore_errors=True); shutil.copytree(V1, tam)
b = (tam/'admit_indep_R2.py').read_bytes(); (tam/'admit_indep_R2.py').write_bytes(b + b'\n')
c, o, _, _ = cli(tam/'crosscheck_v1.py', [V1/'control_packing_at_V.json'])
expect('tampered admit_indep_R2 copy: crosscheck exit / status', (c, (o or {}).get('crosscheck')), (2, 'CHECKER_PIN_MISMATCH'))
# 6. end-to-end disagreement: pin a geometry mutant of v1 (contacts rejected) inside a copy of crosscheck
mut = T/'xmut'; shutil.rmtree(mut, ignore_errors=True); shutil.copytree(V1, mut)
src = (mut/'verify_rational_packing_v1.py').read_text().replace('if best[0] < 0:', 'if best[0] <= 0:', 1)
(mut/'verify_rational_packing_v1.py').write_text(src)
h = hashlib.sha256(src.encode()).hexdigest()
xs = (mut/'crosscheck_v1.py').read_text().replace('122cff2643508dd89d6828127a3cff547d3228ad7dfc003c37735b2eaaa89168', h, 1)
(mut/'crosscheck_v1.py').write_text(xs)
c, o, _, _ = cli(mut/'crosscheck_v1.py', [put('grid_contacts.json', g)])
expect('re-pinned contact-rejecting v1 mutant vs R2 on the contact grid: crosscheck', (c, (o or {}).get('crosscheck')), (3, 'DISAGREE'))
src2 = (V1/'verify_rational_packing_v1.py').read_text().replace("return 'greater' if roots_to_L else 'less'", "return 'less' if roots_to_L else 'greater'", 1)
(mut/'verify_rational_packing_v1.py').write_text(src2)
xs2 = (V1/'crosscheck_v1.py').read_text().replace('122cff2643508dd89d6828127a3cff547d3228ad7dfc003c37735b2eaaa89168', hashlib.sha256(src2.encode()).hexdigest(), 1)
(mut/'crosscheck_v1.py').write_text(xs2)
c, o, _, _ = cli(mut/'crosscheck_v1.py', ['--require-improvement', V1/'control_E1_rational_L_4.6755301.json'])
expect('re-pinned comparator-flipped v1 mutant on E1 control (flagged): crosscheck', (c, (o or {}).get('crosscheck')), (3, 'DISAGREE'))
print('PROBES OK' if not probs else 'PROBES PROBLEMS %d: %s' % (len(probs), probs))
sys.exit(0 if not probs else 1)
