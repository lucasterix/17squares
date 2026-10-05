"""NUMERISCHE Vergrößerung eines gültigen Posegebiets; danach exakter Replay."""
import argparse,json,time,math
from pathlib import Path
from fractions import Fraction as F
from pose_cell_cover import universal_overlap

def main():
    ap=argparse.ArgumentParser();ap.add_argument('candidate');ap.add_argument('--position',type=float,default=.05);ap.add_argument('--tilt',type=float,default=.02);ap.add_argument('--steps',type=int,default=9);ap.add_argument('--tag',required=True);a=ap.parse_args();start=time.process_time();d=json.loads(Path(a.candidate).read_text());assert d['center_matrix']==[[1,-1],[1,1]];cells=[[[float(F(v)) for v in axis] for axis in row['bounds']] for row in d['cells']];initial=json.loads(json.dumps(cells));changes=0
    # Größere Quellmassen zuerst; kein Paar wird als optional behandelt.
    order=sorted(range(len(cells)),key=lambda i:-d['cells'][i]['covered_source_mass'])
    for i in order:
        for dim in [2,0,1]:
            for side in [0,1]:
                cap=a.tilt if dim==2 else a.position;old=cells[i][dim][side];low=0.;high=cap
                for _ in range(a.steps):
                    mid=(low+high)/2;cells[i][dim][side]=old+(mid if side else -mid)
                    ok=all(universal_overlap(cells[i],cells[j],True) for j in range(len(cells)))
                    if ok:low=mid
                    else:high=mid
                value=old+(low if side else -low);value=(math.floor(value*1e8) if side else math.ceil(value*1e8))/1e8;cells[i][dim][side]=value;changes+=low>0
        if order.index(i)%20==0:print(json.dumps(dict(done=order.index(i)+1,total=len(order),cpu=time.process_time()-start)),flush=True)
    assert all(universal_overlap(cells[i],cells[j],True) for i in range(len(cells)) for j in range(i,len(cells)))
    for row,box in zip(d['cells'],cells):row['bounds']=[[str(F(round(v*1e8),10**8)) for v in axis] for axis in box]
    def volume(box):return math.prod(r-l for l,r in box)
    d.update(evidence='NUMERISCH; vergrößerte Grenzen benötigen neue exakte Kapazitätsprüfung',growth_source=str(Path(a.candidate).resolve()),growth_cpu=time.process_time()-start,changed_faces=changes,volume_sum_before=sum(map(volume,initial)),volume_sum_after=sum(map(volume,cells)))
    assert all(c.isalnum() or c in '_-' for c in a.tag);Path('data',a.tag+'.json').write_text(json.dumps(d,indent=2));print('RESULT '+json.dumps({k:d[k] for k in ['growth_cpu','changed_faces','volume_sum_before','volume_sum_after']}))
if __name__=='__main__':main()
