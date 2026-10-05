"""NUMERISCH: vorgeschlagener geometrischer C4-Filter vor fertigen Ladungen.

Ein positives Ergebnis ist erst mit allen geometrischen Voraussetzungen und
exakten Klassenminima ein Ausschluss. Es werden keine neuen LPs gelöst.
"""
import argparse,json,pickle,os,sys,time
from pathlib import Path
from fractions import Fraction as Q
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'code'),str(S/'tools')]
import tbnb,sysbuild
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--state',required=True);ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();st=pickle.load(open(a.state,'rb'));root=json.load(open('../../D/d1-tied-g10/e2e/fam_f10c4/root.json'))['cases'][0];tbnb.init_worker(str(S/'data/reuse_sources'));system,_,_=sysbuild.build_system(tbnb.G['S'],st['cg_orbits']+st.get('new_points',[]),st['rules']);
    class SW:pass
    sw=SW();sw.S=system;sw.L=tbnb.LF;w=np.asarray(st['vertex']['w'],float);W={i:float(v) for i,v in enumerate(w) if v>0};M=float(system.cost@np.maximum(w,0));I,C,B=root
    Csmall=dict(C,k1=1020);left=dict(B,box=['6/5','31/20','0','4/5'],k1=1680);right=dict(B,box=[str(tbnb.T-Q(31,20)),str(tbnb.T-Q(6,5)),'0','4/5'],k1=1680);middle=dict(B,box=['31/20',str(tbnb.T-Q(31,20)),'0','4/5'])
    classes=[I,C,Csmall,B,left,middle,right];fcs=[tbnb.fclass(c,st['width']) for c in classes];gam=[float(v) for v in tbnb.class_mins_tied_grouped(fcs,W,1,sw=sw)];old=7*gam[0]+4*gam[1]+6*gam[3]-M;norm=7*gam[0]+4*gam[2]+6*gam[3]-M;filtered=7*gam[0]+4*gam[2]+6*min(gam[4:])-M
    out=dict(evidence='NUMERISCH; analytischer Filter nur nach vollständigem Beweis gültig',state=a.state,width=st['width'],budget=M,gamma=dict(zip(['interior','corner_full','corner_normalized','mid_full','mid_left_low','mid_middle','mid_right_low'],gam)),surplus_before=old,surplus_corner_normalization=norm,surplus_filtered=filtered,classes=classes,cpu_seconds=time.process_time()-start,whole_root_verified_exact=False)
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
