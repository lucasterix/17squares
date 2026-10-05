"""Rationale Gewichte und unabhängige Stückminima für eine Posegruppe."""
import argparse,os,sys,json,pickle,hashlib,subprocess
from pathlib import Path
from fractions import Fraction as F
import numpy as np
S=Path(os.environ['S']);sys.path[:0]=[str(S/'tools'),str(S/'code')]
from class_pose_cover import outer_bounds,T,intersections
from interval_lp import make_intervals
from exact_class_verify import native_interval,LNAT

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def positive_pieces(bounds):
    (x0,x1),(y0,y1),(a,b)=bounds;out=[]
    if b>0:out.append(([x0,x1,y0,y1],max(a,F(0)),b))
    if a<0:out.append(([T-x1,T-x0,y0,y1],max(-b,F(0)),-a))
    assert out,'degenerate zero-angle slot unsupported'
    return out

def band_pieces(parent,options,N,angles):
    out=[]
    for ab in sorted({p[1] for p in options}):
        sub=[p for p in options if p[1]==ab]
        raw=[[T*min(p[2] for p in sub)/N,T*(max(p[2] for p in sub)+1)/N],[T*min(p[3] for p in sub)/N,T*(max(p[3] for p in sub)+1)/N],list(map(F,angles[ab]))]
        _,outer=intersections(parent,raw);assert outer is not None
        out.extend(positive_pieces(outer))
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('state');p.add_argument('class_cover');p.add_argument('guide');p.add_argument('--tag',required=True);p.add_argument('--free-labels',default='');p.add_argument('--band-coupled',action='store_true');a=p.parse_args()
    free=[] if not a.free_labels else list(map(int,a.free_labels.split(',')));assert len(set(free))==len(free) and all(0<=i<17 for i in free) and len(free)<17
    opt=pickle.load(open(a.state,'rb'));parent=pickle.load(open(opt['source'],'rb'));full=np.zeros(len(parent['vertex']['w']));full[opt['active']]=opt['vertex']['w'];parent['vertex']['w']=full
    scratch=Path('state',a.tag+'_orbit_export.pkl');pickle.dump(parent,open(scratch,'wb'));wc=Path('certs',a.tag+'_weights.json')
    subprocess.run([sys.executable,'tools/export_rules.py',str(scratch),str(wc)],check=True,cwd=S)
    cert=json.load(open(wc));cover=json.load(open(a.class_cover));guide=json.load(open(a.guide));bounds=outer_bounds(cover);pieces=[];slots=[];A=LNAT/T;seenpieces={}
    grid=json.load(open('data/charge_grid_0_exact_full.json'))
    for label in range(17):
        ids=[]
        ci=guide['selected_assignment'][label][0]
        pose=guide['selected_assignment'][label];options=guide['slot_choices'][label] if a.band_coupled else (guide['choices'] if guide.get('changed_label')==label else [pose])
        derived=(band_pieces(cover['classes'][ci],options,grid['grid'],grid['angle_bounds']) if a.band_coupled else positive_pieces(bounds[3*label:3*label+3])) if label not in free else [(list(map(F,cover['classes'][ci]['box'])),F(0),F(20711,50000))]
        for box,lo,hi in derived:
            key=tuple(box)+(lo,hi)
            if key in seenpieces:ids.append(seenpieces[key]);continue
            entries=[]
            for iv in make_intervals(lo,hi,F(parent['width'])):
                t,B,_=native_interval(iv['a'],iv['b'],A);entries.append(list(map(str,[iv['a'],iv['b'],t,B])))
            seenpieces[key]=len(pieces);ids.append(len(pieces));pieces.append(dict(name=f'slot{label}.piece{len(ids)-1}',box=list(map(str,box)),chain_start=str(lo),chain_end=str(hi),entries=entries,coverage='vom äußeren Posegruppenprüfer rational hergeleitet; keine freie Prämisse'))
        tile=[[F(x) for x in ax] for ax in cover['slots'][label]['tile_bounds']];diam=(tile[0][1]-tile[0][0])**2+(tile[1][1]-tile[1][0])**2
        slots.append(dict(label=label,class_=pose[0],pose_options=options if label not in free else [],centre_diameter_squared=str(diam),piece_class_indices=ids));slots[-1]['class']=slots[-1].pop('class_')
    cert.update(description='Minima-Audit alternativer Stücke einer räumlich gebundenen Posegruppe',classes=pieces,profile=[0]*len(pieces),normalized_target=str(T));wc.write_text(json.dumps(cert))
    d=dict(type='charge_pose_pattern_exclusion_v1' if free else 'charge_pose_group_exclusion_v1',T=str(T),grid=grid['grid'],angle_bounds=grid['angle_bounds'],classes=cover['classes'],slots=slots,slot_count=17,cut_upper=16-len(free),class_cover=a.class_cover,class_cover_sha256=sha(a.class_cover),weight_certificate=str(wc),weight_certificate_sha256=sha(wc),whole_test_node_closed=False)
    if free:d.update(free_labels=free,fixed_slot_count=17-len(free))
    if a.band_coupled:
        assert free;d['type']='charge_pose_band_pattern_exclusion_v1'
    dest=Path('data',a.tag+'.json');dest.write_text(json.dumps(d,indent=2));print(json.dumps(dict(group=str(dest),weights=str(wc),pieces=len(pieces),listed_poses=sum(len(s['pose_options']) for s in slots))))
if __name__=='__main__':main()
