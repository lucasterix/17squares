"""Small exact RDZB foundation and scope checks. No geometry/bin replay."""
from fractions import Fraction as F
from pathlib import Path
import hashlib, json, resource

resource.setrlimit(resource.RLIMIT_CPU, (5, 6))
root = Path(__file__).resolve().parent
for x in json.loads((root/'PROVENANCE.json').read_text())['sources']:
    raw = (root/x['local']).read_bytes()
    assert len(raw) == x['bytes'] and hashlib.sha256(raw).hexdigest() == x['sha256']
s, V = F(3937,4000), F(11689,2500)
d, h = V-4*s, 5*s-V
assert (d,h) == (F(3693,5000),F(4913,20000))
# 12.5 degrees = 5*pi/72 < 55/252. Taylor upper bound is
# increasing on [0,55/252]. Use sine degree5 and cosine degree4 upper sums.
x = F(55,252)
p = 1+x-x*x/2-x**3/6+x**4/24+x**5/120
M = F(1193,1000)
assert 0 < x < 1 and p < M
ell = M-s*(M*M-1)
g = (M+ell)/2
sigma = s+h-ell
assert s+h-1 > 0
assert 1-s > 0 and g-s > 0 and ell-2*h > 0 and 0 < sigma and 2*sigma*sigma < 1
# w(epsilon)<=1+epsilon; exact full-period inner square comparison.
assert F(64,65) > s
# At 9 degrees, t=pi/20>3/20, and cos(t)+sin(t) is increasing.
a = F(3,20)
w9_lo = 1+a-a*a/2-a**3/6
assert w9_lo > F(9,8) and F(14,3) < V
# At 9.5 degrees t=19*pi/360>19/120. This already passes CM9.
b = F(19,120)
w95_lo = 1+b-b*b/2-b**3/6
assert w95_lo > F(2289,2000) > F(5479,5000) > F(21,20)
spec = json.loads((root/'inputs/spec_ZB.json').read_text())
rows=[]
for i,o in enumerate(spec['orthants']):
    ys=list(map(F,o['gen']))
    assert 1 <= len(ys) <= 17 and all(ys[j]>=ys[j+1] for j in range(len(ys)-1))
    if o['tail']=='1/64rad':
        assert len(ys)>=3 and ys[-1]>=9
        k=len(ys)
    else:
        tail=F(o['tail'])
        assert ys[-1]>=tail>=9
        ys += [tail]*(17-len(ys))
        k=17
    assert ys[2]>=9 and F(19,2)<=ys[0]<=21
    rows.append({'index':i,'generator_k':k,'top_three_degrees':list(map(str,ys[:3])),
                 'FC1_rank_not_violated_at_V':True,
                 'exact_four_C13_T135_applies_to_generator':k==4 and ys[0]<=F(27,2)})
assert len(rows)==60
# Specific ambient comparison, not a packing witness.
o=spec['orthants'][41]
assert o['gen']==['99/10'] and o['tail']=='19/2'
result={
 'status':'PASS', 'geometry_replay':False, 'sources_bound':11,
 'zone_T_degrees':'25/2','width_upper':str(M),'taylor_upper':str(p),
 'zone_slacks':{'g_minus_s':str(g-s),'ell_minus_2h':str(ell-2*h),'1_minus_2sigma_squared':str(1-2*sigma*sigma)},
 'near_axis_inner_side_minus_s':str(F(64,65)-s),
 'w9_lower':str(w9_lo),'rank_upper':'14/3','V_minus_rank_upper':str(V-F(14,3)),
 'w95_lower':str(w95_lo),'w95_lower_minus_CM9_width':str(w95_lo-F(2289,2000)),
 'orthants':60,'generators_surviving_FC1_RANK':60,
 'generators_excluded_by_C13_T135':[r['index'] for r in rows if r['exact_four_C13_T135_applies_to_generator']],
 'scope_control':'All seventeen tilts 19/2 degrees belongs to orthant41; passes named scalar angle screens. No centres/packing are supplied. Total accepted-scope comparison remains open.',
 'rows':rows}
print(json.dumps(result,indent=2))
