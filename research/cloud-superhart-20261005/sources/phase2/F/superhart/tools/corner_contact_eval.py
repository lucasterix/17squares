"""NUMERISCH: alte Gewichte auf der bewiesenen Kontakt-Normalform."""
import os,sys,pickle,json,time,hashlib
from pathlib import Path
from fractions import Fraction as F
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'code'),str(S/'tools')]
from corner_straighten_eval import NAMES,restricted_class
import tbnb,sysbuild
from interval_class_lp import IntervalClassLP

def h(t):return (1-t*t+2*t)/(2*(1+t*t))
def contact_boxes(iv,box):
    a,b=F(iv['a']),F(iv['tb']);l,u=float(h(a)),float(h(b));return [(max(box[0],l),min(box[1],u),box[2],box[3]),(box[0],box[1],max(box[2],l),min(box[3],u))]

def main():
    proof=S/'data/corner_contact_constants.json';sha=hashlib.sha256(proof.read_bytes()).hexdigest()
    for kind in ['python','js']:
        v=json.loads(proof.with_name(proof.stem+'_'+kind+'_verify.json').read_text());assert v['status']=='PASS_EXACT_CORNER_CONTACT_CONSTANTS' and v['sha256']==sha
    tbnb.init_worker(str(S/'data/tbnb_f9_c4'));out=[]
    for i,name in enumerate(NAMES):
        start=time.process_time();st=pickle.load(open(S/'state'/(name+'.pkl'),'rb'));ci=next(j for j,c in enumerate(st['classes']) if c['name']=='corner');fc=restricted_class(st['classes'][ci],st['width'])
        system,_,_=sysbuild.build_system(tbnb.G['S'],list(st['cg_orbits'])+list(st.get('new_points',[])),st['rules'])
        class SW:pass
        sw=SW();sw.S=system;sw.L=tbnb.LF;W={j:float(v) for j,v in enumerate(st['vertex']['w']) if v>0};g=float('inf');point=None
        for iv in fc['intervals']:
            for bx in contact_boxes(iv,fc['box']):
                for v,p in IntervalClassLP.sweep_iv(sw,iv,bx,W,1e300,1):
                    if v<g:g=v;point=p
        old=float(st['vertex']['G'][st['order'].index(ci)]);gap=float(st['vertex']['M']-st['classes'][st['order'][0]]['n']);newgap=gap-st['classes'][ci]['n']*(g-old)
        row=dict(index=i,node=name,old_gap=gap,old_corner_gamma=old,new_corner_gamma=g,predicted_gap=newgap,gain=gap-newgap,minimum_pose=point,cpu=time.process_time()-start,evidence='NUMERISCH',whole_test_node_closed=False);out.append(row);print(json.dumps(row),flush=True)
    (S/'data/corner_contact_fixed_weights.json').write_text(json.dumps(dict(type='corner_contact_fixed_weight_pilot_v1',proof_sha256=sha,rows=out),indent=2))
if __name__=='__main__':main()
