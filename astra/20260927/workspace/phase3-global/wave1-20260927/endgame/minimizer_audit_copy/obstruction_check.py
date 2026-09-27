from pathlib import Path
from fractions import Fraction as F
import json,time,copy
from checker import geom
def midpoint(box):
 return [{'x':sum(map(F,q['x']))/2,'y':sum(map(F,q['y']))/2,'t':sum(map(F,q['t']))/2} for q in box['sq']]
def grad(box,desc):
 p=midpoint(box);n=len(p)
 def uv(i):
  t=p[i]['t'];c=(1-t*t)/(1+t*t);s=2*t/(1+t*t);return (c,s),(-s,c)
 def vert(i,k):
  u,v=uv(i);aa,bb=[(1,1),(-1,1),(-1,-1),(1,-1)][k];return tuple((aa*u[j]+bb*v[j])/2 for j in (0,1))
 def jj(a):return -a[1],a[0]
 def dot(a,b):return a[0]*b[0]+a[1]*b[1]
 z=[F(0)]*(3*n+1)
 if desc[0]=='wall':
  _,i,k,ax,right=desc;sg=-1 if right else 1;w=vert(i,k);z[3*i+ax]=F(sg);z[3*i+2]=sg*jj(w)[ax];z[-1]=F(right)
 else:
  _,a,b,edge,k=desc;u,v=uv(b);nm=[u,v,tuple(-q for q in u),tuple(-q for q in v)][edge];w=vert(a,k);r=(p[a]['x']-p[b]['x']+w[0],p[a]['y']-p[b]['y']+w[1]);z[3*a]=nm[0];z[3*a+1]=nm[1];z[3*b]=-nm[0];z[3*b+1]=-nm[1];z[3*a+2]=dot(nm,jj(w));z[3*b+2]=dot(jj(nm),r)
 return z

def check(box,c):
 base,rows=geom(box);available={tuple(desc) for desc,_ in rows};s=[F(0)]*(3*len(box['sq'])+1)
 for term in c['terms']:
  if tuple(term['row']) not in available:return False
  lam=F(term['lambda'])
  if lam<0:return False
  g=grad(box,term['row']);s=[a+lam*b for a,b in zip(s,g)]
 return s==[F(0)]*(len(s)-1)+[F(1)]

P=Path(__file__).resolve().parent;t0=time.process_time();w0=time.monotonic()
boxes={b['id']:b for b in json.loads((P/'FAMILY.json').read_text())['boxes']}
cs=[json.loads(s) for s in (P/'obstructions.jsonl').read_text().splitlines()]
results=[{'id':c['id'],'ok':check(boxes[c['id']],c),'support':len(c['terms'])} for c in cs]
controls=[]
for c in cs[:3]:
 for mode in ['zero','negate','drop']:
  bad=copy.deepcopy(c)
  if mode=='zero':
   for t in bad['terms']:t['lambda']='0'
  if mode=='negate':bad['terms'][0]['lambda']=str(-F(bad['terms'][0]['lambda']))
  if mode=='drop':bad['terms'].pop(0)
  controls.append({'id':c['id'],'mode':mode,'rejected':not check(boxes[c['id']],bad)})
r={'ok':all(x['ok'] for x in results) and all(x['rejected'] for x in controls),'results':results,'controls':controls,'cpu_s':time.process_time()-t0,'wall_s':time.monotonic()-w0}
(P/'OBSTRUCTION_CHECK.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k] for k in ['ok','cpu_s','wall_s']}));raise SystemExit(0 if r['ok'] else 1)
