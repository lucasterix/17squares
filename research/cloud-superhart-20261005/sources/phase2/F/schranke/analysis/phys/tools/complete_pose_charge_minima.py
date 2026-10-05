"""NUMERISCH: fehlende ursprüngliche Klassenminima einer Posebepreisung."""
import argparse,hashlib,json,os,pickle,sys,time
from pathlib import Path
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
import tbnb,sysbuild
from kopt import OrbitSystem
from tied_lp import TiedCappedLP

def main():
    ap=argparse.ArgumentParser();ap.add_argument('source');ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time()
    out=json.load(open(a.source));opt=pickle.load(open(out['weights_state'],'rb'));st=pickle.load(open(opt['source'],'rb'))
    tbnb.init_worker(str(S/'data'/('tbnb_'+st['meta']['fam'])))
    base,_,_=sysbuild.build_system(tbnb.G['S'],st['cg_orbits']+st.get('new_points',[]),st['rules'])
    nz=np.flatnonzero(opt['vertex']['w']>0);system=OrbitSystem(base.xy,[base.orbits[int(opt['active'][i])] for i in nz])
    w=opt['vertex']['w'][nz];W={i:float(v) for i,v in enumerate(w)}
    classes=[tbnb.fclass(c,st['width']) for c in st['classes']];lp=TiedCappedLP(system,tbnb.LF,classes)
    gamma=list(out['original_class_minima']);assert len(gamma)==len(classes)
    for ci,cl in enumerate(classes):
        if gamma[ci] is None:
            gamma[ci]=float(lp._class_min(cl,W,1))
            print('CLASS '+json.dumps(dict(class_index=ci,name=st['classes'][ci]['name'],minimum=gamma[ci],cpu=time.process_time()-start)),flush=True)
    cost=float(system.cost@w);assert abs(cost-out['cost'])<1e-7
    out.update(original_class_minima=gamma,original_class_profile=[c['n'] for c in st['classes']],
      original_classes=st['classes'],global_patch_budget=cost-sum(c['n']*g for c,g in zip(st['classes'],gamma)),
      completed_gamma_cpu=time.process_time()-start,
      pricing_source=a.source,pricing_source_sha256=hashlib.sha256(Path(a.source).read_bytes()).hexdigest())
    Path('data',a.tag+'.json').write_text(json.dumps(out,indent=2))
    print('RESULT '+json.dumps({k:out[k] for k in ['original_class_minima','global_patch_budget','completed_gamma_cpu']}),flush=True)

if __name__=='__main__':main()
