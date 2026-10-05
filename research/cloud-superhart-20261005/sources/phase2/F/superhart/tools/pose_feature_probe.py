"""NUMERISCH: bepreist die neue kontinuierliche Pose-Ladung gegen eine Quelle."""
import argparse,json,os,pickle,sys,time
from pathlib import Path
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'code'),str(S/'tools')]
import tbnb
from pose_feature import PoseFeature

def main():
    ap=argparse.ArgumentParser();ap.add_argument('state');ap.add_argument('capacity');ap.add_argument('--guide');ap.add_argument('--index',type=int,default=2);ap.add_argument('--tag');a=ap.parse_args();start=time.process_time();d=pickle.load(open(a.state,'rb'));tbnb.init_worker(str(S/'data'/('tbnb_'+d['meta']['fam'])));fc=tbnb.fclass(d['classes'][d['order'][0]],d['width']);feature=PoseFeature(a.capacity,fc['intervals'],a.guide);score=0.;mass=0.;hist={}
    for mu,(ci,p,b) in zip(d['vertex']['mu'],d['placements']):
        if mu<=1e-8:continue
        v=feature.value(p);score+=float(mu)*v;mass+=float(mu);hist[v]=hist.get(v,0.)+float(mu)
    threshold=feature.capacity*(1+float(d['vertex'].get('lam',0)))
    out=dict(evidence='NUMERISCH',capacity_sha256=feature.sha,source=a.state,column_budget=8*feature.capacity,dual_column_mass=score,mass_per_image=score/8,source_dual_threshold_per_image=threshold,pricing_excess=score/8-threshold,histogram=hist,active_intervals=len(feature.cache),rectangles=sum(sum(len(a) for a in family) for family in feature.cache.values()),cpu=time.process_time()-start,whole_test_node_closed=False)
    tag=a.tag or (f'pose_feature_probe_{a.index}'+('_guided' if a.guide else ''))
    assert all(c.isalnum() or c in '_-' for c in tag)
    (Path('data')/(tag+'.json')).write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':main()
