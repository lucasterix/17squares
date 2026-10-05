"""NUMERISCH: bestehendes Gewicht auf bewiesenen Winkel-/Eckabstandsdomänen."""
import os,sys,pickle,json,time,hashlib,argparse
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'code'),str(S/'tools')]
import numpy as np

def table():
    bands=[]
    for name in ['all']+list(map(str,range(1,8))):
        p=S/'data'/f'corner_band_{name}.json';d=json.loads(p.read_text());v=json.loads(p.with_name(p.stem+'_js_verify.json').read_text())
        assert v['status']=='PASS_EXACT_FULL_CORNER_BAND' and v['sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
        bands.append(dict(lo=F(d['lo']),hi=F(d['hi']),radius=F(d['radius']),file=str(p),sha=v['sha256']))
    return bands

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--index',type=int,default=2);ap.add_argument('--edges',action='store_true');args=ap.parse_args()
    start=time.process_time();st=pickle.load(open(args.state,'rb'));bands=table()
    import tbnb,sysbuild
    from interval_class_lp import IntervalClassLP
    tbnb.init_worker(str(S/'data'/'tbnb_f9_c4'))
    pts=list(st['cg_orbits'])+list(st.get('new_points',[]));rules=st['rules'];system,_,_=sysbuild.build_system(tbnb.G['S'],pts,rules)
    class SW:pass
    sw=SW();sw.S=system;sw.L=tbnb.LF
    W={i:float(v) for i,v in enumerate(st['vertex']['w']) if v>0}
    mids=[i for i,c in enumerate(st['classes']) if c['name'].startswith('mid')];assert len(mids)==1;ci=mids[0];c=st['classes'][ci]
    fc=tbnb.fclass(c,st['width']);box=fc['box'];T=F('4675530093604551/1000000000000000');gammas={k:float('inf') for k in ['central','left','right']};counts={};points={}
    for j,iv in enumerate(fc['intervals']):
        a,b=F(iv['a']),F(iv['tb'])
        cuts=sorted({a,b}|{v[k] for v in bands for k in ['lo','hi'] if a<v[k]<b})
        radii=[max(v['radius'] for v in bands if v['lo']<=lo and hi<=v['hi']) for lo,hi in zip(cuts,cuts[1:])];radius=min(radii);upper=max(radii)
        boxes=dict(central=(max(box[0],float(radius)),min(box[1],float(T-radius)),box[2],box[3]));counts[str(radius)]=counts.get(str(radius),0)+1
        if args.edges:boxes.update(left=(box[0],min(box[1],float(upper)),box[2],box[3]),right=(max(box[0],float(T-upper)),box[1],box[2],box[3]))
        for kind,bx in boxes.items():
            if bx[0]>bx[1]:continue
            for val,p in IntervalClassLP.sweep_iv(sw,iv,bx,W,1e300,1):
                if val<gammas[kind]:gammas[kind]=val;points[kind]=p
    gamma_old=float(st['vertex']['G'][st['order'].index(ci)]);need=st['classes'][st['order'][0]]['n']
    corners=sum(k['n'] for k in st['classes'] if k['name'].startswith('corner'));hugs=sum(k['n'] for k in st['classes'] if k['name'].startswith('hug'));cap=2*(4-corners)-hugs;cases=[]
    for left in range(min(c['n'],cap)+1):
        for right in range(min(c['n']-left,cap-left)+1):
            if (left or right) and not args.edges:continue
            delta=(c['n']-left-right)*gammas['central']+(left*gammas['left'] if left else 0)+(right*gammas['right'] if right else 0)-c['n']*gamma_old
            cases.append(dict(left=left,right=right,central=c['n']-left-right,predicted_gap=st['vertex']['M']-need-delta))
    out=dict(evidence='NUMERISCH',weight_source=str(Path(args.state).resolve()),weight_sha256=hashlib.sha256(Path(args.state).read_bytes()).hexdigest(),old_mid_gamma_lp=gamma_old,constrained_mid_gamma=gammas,gain_central=gammas['central']-gamma_old,old_gap=st['vertex']['M']-need,corner_count=corners,hug_count=hugs,edge_cap=cap,cases=cases,critical_points=points,interval_radius_counts=counts,bands=[{k:str(v) for k,v in band.items()} for band in bands],cpu=time.process_time()-start,full_test_node_closed=False)
    (S/'data'/(f'corner_angle_eval_{args.index}_'+('edges.json' if args.edges else 'central.json'))).write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
