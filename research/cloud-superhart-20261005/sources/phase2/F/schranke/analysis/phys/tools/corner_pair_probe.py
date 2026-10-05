"""NUMERISCH: zwei zentral liegende Wandquadrate mit günstigster Kernladung.

Nur eine endliche Kandidatensuche. Ein positiver Paargewinn ist kein unterer Beweis.
"""
import os,sys,pickle,json,time,math
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'code'),str(S/'tools')]
import numpy as np
from corner_angle_eval import table

def main():
    start=time.process_time();st=pickle.load(open(sys.argv[1],'rb'));bands=table()
    import tbnb,sysbuild
    from interval_class_lp import IntervalClassLP
    tbnb.init_worker(str(S/'data'/'tbnb_f9_c4'));pts=list(st['cg_orbits'])+list(st.get('new_points',[]));system,_,_=sysbuild.build_system(tbnb.G['S'],pts,st['rules'])
    class SW:pass
    sw=SW();sw.S=system;sw.L=tbnb.LF
    w=np.asarray(st['vertex']['w']);W={i:float(v) for i,v in enumerate(w) if v>0};c=next(c for c in st['classes'] if c['name'].startswith('mid'));fc=tbnb.fclass(c,st['width']);T=F('4675530093604551/1000000000000000');candidates=[]
    for j,iv in enumerate(fc['intervals']):
        a,b=F(iv['a']),F(iv['tb']);cuts=sorted({a,b}|{v[k] for v in bands for k in ['lo','hi'] if a<v[k]<b});r=min(max(v['radius'] for v in bands if v['lo']<=lo and hi<=v['hi']) for lo,hi in zip(cuts,cuts[1:]));box=(float(r),float(T-r),0.,.8)
        for val,p in IntervalClassLP.sweep_iv(sw,iv,box,W,1e300,10):
            x,y,th=p;half=(abs(math.cos(th))+abs(math.sin(th)))/2;y=max(y,half+1e-9)
            if y>.8:continue
            value=float(system.row((x,y,th),iv['b'])@w)
            candidates.append([x,y,th,value,iv['b']]);candidates.append([float(T)-x,y,-th,value,iv['b']])
    arr=np.array(candidates);arr=arr[np.argsort(arr[:,3])];best=float('inf');poses=None;legal=0
    cos=np.cos(arr[:,2]);sin=np.sin(arr[:,2])
    for k in range(len(arr)):
        if arr[k,3]+arr[0,3]>=best:break
        ids=np.where(arr[k+1:,3]+arr[k,3]<best-1e-10)[0]+k+1
        if not len(ids):continue
        dx=arr[ids,0]-arr[k,0];dy=arr[ids,1]-arr[k,1];delta=arr[ids,2]-arr[k,2];H=(1+np.abs(np.cos(delta))+np.abs(np.sin(delta)))/2
        projection=np.maximum.reduce([np.abs(cos[k]*dx+sin[k]*dy),np.abs(-sin[k]*dx+cos[k]*dy),np.abs(cos[ids]*dx+sin[ids]*dy),np.abs(-sin[ids]*dx+cos[ids]*dy)])
        okay=ids[projection>=H+1e-9];legal+=len(okay)
        if len(okay):j=okay[0];best=arr[k,3]+arr[j,3];poses=[arr[k].tolist(),arr[j].tolist()]
    out=dict(evidence='NUMERISCH',kind='finite_pair_search_with_proved_corner_domains',candidates=len(arr),best_sample_core_charge_sum=best,poses=poses,cpu=time.process_time()-start,full_test_node_closed=False,claim='Die Kandidatensuche beweist keine Untergrenze für die Paarladung.')
    (S/'data'/'corner_pair_probe_2.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
