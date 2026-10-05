"""NUMERISCH: Umfang des vollständigen Ladungssublevels messen."""
import os,sys,json,pickle,argparse,time
from pathlib import Path
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np,tbnb,sysbuild
from charge_sublevel import enumerate_interval

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--index',type=int,required=True);ap.add_argument('--stride',type=int,default=32);ap.add_argument('--limit',type=int,default=250000);ap.add_argument('--save-cells',action='store_true');a=ap.parse_args();start=time.process_time()
    st=pickle.load(open(a.state,'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])));system,_,_=sysbuild.build_system(tbnb.G['S'],list(st['cg_orbits'])+list(st.get('new_points',[])),st['rules']);W={i:float(w) for i,w in enumerate(st['vertex']['w']) if w>0};cost=float(system.cost@st['vertex']['w']);G=st['vertex']['G'];gap=cost-sum(st['classes'][ci]['n']*G[j] for j,ci in enumerate(st['order']));out=[];allcells=[];overflow=False
    for j,ci in enumerate(st['order']):
        cl=st['classes'][ci];fc=tbnb.fclass(cl,st['width']);count=0;area=0.;stats=[]
        for k in range(0,len(fc['intervals']),a.stride):
            iv=fc['intervals'][k];cells,ov=enumerate_interval(system,W,float(tbnb.T),iv,fc['box'],float(G[j]+gap+.0001),a.limit);overflow|=ov;count+=len(cells);area+=float(np.sum((cells[:,1]-cells[:,0])*(cells[:,3]-cells[:,2])));stats.append([k,len(cells),ov])
            if a.save_cells:allcells.append(dict(class_index=ci,interval_index=cl['k0']+k,a=str(iv['a']),b=str(iv['tb']),core_t=str(iv['t']),cells=cells.tolist()))
        r=dict(name=cl['name'],n=cl['n'],threshold=float(G[j]+gap+.0001),sampled_intervals=len(stats),arrangement_rectangles=count,summed_area_over_sampled_angles=area,intervals=stats);out.append(r);print(json.dumps(r),flush=True)
    tag=f'charge_sublevel_{a.index}_s{a.stride}';report=dict(type='charge_sublevel_numerical_extent_v1',evidence='NUMERISCH',source=a.state,index=a.index,stride=a.stride,full_angle_chain=a.stride==1,export_overflow=overflow,threshold_uses_float_gamma=True,budget=cost,gap=gap,classes=out,cpu=time.process_time()-start,whole_test_node_closed=False,verified_exact=False);(S/'data'/(tag+'.json')).write_text(json.dumps(report,indent=2))
    if a.save_cells:pickle.dump(allcells,open(S/'state'/(tag+'_cells.pkl'),'wb'))
    print('RESULT '+json.dumps(report),flush=True)
if __name__=='__main__':main()
