"""Exact arithmetic for the elementary presentation, not a new search.

Run without -O.  Python standard library only; stdout is deterministic JSON.
The independently authored cell verifier is recorded separately in INPUTS.json.
"""
import json
import sys
from fractions import Fraction as F

if not __debug__:
    raise SystemExit('Assertions are required; do not use -O.')

def box(x0, x1, y0, y1):
    b = ((F(x0), F(x1)), (F(y0), F(y1)))
    assert all(lo <= hi for lo, hi in b)
    return b

def maxdist2(a, b):
    return sum(max(abs(x - y) for x in ai for y in bi) ** 2
               for ai, bi in zip(a, b))

eps = F(1, 64)
V, s = F(11689, 2500), F(3937, 4000)
d, T = V - 4 * s, V - F(1, 2)
m = [F(492689, 1280000), F(497689, 1280000)]
r = [F('1.20555'), F('1.20585')]
radius_bounds = []
for mi, ri in zip(m, r):
    c, a = (1-mi*mi)/(1+mi*mi), 2*mi/(1+mi*mi)
    assert c*c+a*a == 1 and c > a > 0 and (1+mi)**2 < 2
    # atan(m) >= m/(1+m^2), by integrating its decreasing derivative.
    assert 2*mi/(1+mi*mi) > eps
    rr = (1+(c+a)*(1-eps*eps/2)-(c-a)*eps)/2
    assert rr > ri > 1
    radius_bounds.append(str(rr))

def fix(k):
    return max(k*s+s/2, F(1,2)), min(k*s+d+s/2, T)

FA, FB, FC = [(fix(k), fix(l)) for k,l in [(0,2),(0,3),(1,3)]]
assert FA == box('.5','1.230725','2.460625','3.199225')
assert FB == box('.5','1.230725','3.444875','4.1756')
assert FC == box('1.476375','2.214975','3.444875','4.1756')
ZA = box('1.407515','1.409515','2.391746','2.393746')
ZC = box('2.142266','2.144266','3.104171','3.106171')
Ax, Ay, Cx, Cy = map(F, ['.514','3.1834','1.5917','4.1077'])
PA = ((FA[0][0],Ax),(Ay,FA[1][1]))
PC = ((FC[0][0],Cx),(Cy,FC[1][1]))
cuts = {
    'A_x': (box(Ax,FA[0][1],*FA[1]), ZA, r[1]),
    'A_y': (box(*FA[0],FA[1][0],Ay), ZA, r[1]),
    'C_x': (box(Cx,FC[0][1],*FC[1]), ZC, r[0]),
    'C_y': (box(*FC[0],FC[1][0],Cy), ZC, r[0]),
}
gaps = {}
for key,(removed,centre,rr) in cuts.items():
    gap = rr*rr - maxdist2(removed,centre)
    assert gap > 0
    gaps[key] = str(gap)

D,H,E,J = Ax-F('.5'), T-Ay, T-Cy, Cx-F('.5')
assert FB[1][0] > FA[1][1] and FB[0][1] < FC[0][0]
assert 0 < D and 0 < H < 1 and 0 < E < 1
assert FB[0][1]-F('.5') < J
assert D*D+H*H < 1
q = F('.124')
assert 0 <= q < J and q*q < 1-H*H
assert (J-q)**2+E*E < 1
ends = [FB[1][0]-Ay,Cy-Ay]
assert 0 <= ends[0] < ends[1] <= H < 1
end_data = []
for x,(p,q) in zip(ends,[(F('.965'),F('.682')),(F('.381'),F('.997'))]):
    assert p >= 0 and q >= 0
    assert p*p <= 1-x*x and q*q <= 1-(H-x)**2
    assert p+q > J
    end_data.append({'argument':str(x),'root_lower_bounds':[str(p),str(q)],
                     'sum_minus_J':str(p+q-J)})

cores = []
for pb in [PA,PC]:
    core = tuple((hi-s/2,lo+s/2) for lo,hi in pb)
    assert all(hi-lo > F(3,4) for lo,hi in core)
    cores.append(core)
assert cores[0][0][1] < cores[1][0][0]
assert cores[0][1][1] < cores[1][1][0]

out = {'status':'PASS','radius_lower_bounds':radius_bounds,'pin_slacks':gaps,
       'small_u_slack':str(1-D*D-H*H),
       'upper_v_slack':str(1-(J-F('.124'))**2-E*E),
       'concavity_endpoints':end_data,
       'forced_cores':[[[str(v) for v in axis] for axis in core] for core in cores],
       'core_common_vertical_edge_impossible':True,
       'core_common_horizontal_edge_impossible':True,
       'scope':'Only the radius-1/1000 S1J centre neighbourhood; no global bound change.'}
json.dump(out,sys.stdout,indent=2,sort_keys=True)
print()
