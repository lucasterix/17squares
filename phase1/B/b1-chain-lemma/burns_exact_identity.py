"""burns_exact_identity.py -- exact (sympy) check that Burns's side and block direction satisfy the chain identity,
given Burns's exact parametrisation (EXTERN, as used in work/judge/checks.py): q = sin(theta_B) = cos(psi_B) is the
root near 0.6378526 of Pq = 5q^5+5q^4+3q^3-3q^2-3q+1, and W = 4 + 2/q - 1/q^2.
Checks: (1) W satisfies W^5-11W^4+41W^3-37W^2-81W+19 = 0 (numerator mod Pq);
(2) chain identity W (q + p) = 3 + 2q + 3p with p = sqrt(1-q^2): squared form mod Pq, plus a sign check at 50 digits."""
import sympy as sp, mpmath as mp, json
q = sp.symbols('q')
Pq = sp.Poly(5*q**5 + 5*q**4 + 3*q**3 - 3*q**2 - 3*q + 1, q)
W = 4 + 2/q - 1/q**2
res = {}
num, den = sp.fraction(sp.together(W**5 - 11*W**4 + 41*W**3 - 37*W**2 - 81*W + 19))
res['W_quintic_numerator_mod_Pq_is_zero'] = bool(sp.Poly(sp.expand(num), q).rem(Pq).is_zero)
# chain identity: (3 - W) p = W q - 3 - 2 q ; squared:
E = (3 - W)**2*(1 - q**2) - (W*q - 3 - 2*q)**2
num, den = sp.fraction(sp.together(E))
res['chain_identity_squared_mod_Pq_is_zero'] = bool(sp.Poly(sp.expand(num), q).rem(Pq).is_zero)
mp.mp.dps = 50
q0 = mp.findroot(lambda x: 5*x**5 + 5*x**4 + 3*x**3 - 3*x**2 - 3*x + 1, mp.mpf('0.6378526'))
W0 = 4 + 2/q0 - 1/q0**2; p0 = mp.sqrt(1 - q0**2)
res['q0'] = mp.nstr(q0, 40); res['W0'] = mp.nstr(W0, 40)
res['lhs_(3-W)p'] = mp.nstr((3 - W0)*p0, 20); res['rhs_Wq-3-2q'] = mp.nstr(W0*q0 - 3 - 2*q0, 20)
res['same_sign'] = bool(((3 - W0)*p0) * (W0*q0 - 3 - 2*q0) > 0)
res['residual_unsquared'] = mp.nstr(W0*(q0 + p0) - (3 + 2*q0 + 3*p0), 5)
res['psi_B_deg'] = mp.nstr(mp.degrees(mp.acos(q0)), 30)
print(json.dumps(res, indent=1))
json.dump(res, open('results/burns_exact_identity.json', 'w'), indent=1)
