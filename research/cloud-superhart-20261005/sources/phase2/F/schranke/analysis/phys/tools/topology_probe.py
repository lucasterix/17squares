"""NUMERISCH: Seitenminimum eines ausdrücklich angenommenen Paarmusters.

Die Positionsfenster werden vollständig entfernt. Winkelfixierung und gerichtete
Optionsmengen bleiben Hypothesen; das Ergebnis ist kein Klassenprofilausschluss.
"""
import argparse,json,time,itertools
from fractions import Fraction as F
from pathlib import Path
import numpy as np,highspy

def main():
    ap=argparse.ArgumentParser();ap.add_argument('chart');ap.add_argument('--common-angle',type=float);ap.add_argument('--slots',action='store_true');ap.add_argument('--all-pairs',action='store_true');a=ap.parse_args()
    d=json.loads(Path(a.chart).read_text());n=d['n'];T=5.5;ref=np.array([float(F(x)) for x in d['center']]).reshape(n,3)
    if a.common_angle is not None:
        import math
        for i in range(n):
            if abs(ref[i,2])>.1:ref[i,2]=math.tan(math.radians(a.common_angle)/2)
    us=[];vs=[]
    for x,y,t in ref:us.append(np.array([1-t*t,2*t])/(1+t*t));vs.append(np.array([-2*t,1-t*t])/(1+t*t))
    pairs=list(d['selected_pairs'])
    if a.all_pairs:
        present={tuple(p['pair']) for p in pairs}
        pairs += [dict(pair=[i,j],allowed=list(range(8))) for i,j in itertools.combinations(range(n),2) if (i,j) not in present]
    options=[(p['pair'],o) for p in pairs for o in p['allowed']];m=2*n+1+len(options);Lid=2*n
    h=highspy.Highs();h.setOptionValue('threads',1);h.setOptionValue('solver','simplex');h.setOptionValue('output_flag',False)
    costs=np.zeros(m);costs[Lid]=1;ub=np.full(m,T);ub[Lid+1:]=1
    h.addCols(m,costs,np.zeros(m),ub,0,np.zeros(m+1,dtype=np.int32),np.zeros(0,dtype=np.int32),np.zeros(0))
    if options:h.changeColsIntegrality(len(options),np.arange(Lid+1,m,dtype=np.int32),np.ones(len(options),dtype=np.uint8))
    for i in range(n):
        width=(abs(us[i][0])+abs(us[i][1]))/2
        for k in range(2):
            h.addRow(width,highspy.kHighsInf,1,np.array([2*i+k],dtype=np.int32),np.array([1.]))
            h.addRow(width,highspy.kHighsInf,2,np.array([Lid,2*i+k],dtype=np.int32),np.array([1.,-1.]))
        if a.slots:
            target=float(F(d['T']));dist=[ref[i,0],ref[i,1],target-ref[i,0],target-ref[i,1]];nearest=int(np.argmin(dist));nearwall=min(dist)<.8
            for axis in range(2):
                low=ref[i,axis]<.8;high=target-ref[i,axis]<.8
                if low:h.addRow(-highspy.kHighsInf,.8,1,np.array([2*i+axis],dtype=np.int32),np.array([1.]))
                elif high:h.addRow(-highspy.kHighsInf,.8,2,np.array([Lid,2*i+axis],dtype=np.int32),np.array([1.,-1.]))
                else:
                    gap=(.8 if min(ref[i,axis],target-ref[i,axis])<1.2 else 1.2) if nearwall else (1.5 if min(dist)>=1.5 else .8)
                    h.addRow(gap,highspy.kHighsInf,1,np.array([2*i+axis],dtype=np.int32),np.array([1.]))
                    h.addRow(gap,highspy.kHighsInf,2,np.array([Lid,2*i+axis],dtype=np.int32),np.array([1.,-1.]))
                    if nearwall and gap==.8:
                        if ref[i,axis]<target/2:h.addRow(-highspy.kHighsInf,1.2,1,np.array([2*i+axis],dtype=np.int32),np.array([1.]))
                        else:h.addRow(-highspy.kHighsInf,1.2,2,np.array([Lid,2*i+axis],dtype=np.int32),np.array([1.,-1.]))
            if not nearwall:
                cap=2. if min(dist)>=1.5 else 1.5;axis=nearest%2
                if nearest<2:h.addRow(-highspy.kHighsInf,cap,1,np.array([2*i+axis],dtype=np.int32),np.array([1.]))
                else:h.addRow(-highspy.kHighsInf,cap,2,np.array([Lid,2*i+axis],dtype=np.int32),np.array([1.,-1.]))
    offset=0
    for p in pairs:
        opts=p['allowed'];h.addRow(1,highspy.kHighsInf,len(opts),np.arange(Lid+1+offset,Lid+1+offset+len(opts),dtype=np.int32),np.ones(len(opts)))
        for o in opts:
            i,j=p['pair'];owner,other=(i,j) if o<4 else (j,i);edge=o%4;normal=(us[owner] if edge<2 else vs[owner])*(-1 if edge%2 else 1)
            ids=np.array([2*other,2*other+1,2*owner,2*owner+1,Lid+1+offset],dtype=np.int32);vals=np.r_[normal,-normal,-20.]
            for s,t in itertools.product([-1,1],repeat=2):
                rhs=.5-np.dot(normal,(s*us[other]+t*vs[other])/2)-20.
                h.addRow(rhs,highspy.kHighsInf,len(ids),ids,vals)
            offset+=1
    start=time.process_time();h.run();sol=h.getSolution();out=dict(evidence='NUMERISCH',source=str(Path(a.chart).resolve()),hypothesis='gerichtete Paar-Optionsmengen aus lokaler Karte; feste Winkel; gegebenenfalls feste physische Ringslots, keine engen Lagefenster',slots=a.slots,all_pairs=a.all_pairs,common_angle=a.common_angle,status=str(h.getModelStatus()),minimum_side=h.getObjectiveValue(),cpu=time.process_time()-start,angles=[float(2*np.arctan(t)*180/np.pi) for x,y,t in ref],centers=np.array(sol.col_value[:2*n]).reshape(n,2).tolist())
    print(json.dumps(out));Path(a.chart).with_name(Path(a.chart).stem+f'_topology_{a.common_angle}'+('_slots' if a.slots else '')+('_allpairs' if a.all_pairs else '')+'.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
