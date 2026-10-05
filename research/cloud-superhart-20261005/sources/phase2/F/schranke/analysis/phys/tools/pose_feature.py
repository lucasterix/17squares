"""NUMERISCHE Einbettung einer exakt geprüften Poseunion in den Ladungs-Sweep.

Die eingeschriebenen Rechtecke werden rational auf Zugehörigkeit geprüft.
Ein neues vollständiges Ladungszertifikat ist noch nicht implementiert.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib,json,math
import numpy as np

T=F('4675530093604551/1000000000000000')
IMAGES=[([[1,0],[0,1]],[0,0],1),([[-1,0],[0,1]],[T,0],-1),([[1,0],[0,-1]],[0,T],-1),([[-1,0],[0,-1]],[T,T],1),([[0,1],[1,0]],[0,0],-1),([[0,-1],[1,0]],[T,0],1),([[0,1],[-1,0]],[0,T],1),([[0,-1],[-1,0]],[T,T],-1)]

def union_rectangles(rectangles):
    if not rectangles:return []
    xs=sorted({v for rect in rectangles for v in rect[:2]});out=[]
    for lo,hi in zip(xs,xs[1:]):
        intervals=sorted((r[2],r[3]) for r in rectangles if r[0]<=lo and hi<=r[1]);merged=[]
        for a,b in intervals:
            if merged and a<=merged[-1][1]:merged[-1][1]=max(merged[-1][1],b)
            else:merged.append([a,b])
        out.extend((lo,hi,a,b) for a,b in merged)
    return out

def inscribe(bounds,O,bias,t,world_center=None):
    u,v=bounds[:2];m=[sum(u)/2,sum(v)/2];r=[(u[1]-u[0])/2,(v[1]-v[0])/2];world=[m[0]-m[1],m[0]+m[1]]
    if world_center is not None:
        world=list(map(F,world_center));m=[sum(world)/2,(world[1]-world[0])/2];r=[min(m[i]-bounds[i][0],bounds[i][1]-m[i]) for i in range(2)]
        if min(r)<=0:return None
    qc=[sum(F(O[j][i])*(world[j]-F(bias[j])) for j in range(2)) for i in range(2)]
    c,s=(1-t*t)/(1+t*t),2*t/(1+t*t);center=[c*qc[0]+s*qc[1],-s*qc[0]+c*qc[1]]
    # root latent coordinates = [[1,1],[-1,1]]/2 * O * Rot(theta) * query coordinates + offset.
    A=[[sum(F(([1,1],[-1,1])[i][j])*F(O[j][k])/2 for j in range(2)) for k in range(2)] for i in range(2)]
    coef=[[abs(A[i][0]*c+A[i][1]*s),abs(-A[i][0]*s+A[i][1]*c)] for i in range(2)];aa=np.array([[float(x) for x in row] for row in coef]);rr=np.array(list(map(float,r)));candidates=[]
    for k in range(2):
        if aa[k,0]>1e-14 and aa[k,1]>1e-14:candidates.append(rr[k]/(2*aa[k]))
    try:candidates.append(np.linalg.solve(aa,rr))
    except np.linalg.LinAlgError:pass
    candidates=[x for x in candidates if np.all(x>0) and np.all(aa@x<=rr*(1+1e-10))]
    if not candidates:return None
    rx,ry=max(candidates,key=lambda x:x.prod());den=10**10;radii=[F(math.floor(float(x)*(1-1e-7)*den),den) for x in [rx,ry]]
    if min(radii)<=0:return None
    assert all(sum(coef[i][j]*radii[j] for j in range(2))<=r[i] for i in range(2))
    return center[0]-radii[0],center[0]+radii[0],center[1]-radii[1],center[1]+radii[1]

class PoseFeature:
    def __init__(self,path,intervals,guide=None):
        raw=Path(path).read_bytes();d=json.loads(raw);v=json.loads(Path(path).with_name(Path(path).stem+'_js_verify.json').read_text());assert v['status'] in ['PASS_EXACT_POSE_UNION_CAPACITY','PASS_EXACT_POSE_GRAPH_UNION_CAPACITY2'] and v['sha256']==hashlib.sha256(raw).hexdigest();assert d['center_matrix']==[[1,-1],[1,1]]
        self.capacity=d['capacity'];assert (self.capacity,v['status']) in [(1,'PASS_EXACT_POSE_UNION_CAPACITY'),(2,'PASS_EXACT_POSE_GRAPH_UNION_CAPACITY2')]
        self.cells=[[[F(x) for x in axis] for axis in box] for box in d['cells']];self.ivs={round(float(iv['theta']),12):iv for iv in intervals};self.cache={};self.sha=v['sha256'];self.guides={}
        if guide:
            g=json.loads(Path(guide).read_text());poses=next(r for r in g['results'] if r['margin']==.02)['poses']
            for x,y,theta,*_ in poses:
                key=round(float(theta)%(math.pi/2),10);self.guides.setdefault(key,[]).append((F(round(x*10**10),10**10),F(round(y*10**10),10**10)))
    def rectangles(self,theta):
        key=round(float(theta),12)
        if key in self.cache:return self.cache[key]
        iv=self.ivs[key];lo,hi,t=F(iv['a']),F(iv['tb']),F(iv['t']);result=[]
        for O,bias,sg in IMAGES:
            z=sorted([sg*lo,sg*hi]);variants=[z]
            for k in [-1,1]:
                if k==1:variants.append(sorted([(x+1)/(1-x) for x in z]))
                else:variants.append(sorted([(x-1)/(1+x) for x in z]))
            rects=[]
            guides=self.guides.get(round((sg*float(theta))%(math.pi/2),10),[])
            for cell in self.cells:
                if any(cell[2][0]<=a and b<=cell[2][1] for a,b in variants):
                    rect=inscribe(cell,O,bias,t)
                    if rect:rects.append(rect)
                    for point in guides:
                        rect=inscribe(cell,O,bias,t,point)
                        if rect:rects.append(rect)
            # Interiors are disjoint within one image. Boundary membership uses OR.
            result.append(np.array([[float(x) for x in rect] for rect in union_rectangles(rects)]).reshape(-1,4))
        self.cache[key]=result;return result
    def value(self,p):
        x,y,theta=map(float,p);c,s=math.cos(theta),math.sin(theta);u,v=c*x+s*y,-s*x+c*y
        return sum(int(np.any((R[:,0]<=u)&(u<=R[:,1])&(R[:,2]<=v)&(v<=R[:,3]))) for R in self.rectangles(theta))

class FeatureFS:
    def __init__(self,base,feature,K):self.base=base;self.feature=feature;self.K=K;self.lastW=None;self.baseW=None
    def boxes(self,th,b,W):
        if W is not self.lastW:self.lastW=W;self.baseW={k:v for k,v in W.items() if k<self.K}
        arrays=self.base.boxes(th,b,self.baseW);eta=W.get(self.K,0.)
        if not eta:return arrays
        R=np.concatenate(self.feature.rectangles(th),axis=0)
        if not len(R):return arrays
        return tuple(np.r_[a,R[:,k]] for k,a in enumerate(arrays[:4]))+(np.r_[arrays[4],np.full(len(R),eta)],)

class PoseSystem:
    def __init__(self,base,feature):
        self.base=base;self.feature=feature;self.K=len(base.orbits);self.orbits=base.orbits+[dict(kind='pose_union',images=list(range(8)),budget=feature.capacity)];self.cost=np.r_[base.cost,8.*feature.capacity];self.fs=FeatureFS(base.fs,feature,self.K)
    def row(self,p,b):return np.r_[self.base.row(p,b),self.feature.value(p)]
    def row_sparse(self,p,b):
        ids,vals=self.base.row_sparse(p,b);v=self.feature.value(p)
        return (np.r_[ids,self.K],np.r_[vals,v]) if v else (ids,vals)
