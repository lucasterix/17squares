"""Independent direct 5^9 enumeration; no producer count functions imported."""
from pathlib import Path
from itertools import product
from math import comb
from fractions import Fraction as Q
import json,time,hashlib,resource
resource.setrlimit(resource.RLIMIT_CPU,(28,30))
start=time.process_time(); ROOT=Path(__file__).resolve().parent.parent
source=ROOT/'master/run_quarter/training.jsonl'; rows=[json.loads(x) for x in source.read_text().splitlines()]
TILES=(0,1,6,7,12,13); powers=[5**j for j in range(6)]
bad=bytearray(5**6); clauses=[]
for row in rows:
 if row['status']!='CLOSED': continue
 lit=row['tiles']; assert len(lit) in (3,4) and len({x%36 for x in lit})==len(lit)
 assert all(x%36 in TILES and x//36 in range(4) for x in lit)
 fixed={TILES.index(x%36):x//36+1 for x in lit}; free=[i for i in range(6) if i not in fixed]
 base=sum(powers[i]*d for i,d in fixed.items())
 for ext in product(range(5),repeat=len(free)):
  code=base+sum(powers[i]*d for i,d in zip(free,ext)); bad[code]=1
 clauses.append(frozenset(lit))
assert len(clauses)==len(set(clauses))==967
hit=[0]*7
for v in product(range(5),repeat=6):
 if bad[sum(d*w for d,w in zip(v,powers))]: hit[sum(d!=0 for d in v)]+=1
single=sum(hit[m]*comb(30,17-m)*4**(17-m) for m in range(7))
# Full 3x3 grid is row-major: indices 0,1,2 / 3,4,5 / 6,7,8.
# Source strip is 0,1,3,4,6,7. Diagonal image uses 0,3,1,4,2,5.
flip=(0,4,3,2,1); p=[0]*10
for v in product(range(5),repeat=9):
 a=v[0]+5*v[1]+25*v[3]+125*v[4]+625*v[6]+3125*v[7]
 if bad[a]: continue
 b=flip[v[0]]+5*flip[v[3]]+25*flip[v[1]]+125*flip[v[4]]+625*flip[v[2]]+3125*flip[v[5]]
 if bad[b]: continue
 p[sum(d!=0 for d in v)]+=1
# Independent dynamic programming for four corners, truncated at occupancy 17.
dp=[1]+[0]*17
for _ in range(4):
 dp=[sum(dp[n-k]*p[k] for k in range(min(n,9)+1)) for n in range(18)]
total=comb(36,17)*4**17; rest=dp[17]
expected=json.loads((ROOT/'GLOBAL_D4.json').read_text()); original=json.loads((ROOT/'GLOBAL_COUNT.json').read_text())
assert p==list(map(int,expected['corner_survivor_polynomial_coefficients']))
assert rest==int(expected['remaining_root_cells'])
assert single==int(original['excluded_root_cells'])
# Rational coverage checks; q=sqrt(2)-1 is covered since (T0+1)^2>2.
T=Q(467,100); t0=Q(4143,10000); assert 2*((T-1)/6)**2<1 and (t0+1)**2>2
bins=[(-t0+k*t0/2,-t0+(k+1)*t0/2) for k in range(4)]
assert all((-b,-a)==bins[3-k] for k,(a,b) in enumerate(bins))
# Source row-to-certificate domain identity, not full proof replay.
for row in rows:
 if row['status']!='CLOSED': continue
 c=json.loads((ROOT/'master/run_quarter/certs'/f"{row['cert']}.json").read_text())
 assert c['tiles']==row['tiles'] and c['L']=='467/100'
 assert hashlib.sha256(json.dumps(c,sort_keys=True,separators=(',',':')).encode()).hexdigest()==row['cert']
report=dict(status='PASS_INDEPENDENT_DIRECT_D4_COUNT',full_corner_states=5**9,
 clauses=967,local_polynomial=p,single_corner_excluded=str(single),root_cells=str(total),remaining_root_cells=str(rest),excluded_fraction=str(Q(total-rest,total)),cpu_s=time.process_time()-start,
 source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),proofs_replayed=False,
 scope='Direct formal-cell enumeration and source certificate identity; soundness conditional on separate full certificate replay; no optimum claim')
(ROOT/'endgame/D4_INDEPENDENT_REPLAY.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
