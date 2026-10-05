"""Rationale notwendige Winkelkappen aus vorhandenen Lageboxen.

Kein Ausschluss: Verwendet ausschließlich wall_angle_restriction_v1.
Die kleinste Gitterkappe mit strikt positivem Wandpolynom wird gesucht.
"""
import argparse,json
from fractions import Fraction as Q
from pathlib import Path
from wall_angle_restriction import T,construct,sha,verify
from monotone_wall_push import boxes

def main():
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('--tag',required=True);a=ap.parse_args()
    src=json.loads(Path(a.input).read_text())
    if src['type']=='tilt_core_box_propagation_v1':
        assert not src['chart_closed'] and src['remaining_boxes'] is not None
        b=[[[Q(v) for v in ax] for ax in row] for row in src['remaining_boxes']]
        inner=dict(type='geometric_local_poly_input_v1',labels=src['labels'],
                   center=[str(sum(ax)/2) for row in b for ax in row],
                   radii=[str((ax[1]-ax[0])/2) for row in b for ax in row],
                   source=dict(core_box=a.input,sha256=sha(a.input)))
        inp=Path('data',a.tag+'_source_input.json');inp.write_text(json.dumps(inner,indent=2)+'\n')
    else:inp=Path(a.input);inner=src;b=boxes(src)
    restrictions=[]
    for i,row in enumerate(b):
        H=min(row[0][1],T-row[0][0],row[1][1],T-row[1][0])
        p=lambda t:1-2*H+2*t-(1+2*H)*t*t
        if p(Q(1,2))<=0:continue
        for k in range(1,3000):
            e=Q(k,6000)
            if p(e)>0:
                lo,hi=row[2]
                if max(lo,-e)<=min(hi,e) and (lo < -e or hi>e):restrictions.append([i,str(e)])
                break
    assert restrictions,'Keine nichtleeren Winkelkappen'
    proof=construct(inner,restrictions)
    out=dict(type='wall_angle_restriction_v1',T=str(T),input=str(inp),input_sha256=sha(inp),
             labels=inner['labels'],center=inner['center'],radii=inner['radii'],restrictions=restrictions,proof=proof)
    path=Path('data',a.tag+'.json');path.write_text(json.dumps(out,indent=2)+'\n')
    rem=dict(type='geometric_local_poly_input_v1',labels=inner['labels'],center=proof['inner_center'],radii=proof['inner_radii'],
             source=dict(wall_angle_restriction=str(path),sha256=sha(path)))
    Path('data',a.tag+'_inner_input.json').write_text(json.dumps(rem,indent=2)+'\n')
    print(json.dumps(dict(certificate=str(path),restriction_count=len(restrictions),restrictions=restrictions,verification=verify(path))))

if __name__=='__main__':main()
