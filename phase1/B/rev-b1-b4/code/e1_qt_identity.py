"""Independent sympy check of B1 Prop 5.8: E1 chain equalities hold identically in Q(t) (coordinates of squares 3, 8, 0
as rational functions of t transcribed in probe-local-e1/e1.py from the SOLUTION file)."""
import sympy as sp, json, os
t = sp.symbols('t')
T = t**2 + 1; D = t**2 - 2*t - 1
def P(desc): return sp.Poly(desc, t).as_expr()
x3 = P([1,-12,-9,0,-13,-4,-3])/(2*T**2*D); y3 = -P([1,12,-9,16,11,4,5])/(2*T**2*D)
x8 = -P([1,4,7,24,11,4,5])/(2*T**2*D); y8 = P([1,-8,-13,-16,-5,-8,-7])/(2*T**2*D)
x0 = -P([3,0,-8,56,30,32,16,8,7])/(2*T**3*D); y0 = P([1,4,-36,-36,-18,-20,-20,-12,-7])/(2*T**3*D)
U = (t+1)*(t+5)/(1+2*t-t**2); c = (1-t**2)/T; s = 2*t/T
eqs = {'u.z3 - 1/2 - (c+2s)': c*x3 + s*y3 - sp.Rational(1, 2) - (c + 2*s),
       'u.(z8-z3) - 1': c*(x8-x3) + s*(y8-y3) - 1,
       'u.(z0-z8) - 1': c*(x0-x8) + s*(y0-y8) - 1,
       'u.(U-1,U-1) - u.z0 - 1/2': (c + s)*(U - 1) - (c*x0 + s*y0) - sp.Rational(1, 2),
       'U(c+s) - (3+2c+3s)': U*(c + s) - (3 + 2*c + 3*s)}
res = {k: str(sp.simplify(sp.together(v))) for k, v in eqs.items()}
print(res)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs', 'e1_qt_identity.json'), 'w'), indent=1)
