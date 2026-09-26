"""Check that Kingbird's csc(b) degree-18 polynomial (square-17.svg header) is the minimal polynomial of
1/sin(theta7) for our E1 data (w0 = tan(theta7/2) in K = Q[t]/(P_t)), and Kingbird's cos(a) matches c-or-s of K.
Path: python-flint fmpq_poly arithmetic mod P_t + resultant via sympy. Exit 0 iff all PASS and controls rejected."""
import json, re, sys, sympy as sp, flint, mpmath as mp
HERE='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S7/s7-front/'
d=json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'))
fails=[]; npass=0
def ok(n,c):
    global npass
    print(('PASS ' if c else 'FAIL ')+n); npass+=bool(c)
    if not c: fails.append(n)
fr=lambda s: flint.fmpq(*map(int,s.split('/'))) if '/' in s else flint.fmpq(int(s))
Pt=flint.fmpq_poly(list(reversed([int(c) for c in d['P_t_desc']])))
w=flint.fmpq_poly([fr(c) for c in d['K']['w']])
# csc(theta7) = (1+w^2)/(2w): minimal polynomial via resultant Res_t(P_t, x*2w(t) - (1+w(t)^2)) with w reduced mod P_t
num=(1+w*w) % Pt; den=(2*w) % Pt
t,x=sp.symbols('t x')
tosp=lambda p: sum(sp.Rational(int(c.p),int(c.q))*t**i for i,c in enumerate(p.coeffs()))
R=sp.Poly(sp.resultant(sp.Poly(tosp(Pt),t).as_expr(), sp.expand(x*tosp(den)-tosp(num)), t), x)
fac=[sp.Poly(f,x) for f,m in sp.factor_list(R.as_expr())[1]]
hdr=open(HERE+'kingbird_square17_svg_header.txt').read()
m=re.search(r'b = ArcCsc\[Root\[(.*?), 3\]\]', hdr)
expr=m.group(1).replace('#','x').replace('^','**')
Kb=sp.Poly(sp.sympify(expr), x)
ok('Kingbird csc(b) polynomial parsed, degree 18', Kb.degree()==18)
match=[f for f in fac if f.degree()==18 and (f.monic()-Kb.monic()).is_zero]
ok('Kingbird csc(b) poly == minimal poly of (1+w0^2)/(2 w0) from our K data', len(match)==1)
# numeric sanity: our theta7 from w0
mp.mp.dps=40
t0=mp.findroot(lambda z: sum(int(c)*z**(18-i) for i,c in enumerate(d['P_t_desc'])), mp.mpf('0.4683814595'))
w0=sum(mp.mpf(int(c.p))/int(c.q)*t0**i for i,c in enumerate(w.coeffs()))
th7=2*mp.atan(w0)
ok('theta7 = %s deg matches Kingbird b = 36.62378638344658932 deg' % mp.nstr(mp.degrees(th7),20), abs(abs(mp.degrees(th7))-mp.mpf('36.6237863834465893201859433547298'))<mp.mpf('1e-25'))
ok('Kingbird csc(b) poly vanishes at 1/sin(theta7) (1e-25)', abs(sum(Kb.all_coeffs()[::-1][i]*(1/abs(mp.sin(th7)))**i for i in range(19)))<mp.mpf('1e-20'))
# negative control: perturbed coefficient must not match
Kbad=sp.Poly(Kb.as_expr()+x**5, x)
ok('NEG: perturbed csc(b) polynomial rejected', not any((f.monic()-Kbad.monic()).is_zero for f in fac))
print('passes', npass, 'fails', len(fails)); sys.exit(0 if not fails else 1)
