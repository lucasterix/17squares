"""Independent exact subset-sum budget/core checks; not a full geometric replay."""
import json
import hashlib
from pathlib import Path
from fractions import Fraction as F
root = Path(__file__).resolve().parent
path = root/'public-kleddamag/bounds/4.66001/certificate.json'
c = json.loads(path.read_text())
D = c['coordinate_denominator']; LD = int(F(c['L'])*D)
points, weights = [], []
for x,y,w in c['point_orbits']:
    orbit = sorted(set((a,b) for u,v in [(x,y),(y,x)] for a in (u,LD-u) for b in (v,LD-v)))
    points.extend(orbit); weights.extend([w]*len(orbit))
M = Q = sum(weights); patterns = {}; maxcoeffsum = maxrule = 0; maxweight = max(weights)
for g in c['threshold_orbits']:
    n = len(g['sets'][0]); co = tuple(g.get('coefficients',[1]*n)); k = g['threshold']; rules = tuple(g.get('winning_masks',[])); w = g['weight']
    maxcoeffsum = max(maxcoeffsum,sum(co)); maxweight = max(maxweight,w); maxrule = max(maxrule,n)
    key = co,k,rules
    if key not in patterns:
        values = [int(any((s&r)==r for r in rules)) if rules else int(sum(co[i] for i in range(n) if s>>i&1)>=k) for s in range(1<<n)]
        coefficients = []
        for s in range(1<<n):
            sub = s; value = 0
            while True:
                value += (-1)**(s.bit_count()-sub.bit_count())*values[sub]
                if sub == 0: break
                sub = (sub-1)&s
            coefficients.append(value)
        patterns[key] = sum(abs(a) for a in coefficients)
    M += w*len(g['sets'])*(1 if rules else sum(co)//k)
    Q += w*len(g['sets'])*patterns[key]
A = F(c['A']); L = F(c['L']); cursor = F(0); margins = []
def trig(t): return (1-t*t)/(1+t*t), 2*t/(1+t*t)
for row in c['entries']:
    a,b,t,B = map(F,row)
    assert a == cursor and 0 <= a < b < 1 and a < t < b
    ct,st = trig(t); support = []
    for u in (a,b):
        cu,su = trig(u); dot = ct*cu+st*su; cross = abs(ct*su-st*cu)
        assert 0 <= cross <= dot
        support.append(dot+cross)
    margin = A-B*max(support)
    assert margin > 0
    margins.append(margin); cursor = b
assert M == c['budget_units']
result = dict(audit='Independent standard-library exact budget and core-margin check; no geometric sweep',certificate_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),physical_points=len(points),unique_physical_points=len(set(points)),recomputed_budget=M,claimed_budget=c['budget_units'],sum_absolute_mobius_weights=Q,absolute_less_2pow50=Q<2**50,max_input_feature_weight=maxweight,max_coefficient_sum=maxcoeffsum,max_rule_size=maxrule,distinct_rules=len(patterns),intervals=len(c['entries']),last_halfangle=str(cursor),covers_pi_over_4=cursor*cursor+2*cursor>1,minimum_strict_margin=str(min(margins)),minimum_strict_margin_gt_1e_10=min(margins)>F(1,10**10),target=str(L/A))
print(json.dumps(result,indent=2))
