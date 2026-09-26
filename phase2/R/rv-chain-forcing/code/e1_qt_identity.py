"""e1_qt_identity.py -- chain_lemma_v2.tex Proposition 5.1: with the SOLUTION-file rational functions
(transcribed here from SOLUTION_20260922_2045.tex eq:Lcs / eq:coords) the four u-link equalities and the
chain identity hold IDENTICALLY in Q(t).  sympy rational-function arithmetic; exit 0 iff all five vanish."""
import sys, json, os
import sympy as sp
t = sp.symbols('t')
T = t ** 2 + 1; D = t ** 2 - 2 * t - 1
L = (t + 1) * (t + 5) / (1 + 2 * t - t ** 2); c = (1 - t ** 2) / (1 + t ** 2); s = 2 * t / (1 + t ** 2)
x3 = (t ** 6 - 12 * t ** 5 - 9 * t ** 4 - 13 * t ** 2 - 4 * t - 3) / (2 * T ** 2 * D)
y3 = -(t ** 6 + 12 * t ** 5 - 9 * t ** 4 + 16 * t ** 3 + 11 * t ** 2 + 4 * t + 5) / (2 * T ** 2 * D)
x8 = -(t ** 6 + 4 * t ** 5 + 7 * t ** 4 + 24 * t ** 3 + 11 * t ** 2 + 4 * t + 5) / (2 * T ** 2 * D)
y8 = (t ** 6 - 8 * t ** 5 - 13 * t ** 4 - 16 * t ** 3 - 5 * t ** 2 - 8 * t - 7) / (2 * T ** 2 * D)
x0 = -(3 * t ** 8 - 8 * t ** 6 + 56 * t ** 5 + 30 * t ** 4 + 32 * t ** 3 + 16 * t ** 2 + 8 * t + 7) / (2 * T ** 3 * D)
y0 = (t ** 8 + 4 * t ** 7 - 36 * t ** 6 - 36 * t ** 5 - 18 * t ** 4 - 20 * t ** 3 - 20 * t ** 2 - 12 * t - 7) / (2 * T ** 3 * D)
u = lambda x, y: c * x + s * y
ids = {
    'u.z3 - 1/2 - (c+2s)': u(x3, y3) - sp.Rational(1, 2) - (c + 2 * s),
    'u.(z8-z3) - 1': u(x8 - x3, y8 - y3) - 1,
    'u.(z0-z8) - 1': u(x0 - x8, y0 - y8) - 1,
    'u.(L-1,L-1) - u.z0 - 1/2': u(L - 1, L - 1) - u(x0, y0) - sp.Rational(1, 2),
    'L(c+s) - (3+2c+3s)': L * (c + s) - (3 + 2 * c + 3 * s),
}
out = {}
for k, e in ids.items():
    v = sp.cancel(sp.together(e))
    out[k] = str(v); print(('OK  ' if v == 0 else 'FAIL'), k, '->', v)
# sanity at t0: coordinates match e1_exact.json floats
t0 = sp.Rational('0.4683814595235319420370513482829751360657')
print('x3,y3 at t0:', float(x3.subs(t, t0)), float(y3.subs(t, t0)), ' (e1word: 1.64840230908232, 2.11052482527258)')
print('x0,y0 at t0:', float(x0.subs(t, t0)), float(y0.subs(t, t0)), ' (3.23948659960633, 3.38804343326336)')
ok = all(sp.cancel(sp.together(e)) == 0 for e in ids.values())
json.dump(dict(identities=out, all_zero=ok), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs', 'e1_qt_identity.json'), 'w'), indent=1)
print('RESULT', 'OK' if ok else 'FAIL'); sys.exit(0 if ok else 1)
