"""NUMERISCHE vollständige Fixgewichtsprüfung der virtuellen Ankersperre."""
import os,sys,pickle,json,time,argparse
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import tbnb,sysbuild,numpy as np
from interval_class_lp import IntervalClassLP
from wall_interval_probe import qlower
T=F('4675530093604551/1000000000000000');D=F(6,5);SITE=F(999999999,10**9)
def cells(iv,box):
    q=float(qlower(F(iv['a']),F(iv['tb']),D)-F(1,10**10));r=iv['rf'];Tn=float(T);s=float(SITE)
    lo=[max(box[0],r),max(box[2],r)];hi=[min(box[1],Tn-r),min(box[3],Tn-r)]
    if any(lo[k]>=hi[k] for k in range(2)):return []
    events=[float(D),Tn-float(D),s-q,s+q,Tn-s-q,Tn-s+q];cuts=[sorted({lo[k],hi[k]}|{v for v in events if lo[k]<v<hi[k]}) for k in range(2)];out=[]
    for x0,x1 in zip(cuts[0],cuts[0][1:]):
        for y0,y1 in zip(cuts[1],cuts[1][1:]):
            x,y=(x0+x1)/2,(y0+y1)/2
            forbidden=any(depth<=float(D) and any(abs(tangent-v)<q for v in [s,Tn-s]) for depth,tangent in [(y,x),(Tn-x,y),(Tn-y,Tn-x),(x,Tn-y)])
            if not forbidden:out.append((x0,x1,y0,y1))
    return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('--index',type=int,required=True);a=ap.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));anchors=sum(c['n'] for c in st['classes'] if c['name'].startswith(('corner','hug')));assert anchors==4;tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])));system,_,_=sysbuild.build_system(tbnb.G['S'],list(st['cg_orbits'])+list(st.get('new_points',[])),st['rules']);W={i:float(v) for i,v in enumerate(st['vertex']['w']) if v>0}
    class Sweep:pass
    sw=Sweep();sw.S=system;sw.L=float(T);records=[];total=0.
    for j,ci in enumerate(st['order']):
        c=st['classes'][ci];fc=tbnb.fclass(c,st['width']);minimum=float('inf');pieces=0
        for iv in fc['intervals']:
            boxes=[fc['box']] if c['name'].startswith(('corner','hug')) else cells(iv,fc['box'])
            pieces+=len(boxes)
            for box in boxes:
                for value,p in IntervalClassLP.sweep_iv(sw,iv,box,W,1e300,1):minimum=min(minimum,value)
        old=float(st['vertex']['G'][j]);total+=c['n']*minimum;records.append(dict(name=c['name'],n=c['n'],old_gamma=old,new_gamma=minimum,weighted_gain=c['n']*(minimum-old),pieces=pieces));print(json.dumps(records[-1]),flush=True)
    cost=float(system.cost@st['vertex']['w']);out=dict(evidence='NUMERISCH',source=a.state,index=a.index,old_gap=float(st['vertex']['M']-st['meta']['need']),sum_n_gamma=total,budget=cost,true_surplus=total-cost,relative_surplus=(total-cost)/cost,classes=records,cpu=time.process_time()-start,whole_test_node_numerically_closed=bool(total>cost*(1+1e-5)),verified_exact=False);Path('data',f'virtual_anchor_probe_{a.index}.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
