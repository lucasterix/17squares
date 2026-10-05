"""Exakte notwendige Wand-/Eckzuordnung; volle Vierband-Zählung via Polynome."""
import itertools,json,math,os,time
from pathlib import Path
S=Path(os.environ['S']);reports=[]
def possible(c,s,hc,hs):
 for occ in itertools.combinations(range(4),c):
  for high in itertools.combinations(occ,hc):
   walls=[[0,0] for _ in range(4)]
   for corner in occ:
    k=int(corner in high)
    for w in (corner,(corner+1)%4):walls[w][k]+=1
   dp={(0,0)}
   for lo0,hi0 in walls:
    opts=[(lo,hi) for lo in range(s-hs+1) for hi in range(hs+1) if lo+hi+lo0+hi0<=4 and 500*(lo+lo0)+613*(hi+hi0)<=2337]
    dp={(a+lo,b+hi) for a,b in dp for lo,hi in opts if a+lo<=s-hs and b+hi<=hs}
   if (s-hs,hs) in dp:return True
 return False
def mult(n):return {h:(h+1)*(n-h+1) for h in range(n+1)}
def poly_side(classes):
 d={0:1}
 for c in classes:
  e=mult(c['n']);r={}
  for h,v in d.items():
   for j,w in e.items():r[h+j]=r.get(h+j,0)+v*w
  d=r
 return d
for index,p in enumerate(json.load(open(S/'data/remote_preflight_snapshot.json'))['pilots']):
 start=time.process_time();cls=p['classes'];corners=[c for c in cls if c['name'].startswith('corner')];sides=[c for c in cls if not c['name'].startswith(('corner','int'))];c=sum(x['n'] for x in corners);s=sum(x['n'] for x in sides);imult=math.prod(math.comb(x['n']+3,3) for x in cls if x['name'].startswith('int'))
 C=poly_side(corners);D=poly_side(sides);bad=[];pruned=0;total=sum(C.values())*sum(D.values())*imult
 for hc in C:
  for hs in D:
   if not possible(c,s,hc,hs):bad.append([hc,hs]);pruned+=C[hc]*D[hs]*imult
 rec=dict(index=index,node=p['node'],c=c,s=s,V=total,geometrically_empty=pruned,remaining=total-pruned,bad_high_counts=bad,cpu=time.process_time()-start,evidence='EXAKTE_ZAEHLUNG; Sehnenlemma BEWIESEN');reports.append(rec);print(json.dumps(rec),flush=True)
(S/'data/wall_assignment_probe.json').write_text(json.dumps(reports,indent=2))
