"""NUMERISCHE Intervallpunktladungen auf gemeinsamen physischen Profilen.

Gültige globale Punktregeln aus WANDPOTENTIAL_BEWEIS.md. Der Sweep
zerlegt physische Boxen an allen aktiven Punktereignissen vollständig.
Rationale Winkeluntergrenzen sind streng verkleinert. Noch kein G2-Export.
"""
import numpy as np,highspy
from fractions import Fraction as F
from wall_interval_probe import qlower
from physical_frame_lp import PhysicalLP
T=F('4675530093604551/1000000000000000')
class ExtendedSystem:
    def __init__(self,base,points):
        self.base=base;self.fs=base.fs;self.orbits=base.orbits+[dict(kind='wall_interval_point',images=[(i,)],budget=1) for i in range(len(points))];self.cost=np.r_[base.cost,np.ones(len(points))]
    def row_sparse(self,p,b):return self.base.row_sparse(p,b)
class WallPointLP(PhysicalLP):
    def __init__(self,system,mirrored,L,classes,ivs,points):
        self.coreK=len(system.orbits);self.points=[(int(w),F(s)) for w,s in points];self.q={round(float(iv['theta']),12):qlower(F(iv['a']),F(iv['tb']))-F(1,10**10) for cl in classes for iv in cl['ivs']}
        self.lastW=None;self.baseW=None
        self.assigned=[]
        for cl in classes:
            name=cl['name'];wall=[]
            if name.startswith('mid'):wall=[int(name[3:])]
            if name.startswith('corner'):k=int(name[6:]);wall=[k,(k-1)%4]
            self.assigned.append(wall)
        super().__init__(ExtendedSystem(system,self.points),ExtendedSystem(mirrored,self.points),L,classes,ivs)
    def values(self,ci,p):
        q=float(self.q[round(abs(float(p[2])),12)]);tangent=[p[0],p[1],self.L-p[0],self.L-p[1]]
        return [(self.coreK+k,1.) for k,(wall,s) in enumerate(self.points) if wall in self.assigned[ci] and abs(float(tangent[wall])-float(s))<=q]
    def add_rows(self,items):
        if not items:return
        starts=[];idx=[];val=[]
        for ci,p,b in items:
            self.placements.append((ci,p,b));nz,v=self.S.base.row_sparse(p,b);extra=self.values(ci,p);starts.append(len(idx));idx.extend(nz);val.extend(v)
            for j,w in extra:idx.append(j);val.append(w)
            idx.append(self.K+ci);val.append(-1.)
        self.h.addRows(len(items),np.full(len(items),float(self.margin)),np.full(len(items),highspy.kHighsInf),len(idx),np.asarray(starts,np.int32),np.asarray(idx,np.int32),np.asarray(val,float));self.nrows+=len(items);self._dirty=True
    def sweep(self,iv,box,mirror,W,thr,K=3):
        if bool(box[4])!=mirror:return []
        ci=box[5];active=[(wall,float(s),W.get(self.coreK+k,0.)) for k,(wall,s) in enumerate(self.points) if wall in self.assigned[ci] and W.get(self.coreK+k,0.)>0]
        if W is not self.lastW:self.lastW=W;self.baseW={k:v for k,v in W.items() if k<self.coreK}
        baseW=self.baseW
        if not active:return super().sweep(iv,box,mirror,baseW,thr,K)
        q=float(self.q[round(float(iv['theta']),12)]);cuts=[{box[0],box[1]},{box[2],box[3]}]
        for wall,s,eta in active:
            axis=wall%2;center=s if wall<2 else self.L-s
            for x in [center-q,center+q]:
                if box[2*axis]<x<box[2*axis+1]:cuts[axis].add(x)
        cuts=list(map(sorted,cuts));out=[]
        for x0,x1 in zip(cuts[0],cuts[0][1:]):
            for y0,y1 in zip(cuts[1],cuts[1][1:]):
                mid=[(x0+x1)/2,(y0+y1)/2];tangent=[mid[0],mid[1],self.L-mid[0],self.L-mid[1]];offset=sum(eta for wall,s,eta in active if abs(tangent[wall]-s)<=q)
                bx=(x0,x1,y0,y1,box[4],ci)
                out.extend((v+offset,p) for v,p in super().sweep(iv,bx,mirror,baseW,thr-offset,K))
        return out
def produce_sites(state,tag,max_sites=10):
    """Alle lokalen Maxima der vollständigen Winkeluntergrenzen, plus grobes Netz."""
    import pickle,json
    from pathlib import Path
    st=pickle.load(open(state,'rb'));ivs=st['classes'][0]['ivs'];qs={round(float(iv['theta']),12):float(qlower(F(iv['a']),F(iv['tb']))-F(1,10**10)) for iv in ivs};pts=[];prices=[]
    for wall in range(4):
        events=[]
        for mu,(ci,p,b) in zip(st['vertex']['mu'],st['placements']):
            if mu<1e-9:continue
            name=st['classes'][ci]['name'];assigned=[]
            if name.startswith('mid'):assigned=[int(name[3:])]
            if name.startswith('corner'):k=int(name[6:]);assigned=[k,(k-1)%4]
            if wall not in assigned:continue
            q=qs[round(abs(float(p[2])),12)];x=[p[0],p[1],float(T)-p[0],float(T)-p[1]][wall];events.extend([(x-q,float(mu)),(x+q,-float(mu))])
        events.sort();mass=0.;candidates=[]
        for k,(x,d) in enumerate(events):
            mass+=d
            if k+1<len(events) and events[k+1][0]>x:candidates.append((mass,(x+events[k+1][0])/2))
        chosen=[]
        for price,x in sorted(candidates,reverse=True):
            if price<=1.0001 or x<0 or x>float(T):continue
            if any(abs(x-y)<1e-6 for y in chosen):continue
            chosen.append(x);pts.append([wall,str(F(round(x*10**10),10**10))]);prices.append(price)
            if len(chosen)>=max_sites:break
        for k in range(1,9):
            s=T*k/9
            if not any(wall==w and abs(float(F(v)-s))<1e-6 for w,v in pts):pts.append([wall,str(s)]);prices.append(None)
    d=dict(type='physical_wall_interval_points_v1',points=pts,source=state,numerical_seed_prices=prices,whole_test_node_closed=False);Path('data',tag+'.json').write_text(json.dumps(d,indent=2));print(json.dumps(dict(sites=len(pts),file='data/'+tag+'.json')))
