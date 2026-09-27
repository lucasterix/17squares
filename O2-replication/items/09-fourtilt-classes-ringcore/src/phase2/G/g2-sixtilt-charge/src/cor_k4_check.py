# cor_k4_check.py -- Corollary (c): in the class k=4 (exactly four tilts > 1/64 rad) every exceptional tilt tau has
# tan(tau/2) >= b_J where J is the largest index such that ALL intervals 0..J have m_j > M - 13*Gs - 3*Ga.
# Uses path-B minima only (files given). The 13 near-axis squares have tilt <= 1/64 rad, hence lie in intervals with
# a_j <= tan(1/128) <= 256/32767 (sin x <= x, cos x >= 1 - x^2/2). usage: cor_k4_check.py cert J_required minima...
# exit 0 iff the excluded prefix reaches J_required.
import sys, json, hashlib
from fractions import Fraction as Fr
cert_path = sys.argv[1]
Jreq = int(sys.argv[2])
raw = open(cert_path, 'rb').read(); sha = hashlib.sha256(raw).hexdigest(); cert = json.loads(raw)
M = cert['budget_units']; ent = cert['entries']
m = {}
for f in sys.argv[3:]:
    for line in open(f):
        d = json.loads(line)
        if d.get('kind') == 'header':
            assert d['sha'] == sha
        if d.get('kind') == 'interval':
            m[int(d['idx'])] = int(d['min'])
assert len(m) == len(ent)
ua = Fr(256, 32767)
Js = [j for j in range(len(ent)) if Fr(ent[j][0]) <= ua]
Gs = min(m[j] for j in Js); Ga = min(m.values())
cap = M - 13 * Gs - 3 * Ga
J = -1
for j in range(len(ent)):
    if m[j] > cap:
        J = j
    else:
        break
print(json.dumps(dict(cap=cap, Gs13=Gs, Ga=Ga, J=J, b_J=ent[J][1], ok=J >= Jreq)))
sys.exit(0 if J >= Jreq else 3)
