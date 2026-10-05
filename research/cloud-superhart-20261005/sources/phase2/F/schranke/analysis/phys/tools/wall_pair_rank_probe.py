"""NUMERISCH: neigungsabhängige Rangdomänen der zwei Mid-Quadrate einer Wand."""
import argparse,json,os,pickle,sys,time,copy
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np
import tbnb,sysbuild
from kopt import OrbitSystem
from physical_frame_lp import PhysicalLP

def qlower(iv):
    lo,hi=F(iv['a']),min(F(iv['tb']),F(20711,50000));assert 0<=lo<=hi<1
    a=b=F(5)
    # Aufsteigende Koeffizienten: 5-3t+20t^2-13t^3+5t^4.
    a=b=F(5)
    for coeff in [-13,20,-3,5]:
        values=[a*lo,a*hi,b*lo,b*hi];a,b=min(values)+coeff,max(values)+coeff
    return max(F(12,25),a/(10*(1-lo**4)))

class RankPhysicalLP(PhysicalLP):
    def sweep(self,iv,box,mirror,W,thr,K=3):
        if len(box)>6:
            rank,axis=box[6:8];dynamic=list(box);q=float(qlower(iv)+F(12,25))
            if rank==0:dynamic[2*axis+1]-=q
            else:dynamic[2*axis]+=q
            box=tuple(dynamic)
        return super().sweep(iv,box,mirror,W,thr,K)

def rank_classes(source):
    result=[];sourceclasses=[]
    for cl,sc in zip(source['classes'],source['sourceclasses']):
        ispair=cl['name'].startswith('mid') and cl['n']==2
        for rank in ([0,1] if ispair else [-1]):
            c=copy.deepcopy(cl);s=copy.deepcopy(sc);j=len(result)
            if ispair:
                wall=int(cl['name'][3:]);axis=wall%2;c['name']+='.'+['lo','hi'][rank];c['n']=1;s['name']=c['name'];s['n']=1;s['wall_pair_rank']=rank;s['tangent_axis']=axis
                c['boxes']=[tuple(b[:5])+(j,rank,axis) for b in cl['boxes']]
            else:c['boxes']=[tuple(b[:5])+(j,) for b in cl['boxes']]
            result.append(c);sourceclasses.append(s)
    return result,sourceclasses

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));original=pickle.load(open(st['source'],'rb'));assert sum(c['n'] for c in original['classes'] if c['name']=='corner')==4;tbnb.init_worker(str(S/'data'/('tbnb_'+original['meta']['fam'])));base,_,_=sysbuild.build_system(tbnb.G['S'],list(original['cg_orbits'])+list(original.get('new_points',[])),original['rules']);orbits=[]
    for oi,j in st['parents']:
        ob=base.orbits[oi];orbits.append(ob if j==-1 else dict(ob,images=[ob['images'][j]]))
    system=OrbitSystem(base.xy,orbits);xy=base.xy.copy();xy[:,0]=tbnb.LF-xy[:,0];mirrored=OrbitSystem(xy,orbits);classes,sc=rank_classes(st);lp=RankPhysicalLP(system,mirrored,tbnb.LF,classes,sc[0]['ivs']);w=st['vertex']['w'];W={i:float(x) for i,x in enumerate(w) if x>0};cost=float(system.cost@w);gamma=[]
    for cl in classes:
        g=float(lp._class_min(cl,W,1));gamma.append(g);print('CLASS '+json.dumps(dict(name=cl['name'],n=cl['n'],minimum=g,cpu=time.process_time()-start)),flush=True)
    surplus=sum(cl['n']*g for cl,g in zip(classes,gamma))-cost;out=dict(type='angle_wall_pair_rank_fixed_weight_probe_v1',evidence='NUMERISCH',source=a.state,cost=cost,old_true_surplus=st.get('priced_report',{}).get('true_surplus'),new_true_surplus=surplus,classes=[dict(name=cl['name'],n=cl['n'],minimum=g) for cl,g in zip(classes,gamma)],physical_case_numerically_excluded=bool(surplus>cost*1e-5),cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out))
if __name__=='__main__':main()
