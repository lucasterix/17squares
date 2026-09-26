"""check_burns.py -- Burns packing (L_B root of W^5-11W^4+41W^3-37W^2-81W+19):
find its layered chain with the DP, list the certificate and residuals (FLOAT, rational F2 data
from work/probe-local-e1/burns_F2_exact.json, a slightly dilated admissible rational packing),
and compare the block angle with the angle forced by the chain identity at L = L_B (40 digits)."""
import sys, json, math
from fractions import Fraction as F
import mpmath as mp
HERE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma'
sys.path.insert(0, HERE)
from chainlib import ChainDP, chain_value, reflect, omega

d = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1/burns_F2_exact.json'))
LF = float(F(d['L']))
P = []
for sq in d['squares']:
    x, y, c, s = (float(F(sq[k])) for k in ('x', 'y', 'cos', 'sin'))
    P.append((x, y, math.atan2(s, c)))       # signed angle, no folding
out = {'L_F2': LF}
mp.mp.dps = 50
W = mp.findroot(lambda w: w**5 - 11*w**4 + 41*w**3 - 37*w**2 - 81*w + 19, mp.mpf('4.6776482949651'))
out['L_B (quintic root)'] = mp.nstr(W, 40)
out['L_F2 - L_B'] = mp.nstr(mp.mpf(F(d['L']).numerator)/F(d['L']).denominator - W, 5)
# chain identity at L_B: (W+1) t^2 + (6-2W) t + (5-W) = 0, t = tan(theta/2) in (0,1)
a, b, cc = W + 1, 6 - 2*W, 5 - W
tB = (-b + mp.sqrt(b*b - 4*a*cc))/(2*a)
thB = 2*mp.atan(tB)
out['theta forced by chain identity at L_B (deg)'] = mp.nstr(thB*180/mp.pi, 30)
# DP over all directions
B, cls, psi, info = chain_value(P, LF, tol=1e-9, grid_deg=0.05)
out['chain(P) best'] = B; out['class'] = cls; out['psi_deg'] = math.degrees(psi)
out['defect L_F2 - chain'] = LF - B
Q = P if cls == 'Q1' else reflect(P, LF)
dp = ChainDP(Q, LF, tol=1e-9)
Bp, info = dp.bound(psi)
used = dp.explain(info)
out['certificate'] = [tuple((round(v, 14) if isinstance(v, float) else v) for v in e) for e in used]
# block angle(s) in the class used
angs = sorted(set(round(math.degrees(ph) % 90, 9) for (_, _, ph) in Q))
out['angles_mod90_in_class'] = angs
print(json.dumps(out, indent=1, default=str))
json.dump(out, open(HERE + '/results/burns_chain_check.json', 'w'), indent=1, default=str)
