"""Überträgt nur globale Ladungsorbits eines Profils auf ganze Quellklassen.
Die verengten Profilminima und die Profil-Zählung werden nicht übertragen.
"""
import argparse,pickle,json,os,sys,time
from pathlib import Path
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'code'),str(S/'tools')]
import tbnb,sysbuild

def main():
    p=argparse.ArgumentParser();p.add_argument('profile');p.add_argument('--source',default='state/f10_c3_r.2.4.3_I0.pkl');p.add_argument('--tag',required=True);a=p.parse_args();start=time.process_time();original=pickle.load(open(a.source,'rb'));seed=pickle.load(open(a.profile,'rb'));bridge=pickle.loads(pickle.dumps(original))
    for key in ['cg_orbits','new_points','rules','nbase']:bridge[key]=seed[key]
    bridge['vertex']=seed['vertex'];tbnb.init_worker(str(S/'data'/('tbnb_'+bridge['meta']['fam'])));system,_,_=sysbuild.build_system(tbnb.G['S'],bridge['cg_orbits']+bridge.get('new_points',[]),bridge['rules']);w=np.asarray(seed['vertex']['w']);assert len(system.orbits)==len(w);cost=float(system.cost@w)
    source='state/'+a.tag+'_source.pkl';optfile='state/'+a.tag+'_weights.pkl';pickle.dump(bridge,open(source,'wb'));pickle.dump(dict(source=source,active=np.arange(len(w)),vertex=dict(w=w),source_profile=a.profile),open(optfile,'wb'));out=dict(type='whole_source_class_weight_priming_v1',evidence='NUMERISCH',weights_state=optfile,original_class_minima=[None]*len(original['classes']),cost=cost,profile_source=a.profile,source_parent=a.source,profile_minima_transferred=False,profile_counts_transferred=False,cpu=time.process_time()-start,whole_test_node_closed=False);path=Path('data',a.tag+'_priming.json');path.write_text(json.dumps(out,indent=2));print(json.dumps(out))

if __name__=='__main__':main()
