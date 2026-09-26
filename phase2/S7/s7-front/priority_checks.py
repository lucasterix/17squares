"""S7 priority checks (exact). Path 1: sympy. Path 2: python-flint (fmpq_poly / fmpz_poly).
Exit 0 iff all identities hold AND all negative controls are rejected."""
import json, re, sys
import sympy as sp
import flint
HERE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/'
E1 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'
d = json.load(open(E1))
fails = []; passes = 0
def ok(name, cond):
    global passes
    if cond: passes += 1; print('PASS', name)
    else: fails.append(name); print('FAIL', name)

# ---- 1. P_L vs external degree-18 polynomial (jlevy n-017.md / Kingbird) ----
txt = open(HERE + 'jlevy_n017_minpoly_de282a8.txt').read().strip().split('=')[0]
terms = re.findall(r'([+-]?\d+)(?:s(?:\^\{?(\d+)\}?)?)?', txt.replace(' ', ''))
coef = {}
for c, e in re.findall(r'([+-]?\d+)(s(?:\^\{?\d+\}?)?)?', txt.replace(' ', '')):
    if e == '': k = 0
    elif e == 's': k = 1
    else: k = int(re.findall(r'\d+', e)[0])
    coef[k] = coef.get(k, 0) + int(c)
ext_desc = [coef.get(k, 0) for k in range(18, -1, -1)]
ours_desc = [int(c) for c in d['P_L_desc']]
ok('P_L == external deg-18 poly (python ints)', ext_desc == ours_desc)
fp_ext = flint.fmpz_poly(list(reversed(ext_desc))); fp_our = flint.fmpz_poly(list(reversed(ours_desc)))
ok('P_L == external deg-18 poly (flint fmpz_poly)', fp_ext == fp_our)
bad = list(ours_desc); bad[7] += 1
ok('NEG: tampered P_L rejected', flint.fmpz_poly(list(reversed(bad))) != fp_ext)

# ---- 2. Kingbird cos(a) minimal polynomial == Res_t(P_t(t), x(1+t^2) - 2t) ----
ka_asc = [-8,-40,-55,56,218,136,-151,-232,-48,96,46,-104,-122,56,140,32,-24,0,5]
t, x = sp.symbols('t x')
Pt = sp.Poly(d['P_t_desc'], t)
R = sp.Poly(sp.resultant(Pt.as_expr(), sp.expand(x*(1+t**2) - 2*t), t), x)
Rf = flint.fmpq_poly([int(c) for c in reversed(R.all_coeffs())])
Kf = flint.fmpq_poly(ka_asc)
ok('Res_t(P_t, x(1+t^2)-2t) is a rational multiple of Kingbird cos(a) poly (flint)', Rf.degree() == 18 and (Rf / Rf.coeffs()[-1]) == (Kf / Kf.coeffs()[-1]))
ka_bad = list(ka_asc); ka_bad[-1] = 6
Kb = flint.fmpq_poly(ka_bad)
ok('NEG: tampered Kingbird cos(a) poly rejected', (Rf / Rf.coeffs()[-1]) != (Kb / Kb.coeffs()[-1]))

# ---- 3. Kingbird eq1 (s+(s-2)tan a-3 sec a=3, a=90deg-th) == our chain identity ----
th, s = sp.symbols('th s')
eq1 = s + (s-2)*sp.cot(th) - 3/sp.sin(th) - 3
chain = (3 + 2*sp.cos(th) + 3*sp.sin(th))/(sp.cos(th) + sp.sin(th))
ok('Kingbird eq1 at s=chain(th) == 0 (sympy)', sp.simplify(eq1.subs(s, chain)) == 0)
# second path: rational parametrisation with u=tan(th/2), polynomial identity over Q (flint)
u = sp.Symbol('u'); C = (1-u**2)/(1+u**2); S = 2*u/(1+u**2)
e1u = sp.together((s + (s-2)*C/S - 3/S - 3).subs(s, (3+2*C+3*S)/(C+S)))
num = sp.Poly(sp.numer(e1u), u)
ok('Kingbird eq1 numerator in u vanishes identically', num.is_zero)
e1bad = sp.together((s + (s-2)*C/S - 3/S - 3).subs(s, (3+2*C+2*S)/(C+S)))
ok('NEG: wrong chain (3+2c+2s) rejected', not sp.Poly(sp.numer(e1bad), u).is_zero)
# E1 value check: chain at t0 equals U (interval)
t0 = sp.Rational(d['t0_isolating_interval'][0].split('/')[0], d['t0_isolating_interval'][0].split('/')[1])
L0 = (t0+1)*(t0+5)/(1+2*t0-t0**2)
lo = sp.Rational(*map(int, d['U_isolating_interval'][0].split('/'))); hi = sp.Rational(*map(int, d['U_isolating_interval'][1].split('/')))
ok('chain(t0_lo) within 1e-30 of U interval', abs(L0 - lo) < sp.Rational(1, 10**30))

