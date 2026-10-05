"""NUMERISCH: welche Slots kann ein neu gefundener Gruppenzeuge freigeben?"""
import os,sys,pickle,json,time,argparse
from pathlib import Path
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import tbnb,sysbuild
from kopt import OrbitSystem
from tied_lp import TiedCappedLP
def main():
    p=argparse.ArgumentParser();p.add_argument('optimized');p.add_argument('--tag',required=True);a=p.parse_args();start=time.process_time();o=pickle.load(open(a.optimized,'rb'));st=pickle.load(open(o['source'],'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])));base,_,_=sysbuild.build_system(tbnb.G['S'],st['cg_orbits']+st.get('new_points',[]),st['rules']);nz=np.flatnonzero(o['vertex']['w']>0);parents=[int(o['active'][i]) for i in nz];sysm=OrbitSystem(base.xy,[base.orbits[i] for i in parents]);fcs=[tbnb.fclass(c,st['width']) for c in st['classes']];lp=TiedCappedLP(sysm,tbnb.LF,fcs);w=o['vertex']['w'][nz];W={i:float(x) for i,x in enumerate(w)};g=[]
    for ci,cl in enumerate(fcs):
        g.append(float(lp._class_min(cl,W,1)));print('CLASS '+json.dumps(dict(name=st['classes'][ci]['name'],minimum=g[-1],cpu=time.process_time()-start)),flush=True)
    cost=float(sysm.cost@w);report=json.load(open(Path('data',Path(a.optimized).stem+'.json')));local=report.get('optimized',report)['minima'];bylabel={l:local[i] for i,l in enumerate(o['order'])};profile=sum(c['n']*v for c,v in zip(st['classes'],g));base_surplus=sum(bylabel.values())-cost
    loss=[dict(label=r['label'],class_index=r['source_class'],local=bylabel[r['label']],global_minimum=g[r['source_class']],loss=bylabel[r['label']]-g[r['source_class']],whole_class_can_replace_slot=bylabel[r['label']]-g[r['source_class']]<base_surplus-cost*1e-5) for r in o['source_slots']]
    out=dict(evidence='NUMERISCH',cost=cost,global_class_minima=g,global_surplus=profile-cost,group_surplus=base_surplus,slot_losses=loss,cpu=time.process_time()-start,whole_test_node_closed=False);Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2));print('RESULT '+json.dumps(out),flush=True)
if __name__=='__main__':main()
