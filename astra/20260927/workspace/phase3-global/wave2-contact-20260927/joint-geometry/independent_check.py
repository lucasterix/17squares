"""Independent bounded-domain exact proof replay; no producer/vendor import."""
from fractions import Fraction as Q
from pathlib import Path
import json, hashlib, time, copy, itertools, math
P=Path(__file__).resolve().parent
T=Q(4143,10000); CW=Q(1,10)
def require(test,msg):
    if not test: raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cs(t):return ((1-t*t)/(1+t*t),2*t/(1+t*t))
def rotate(v,m):
    x,y=v
    for _ in range(m):x,y=-y,x
    return x,y
def support(iv):
    a,b=iv
    if a<=0<=b:return Q(1,2)
    return min(sum(map(abs,cs(a))),sum(map(abs,cs(b))))/2

def pairheight(u,v):
    if max(u[0],v[0])<=min(u[1],v[1]):return Q(1)
    values=[]
    for s,t in itertools.product(u,v):
        c,d=cs(s);e,f=cs(t);cos=c*e+d*f;sin=d*e-c*f
        if cos<=0:return Q(1)
        values.append((1+cos+abs(sin))/2)
    return min(values)
def extent(n,box):
    return sum(n[k]*(box[2*k+1] if n[k]>0 else box[2*k]) for k in range(2))
def arc(a,b,m,h,off,code):
    require(a<=b,'reversed arc')
    if a==b:
        require(code=='P','point arc code');return [(*rotate(cs(a),m),h)]
    if code=='C':
        count=max(2,math.ceil((b-a)/CW));vs=[rotate(cs(a+(b-a)*Q(k,count)),m) for k in range(count+1)]
        rr=[(*vs[0],h),(*vs[-1],h)]
        for u,v in zip(vs,vs[1:]):rr.append((u[0]+v[0],u[1]+v[1],h*(1+u[0]*v[0]+u[1]*v[1])))
        return rr
    require(code in ('T10','T01','T11'),'invalid tangent code')
    cm,sm=cs((a+b)/2);ca,sa=cs(a);cb,sb=cs(b)
    da=sa*cm-ca*sm;db=sb*cm-cb*sm
    require(da<=0<=db and ca*cm+sa*sm>0 and cb*cm+sb*sm>0,'invalid arc span')
    ex,ey=rotate((cm,sm),m);px,py=-ey,ex
    ph=extent((px,py),off);pl=-extent((-px,-py),off)
    require(max(ph*db,pl*da)<h,'tangent transverse bound')
    require(pl>=0 or code[1]=='1','missing negative transverse side')
    require(ph<=0 or code[2]=='1','missing positive transverse side')
    return [(ex+d*px,ey+d*py,h) for d,on in ((da,code[1]),(db,code[2])) if on=='1']
class Exact:
    def __init__(self,case):
        self.L=Q(case['L']);self.mem=[]
        for label,box,iv in case['members']:
            require(type(label)==int,'label');require(len(box)==4 and len(iv)==2,'domain dimensions')
            b=tuple(map(Q,box));v=tuple(map(Q,iv))
            require(b[0]<=b[1] and b[2]<=b[3] and -1<=v[0]<=v[1]<=1,'invalid domain')
            r=support(v);self.mem.append((label,(max(b[0],r),min(b[1],self.L-r),max(b[2],r),min(b[3],self.L-r)),v))
        require(len(set(m[0] for m in self.mem))==len(self.mem),'duplicate label')
        self.n=len(self.mem);self.pairs=list(itertools.combinations(range(self.n),2));self.stats={'B':0,'L':0,'E':0,'X':0,'pruned':0};self.margins=[]
    def pair(self,index,codes):
        require(type(index)==int and 0<=index<len(self.pairs),'pair index')
        require(type(codes)==list and len(codes)==8,'eight codes required')
        i,j=self.pairs[index];a=self.mem[i][1];b=self.mem[j][1]
        off=(b[0]-a[1],b[1]-a[0],b[2]-a[3],b[3]-a[2]);u=self.mem[i][2];v=self.mem[j][2];h=pairheight(u,v);rr=[]
        for m in range(4):
            for k,iv in enumerate((u,v)):rr+=arc(*iv,m,h,off,codes[2*m+k])
        return i,j,rr,off
    def check(self,pf,rows=()):
        require(type(pf)==list and pf,'proof list');tag=pf[0]
        require(tag in ('B','L','E','X'),'proof tag');self.stats[tag]+=1
        if tag=='X':
            require(len(pf)==2 and type(pf[1])==int and 0<=pf[1]<self.n,'X structure');b=self.mem[pf[1]][1]
            require(b[0]>b[1] or b[2]>b[3],'nonempty X');return
        if tag=='L':
            require(len(pf)==2 and type(pf[1])==list and len(pf[1])==len(rows),'leaf dimensions')
            y=list(map(Q,pf[1]));require(all(t>=0 for t in y),'negative multiplier');coeff=[[Q(0),Q(0)] for _ in self.mem];rhs=Q(0)
            for weight,(i,j,nx,ny,h) in zip(y,rows):
                coeff[i][0]-=weight*nx;coeff[i][1]-=weight*ny;coeff[j][0]+=weight*nx;coeff[j][1]+=weight*ny;rhs+=weight*h
            bound=sum(extent(c,m[1]) for c,m in zip(coeff,self.mem));require(bound<rhs,'strict Farkas fails');self.margins.append(rhs-bound);return
        require(len(pf)==(4 if tag=='B' else 3),'branch structure');i,j,rr,off=self.pair(pf[1],pf[2])
        children={}
        if tag=='B':
            require(type(pf[3])==list,'children type')
            for item in pf[3]:
                require(type(item)==list and len(item)==2,'child structure');k,child=item
                require(type(k)==int and 0<=k<len(rr) and k not in children,'child index');children[k]=child
        for k,(x,y,h) in enumerate(rr):
            if k in children:self.check(children[k],rows+((i,j,x,y,h),))
            else:require(extent((x,y),off)<h,'missing feasible branch');self.stats['pruned']+=1