# ---- 4. Burns A,B (theta frame) == our f,h (b frame, b = 90deg - theta) ----
b = sp.Symbol('b'); c, sn = sp.cos(b), sp.sin(b)
f_ours = (3 + 2*c + 3*sn)/(c + sn)
h_ours = 1 + (sn*c + sn**2 + 3*sn + 2*c**2 + 2*c)/(1 + c*sn)
q, cB = c, sn     # q = sin(theta) = cos(b), cos(theta) = sin(b)
A = (3 + 2*q + 3*cB)/(q + cB)
B = (2*cB**2 + 2*q*cB + 3*q**2 + 3*cB + 2*q)/(1 + q*cB)
ok('our f == Burns A (sympy)', sp.simplify(f_ours - A) == 0)
ok('our h == Burns B (sympy)', sp.simplify(h_ours - B) == 0)
# second path: u = tan(b/2), numerator polynomial identity
Cu, Su = C, S
hu = sp.together((1 + (Su*Cu + Su**2 + 3*Su + 2*Cu**2 + 2*Cu)/(1 + Cu*Su)) - (2*Su**2 + 2*Cu*Su + 3*Cu**2 + 3*Su + 2*Cu)/(1 + Cu*Su))
ok('h - B numerator in u vanishes identically', sp.Poly(sp.numer(hu), u).is_zero)
hbad = sp.together((1 + (Su*Cu + Su**2 + 3*Su + 2*Cu**2 + 3*Cu)/(1 + Cu*Su)) - (2*Su**2 + 2*Cu*Su + 3*Cu**2 + 3*Su + 2*Cu)/(1 + Cu*Su))
ok('NEG: tampered h rejected', not sp.Poly(sp.numer(hbad), u).is_zero)
# Burns quintic in W equals our Burns factor
W = sp.Symbol('W')
def parse_quintic(line, var):
    m = re.search(var + r'\^5[-+0-9' + var + r'\^ ]*', line)
    return sp.Poly(sp.sympify(m.group(0).replace('^', '**').replace(' ', '').rstrip('=')
                              .replace('11' + var, '11*' + var).replace('41' + var, '41*' + var)
                              .replace('37' + var, '37*' + var).replace('81' + var, '81*' + var)).subs(sp.Symbol(var), W), W)
burns_line = [l for l in open(HERE + 'burns_formulas_extract.txt') if 'W^5' in l][0]
ours_line = [l for l in open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/results/b3-max-tilt.md') if 'L^5-11L^4' in l][0]
PB = parse_quintic(burns_line, 'W'); PO = parse_quintic(ours_line, 'L')
ok('Burns W-quintic (blog extract) == our L_B quintic (b3-max-tilt.md)', PB == PO and PB.degree() == 5)
ok('NEG: perturbed quintic rejected', PB != sp.Poly(PO.as_expr() + W**2, W))
# Burns quintic in q vs ours in t (t = tan(b/2)): check both define the same L_B numerically via W=4+2/q-1/q^2
qq = sp.Symbol('qq')
qroots = [r for r in sp.Poly(5*qq**5+5*qq**4+3*qq**3-3*qq**2-3*qq+1, qq).nroots(n=40) if r.is_real and 0.6 < r < 0.7]
WB = 4 + 2/qroots[0] - 1/qroots[0]**2
ok('W(q_root) is a root of the W-quintic to 1e-30', abs(PB.eval(WB)) < 1e-30)

print('passes', passes, 'fails', len(fails))
sys.exit(0 if not fails else 1)
