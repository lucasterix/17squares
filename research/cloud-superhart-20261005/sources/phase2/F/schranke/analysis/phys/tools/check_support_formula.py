"""Kleine unabhängige Vollaufzählung gegen die verwendete Stützfunktion."""
import itertools,json,os,random,time
from pathlib import Path
from count_cover import comps
start=time.process_time();rng=random.Random(19);cases=0
for sizes,bands in [([2,1],[3,2]),([3,2],[3,3]),([2,2,1],[2,3,2])]:
 per=[list(comps(n,b)) for n,b in zip(sizes,bands)]
 for _ in range(20):
  gamma=[[rng.randrange(-3,10) for _ in range(b)] for b in bands];seed=sum(n*g[0] for n,g in zip(sizes,gamma));losses=sorted([max(0,g[0]-min(g[1:])) for n,g in zip(sizes,gamma) for _ in range(n)],reverse=True)
  for radius in range(sum(sizes)+1):
   exact=min(sum(sum(k*v for k,v in zip(c,g)) for c,g in zip(profile,gamma)) for profile in itertools.product(*per) if sum(n-c[0] for n,c in zip(sizes,profile))<=radius)
   greedy=seed-sum(losses[:radius]);assert exact==greedy
   # Die optimale Schwelle liegt bei 0 oder einem der ganzzahligen Verluste.
   dual=min(radius*tau+sum(max(delta-tau,0) for delta in losses) for tau in [0]+losses);assert seed-dual==exact;cases+=1
  source=[rng.choice(cp) for cp in per];seed=sum(sum(n*v for n,v in zip(c,g)) for c,g in zip(source,gamma));losses=sorted([v-min(g) for c,g in zip(source,gamma) for n,v in zip(c,g) for _ in range(n)],reverse=True)
  for radius in range(sum(sizes)+1):
   exact=min(sum(sum(k*v for k,v in zip(c,g)) for c,g in zip(profile,gamma)) for profile in itertools.product(*per) if sum(sum(max(x-y,0) for x,y in zip(s,c)) for s,c in zip(source,profile))<=radius)
   greedy=seed-sum(losses[:radius]);assert exact==greedy;dual=min(radius*tau+sum(max(delta-tau,0) for delta in losses) for tau in [0]+losses);assert seed-dual==exact;cases+=1
rec=dict(status='PASS_EXHAUSTIVE_INTEGER_SUPPORT_FORMULA',cases=cases,cpu=time.process_time()-start);(Path(os.environ['S'])/'data/support_formula_check.json').write_text(json.dumps(rec,indent=2));print(json.dumps(rec))
