"""NUMERISCH: Kostenminimierung eines bereits schließenden Posezeugen.

Die primäre Schranke wird als Zeile fixiert. Jeder neue Gewichtsvektor wird
auf sämtlichen Winkelintervallen / Stücken erneut separiert und geprüft.
"""
import os,sys,json,pickle,time,argparse
from pathlib import Path
import numpy as np
import highspy
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import tbnb,sysbuild
from kopt import OrbitSystem
from tied_lp import TiedCappedLP

def main():
    p=argparse.ArgumentParser();p.add_argument('state');p.add_argument('--tag',required=True);p.add_argument('--primary',type=float,default=.8);p.add_argument('--budget',type=float,default=300);p.add_argument('--maxit',type=int,default=30);a=p.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));original=pickle.load(open(st['source'],'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+original['meta']['fam'])));base,_,_=sysbuild.build_system(tbnb.G['S'],original['cg_orbits']+original.get('new_points',[]),original['rules']);system=OrbitSystem(base.xy,[base.orbits[int(i)] for i in st['active']]);classes=st['classes'];lp=TiedCappedLP(system,tbnb.LF,classes,cap=1000,wmax=16)
    for cl in classes:cl['boxes']=cl['piece_boxes']
    lp.add_rows(st['placements']);K=lp.K;C=lp.C;ids=np.arange(K+C,dtype=np.int32);primary=np.r_[system.cost,[0]+[-cl['n'] for cl in classes[1:]]];nz=np.flatnonzero(primary);lp.h.addRow(-highspy.kHighsInf,a.primary,len(nz),nz.astype(np.int32),primary[nz]);lp.h.changeColsCost(K+C,ids,np.r_[system.cost,np.zeros(C)]);history=[];closed=False
    for iteration in range(a.maxit):
        if time.process_time()-start>a.budget:break
        lp.h.setOptionValue('time_limit',lp.h.getRunTime()+60);lp.h.run();status=lp.h.getModelStatus()
        if status!=highspy.HighsModelStatus.kOptimal:break
        sol=lp.h.getSolution();z=np.array(sol.col_value);w=np.maximum(z[:K],0);w[w<1e-8]=0;G=z[K:];W={i:float(x) for i,x in enumerate(w) if x>0};cost=float(system.cost@w);minima=[];batch=[];cache={}
        for ci,cl in enumerate(classes):
            gmin=float('inf')
            for box in cl['boxes']:
                for iv in cl['ivs']:
                    key=(tuple(box),iv['t'],iv['B'],iv['r'])
                    if key not in cache:cache[key]=lp.sweep(iv,box,False,W,1e300,1)
                    for val,q in cache[key]:
                        gmin=min(gmin,val)
                        if val<G[ci]-1e-7:batch.append((float(G[ci]-val),ci,q,iv['b']))
            minima.append(gmin)
        surplus=sum(cl['n']*g for cl,g in zip(classes,minima))-cost
        row=dict(iteration=iteration,status=lp.h.modelStatusToString(status),cost=cost,primary_sampled=float(primary@z),surplus=surplus,nonzero_weights=len(W),violations=len(batch),rows=lp.h.getNumRow(),cpu=time.process_time()-start);history.append(row);print('ITER '+json.dumps(row),flush=True)
        if surplus>cost*1e-5:closed=True;break
        if not batch:break
        batch.sort(reverse=True,key=lambda t:t[0]);lp.add_rows([(ci,q,b) for _,ci,q,b in batch[:2000]])
    out=dict(evidence='NUMERISCH',source=a.state,closed_group_full_float=closed,history=history,cpu=time.process_time()-start,whole_test_node_closed=False)
    if history:
        out.update(minima=minima,cost=cost,surplus=surplus);state=dict(st,classes=classes,placements=lp.placements,vertex=dict(w=w,G=G,mu=np.abs(np.array(sol.row_dual))[1:],M=float(primary@z)));pickle.dump(state,open(Path('state',a.tag+'.pkl'),'wb'))
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
