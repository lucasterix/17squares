"""a3 FLOAT cross-check of a4b's D4 table (own code): for g in D4\\{id} acting on [0,U]^2, pose distance
max(|dx|,|dy|,|da|_{pi/2}); d(g) = max_i min_j dist(gQ_i,Q_j), N(g,1/10) = #{i: min_j dist <= 1/10}, i,j in core."""
import json, math
E1 = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'))
U = float(E1['U_float'].split()[0].strip('['))
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
P = {s['i']: (s['float'][0], s['float'][1], math.atan2(s['float'][3], s['float'][2])) for s in E1['squares']}
def ang(d): d = math.fmod(d, math.pi / 2); d = abs(d); return min(d, math.pi / 2 - d)
def app(rot, refl, p):
    x, y, a = p
    if refl: x, a = U - x, -a
    for _ in range(rot): x, y, a = U - y, x, a + math.pi / 2
    return x, y, a
res = []
for refl in (0, 1):
    for rot in range(4):
        if (rot, refl) == (0, 0): continue
        mins = []
        for i in CORE:
            gi = app(rot, refl, P[i]); mins.append(min(max(abs(gi[0] - P[j][0]), abs(gi[1] - P[j][1]), ang(gi[2] - P[j][2])) for j in CORE))
        res.append(dict(g=[rot, refl], d=max(mins), N01=sum(1 for m in mins if m <= 0.1), N_03=sum(1 for m in mins if m <= 0.03 + 1e-4)))
ident = [min(max(abs(P[i][0] - P[j][0]), abs(P[i][1] - P[j][1]), ang(P[i][2] - P[j][2])) for j in CORE) for i in CORE]
print(json.dumps(dict(table=res, min_d=min(r['d'] for r in res), max_N01=max(r['N01'] for r in res), identity_N01=sum(1 for m in ident if m <= 0.1))))