def bindings():
    freeze=json.loads((P/'FREEZE.json').read_text())
    for rel,digest in freeze['sources'].items():require(sha(P/rel)==digest,'source changed: '+rel)
    cases=json.loads((P/'FAMILY.json').read_text());require(len(cases)==33,'case count')
    old=json.loads((P.parent/'physical-filter/FAMILY.json').read_text())['boxes'];primary=[b for b in old if b['group'].startswith('primary')]
    require(len(primary)==32,'primary count')
    for c,b in zip(cases[:32],primary):
        expected=[[i,q['x']+q['y'],q['t']] for i,q in enumerate(b['sq'])]
        require(c['id']==b['id'] and Q(c['L'])==Q(b['L'][1]) and c['members']==expected,'primary domain mismatch')
    coarsepath=P.parents[1]/'global-resolution-20260927/cluster-barrier/arity15/FAMILY.json';f=json.loads(coarsepath.read_text());edges=f['angle_edges']
    expected=[[q['tile'],q['box'],[edges[q['angle_class']],edges[q['angle_class']+1]]] for q in f['family']]
    require(cases[-1]['id']=='coarse17_full_classes' and Q(cases[-1]['L'])==Q(f['L']) and cases[-1]['members']==expected,'coarse domain mismatch')
    return cases,coarsepath

def run():
    start=time.process_time();cases,coarsepath=bindings();certs=[json.loads(s) for s in (P/'certificates.jsonl').read_text().splitlines()]
    require(len(certs)==33 and [c['id'] for c in certs]==[c['id'] for c in cases],'record coverage')
    results=[];closed=[]
    for case,c in zip(cases,certs):
        ck=Exact(case);require(c['kind'] in ('EMPTY','OPEN'),'record kind')
        if c['kind']=='EMPTY':ck.check(c['proof']);closed.append((case,c))
        results.append({'id':case['id'],'kind':c['kind'],'stats':ck.stats,'min_margin':str(min(ck.margins)) if ck.margins else None})
    controls={}
    def reject(name,case,pf):
        try:Exact(case).check(pf)
        except (ValueError,TypeError,IndexError,KeyError,ZeroDivisionError):controls[name]=True
        else:controls[name]=False
    case,c=closed[0];pf=c['proof']
    q=copy.deepcopy(pf);q[3]=[];reject('all_children_removed',case,q)
    q=copy.deepcopy(pf);q[3].append(q[3][0]);reject('duplicate_child',case,q)
    q=copy.deepcopy(pf);q[1]=-1;reject('negative_pair_index',case,q)
    q=copy.deepcopy(pf);q[2][0]='Txx';reject('malformed_family_code',case,q)
    def leaf(p):
        if p[0]=='L':return p
        for _,ch in p[3]:
            z=leaf(ch)
            if z is not None:return z
    q=copy.deepcopy(pf);z=leaf(q);z[1]=['0']*len(z[1]);reject('zero_Farkas_multipliers',case,q)
    q=copy.deepcopy(pf);z=leaf(q);z[1][0]='-1';reject('negative_multiplier',case,q)
    reject('false_empty_tight_box',case,['X',0])
    reject('strict_zero_margin',case,['L',[]])
    reject('false_pair_empty',case,['E',pf[1],pf[2]])
    # Closed-contact equality is not an impossible disjunct.
    controls['touching_boundary_retained']=extent((Q(1),Q(0)),(Q(1),Q(1),Q(0),Q(0)))==Q(1)
    for c0 in cases:Exact(c0)
    require(all(controls.values()),'negative control failed')
    sources={str(z):sha(z) for z in [P/'independent_check.py',P/'FREEZE.json',P/'FAMILY.json',P/'certificates.jsonl',P/'PRODUCTION.json',P.parent/'physical-filter/FAMILY.json',coarsepath]}
    out={'ok':True,'complete':True,'domain_count':33,'primary_empty':len(closed),'closed_ids':[c['id'] for _,c in closed],'coarse17':'OPEN','results':results,'controls':controls,'cpu_s':time.process_time()-start,'sources':sources,'scope':'Independent exact bounded-domain kernel; no producer/vendor import, no root cube enumeration, no global claim.'}
    (P/'INDEPENDENT_CHECK.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['results','sources']},indent=2))
if __name__=='__main__':run()
