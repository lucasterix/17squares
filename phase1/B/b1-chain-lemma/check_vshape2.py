"""check_vshape2.py -- FLOAT check of the refined Corollary 3.4 (with chi(eta) term):
h_B(u) >= c+2s + (kappa(beta)|sin b| + s*chi(eta)*|b|)/2 - (2c+s)(1-cos b)/2 - s*Delta*tan(delta),
for |alpha|<=eta, |alpha-beta|<=eta, delta in {alpha,beta}; chi(eta)=(cos eta+sin eta-1)/eta."""
import math, random, json
rng = random.Random(4242)
def om(a): return abs(math.cos(a)) + abs(math.sin(a))
def verts(x, y, ph):
    c, s = math.cos(ph), math.sin(ph)
    return [(x + (e1*c - e2*s)/2, y + (e1*s + e2*c)/2) for e1, e2 in ((1,1),(-1,1),(-1,-1),(1,-1))]
viol = 0; n = 0; mins = 1e9
for _ in range(200000):
    psi = rng.uniform(0, math.pi/2); c, s = math.cos(psi), math.sin(psi)
    eta = rng.uniform(0.01, math.pi/2)
    al = rng.uniform(-min(eta, math.pi/4), min(eta, math.pi/4))
    be = al + rng.uniform(-eta, eta)
    if abs(be) > math.pi/4: continue
    de = al if rng.random() < 0.5 else be
    xA = om(al)/2 + rng.choice([0, rng.uniform(0, 1)]); yA = om(al)/2 + rng.choice([0, rng.uniform(0, 1)])
    xB = om(be)/2 + rng.choice([0, rng.uniform(0, 1)]); r4 = rng.choice([0, rng.uniform(0, 0.5)])
    nA = -math.sin(de)*xA + math.cos(de)*yA
    yB = (nA + (om(al-de) + om(be-de))/2 + r4 + math.sin(de)*xB)/math.cos(de)
    top = max(c*v[0] + s*v[1] for v in verts(xB, yB, be))
    kap = s if math.sin(be) >= 0 else 2*c - s
    chi = (math.cos(eta) + math.sin(eta) - 1)/eta
    bound = c + 2*s + (kap*abs(math.sin(be)) + s*chi*abs(be))/2 - (2*c + s)*(1 - math.cos(be))/2 - s*(xA - xB)*math.tan(de)
    sl = top - bound; mins = min(mins, sl); n += 1
    if sl < -1e-12: viol += 1
res = dict(samples=n, violations=viol, min_slack=mins)
print(res)
json.dump(res, open('results/check_vshape2.json', 'w'), indent=1)
