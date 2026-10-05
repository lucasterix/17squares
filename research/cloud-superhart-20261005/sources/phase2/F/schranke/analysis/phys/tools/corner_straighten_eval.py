"""NUMERISCH: vorhandene Gewichte nach exakt bewiesener Eck-Normalform."""
import os,sys,pickle,json,time,hashlib,math
from pathlib import Path
from fractions import Fraction as F
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'code'),str(S/'tools')]
import tbnb,sysbuild
from interval_lp import make_intervals
NAMES=['f10_c3_r.2.4.3_I0','f10_c3_r.1.5_PR9','f9_c4_r.0.5.3.1_PR7','f10_c3_r.0.5_I0','f10_c2_r.4.4.3_I0']

def restricted_class(c,width,lo=F(9,50)):
    assert c['name']=='corner' and list(map(F,c['box']))==[F(0),F(4,5),F(0),F(4,5)] and c['k0']==0 and c['k1']==len(tbnb.G['full'])
    ivs=make_intervals(0,lo,F(width))
    for iv in ivs:iv['tb']=iv['b'];iv['theta']=2*math.atan(float(iv['t']));iv['b']=float(iv['B'])/2;iv['rf']=float(iv['r'])
    return dict(n=c['n'],box=tbnb.fbox(c),intervals=ivs)

def main():
    proof=S/'data/corner_straighten_018.json';sha=hashlib.sha256(proof.read_bytes()).hexdigest()
    for suffix in ['python','js']:
        p=json.loads(proof.with_name(proof.stem+'_'+suffix+'_verify.json').read_text());assert p['status']=='PASS_EXACT_HIGH_CORNER_STRAIGHTENING' and p['sha256']==sha
    tbnb.init_worker(str(S/'data/tbnb_f9_c4'));rows=[]
    for i,name in enumerate(NAMES):
        start=time.process_time();path=S/'state'/(name+'.pkl');st=pickle.load(path.open('rb'));ci=next(j for j,c in enumerate(st['classes']) if c['name']=='corner');fc=restricted_class(st['classes'][ci],st['width'])
        pts=list(st['cg_orbits'])+list(st.get('new_points',[]));system,_,_=sysbuild.build_system(tbnb.G['S'],pts,st['rules'])
        class SW:pass
        sw=SW();sw.S=system;sw.L=tbnb.LF
        w=np.asarray(st['vertex']['w']);W={j:float(v) for j,v in enumerate(w) if v>0};g=tbnb.class_min_tied(fc,W,1,sw);old=float(st['vertex']['G'][st['order'].index(ci)]);gap=float(st['vertex']['M']-st['classes'][st['order'][0]]['n']);newgap=gap-st['classes'][ci]['n']*(g-old)
        row=dict(index=i,node=name,old_gap=gap,old_corner_gamma=old,new_corner_gamma=g,predicted_gap=newgap,gain=gap-newgap,intervals=len(fc['intervals']),cpu=time.process_time()-start,source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),evidence='NUMERISCH',whole_test_node_closed=False)
        rows.append(row);print(json.dumps(row),flush=True)
    (S/'data/corner_straighten_fixed_weights.json').write_text(json.dumps(dict(type='corner_straightening_fixed_weight_pilot_v1',proof_sha256=sha,rows=rows),indent=2))
if __name__=='__main__':main()
