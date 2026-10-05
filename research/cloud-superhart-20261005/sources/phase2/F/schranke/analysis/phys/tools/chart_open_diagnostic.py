"""Exakter Quellreplay; anschließend NUMERISCHE Diagnose offener lokaler Boxen."""
import argparse,json,os,sys,time
from pathlib import Path
from fractions import Fraction as F
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import numpy as np
from poly_core import local_jets
from poly_chart import search_weights,primal_point
from verify_poly_chart import verify
import geomlib as gl

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--tag',required=True);ap.add_argument('--samples',type=int,default=16);a=ap.parse_args();start=time.process_time();tasks=[];v=verify(a.source,on_open=lambda name,rows,used,c,r,pairs:tasks.append((name,list(rows),set(used),list(c),list(r),pairs)));tasks.sort(key=lambda z:-z[0].count('.'));out=[]
    for name,rows,used,c,r,pairs in tasks[:a.samples]:
        local=local_jets(rows,c,r);frozen=list(r)
        for i in range(2,len(r),3):frozen[i]=F(0)
        w,mt=search_weights(local,frozen);p=primal_point(local,frozen);z=np.array(list(map(float,c)))+p;Q=np.c_[z.reshape(-1,3)[:,:2],2*np.arctan(z.reshape(-1,3)[:,2])];viol=[]
        for i in range(len(Q)):
            for j in range(i+1,len(Q)):
                margin=float(gl.penetration(Q[i:i+1],Q[j:j+1],half=.5)[0])
                if margin>1e-8:viol.append(dict(pair=[i,j],penetration=margin,selected=(i,j) in pairs,used=(i,j) in used))
        viol.sort(key=lambda x:-x['penetration']);info=dict(path=name,depth=name.count('.'),frozen_farkas=mt,pose=Q.tolist(),overlaps=viol,maximum_half_angle_radius=max(map(float,r[2::3])),maximum_position_radius=max(map(float,[x for i,x in enumerate(r) if i%3!=2])),is_actual_packing=False);out.append(info);print('OPEN '+json.dumps({k:v for k,v in info.items() if k not in ['pose']}),flush=True)
    report=dict(type='open_chart_diagnostic_v1',evidence='NUMERISCH: Diagnose; Quelle separat exakt geprüft',source=a.source,source_replay=v,open_boxes=len(tasks),diagnosed=out,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(report,indent=2));print('RESULT '+json.dumps({k:v for k,v in report.items() if k!='diagnosed'}),flush=True)
if __name__=='__main__':main()
