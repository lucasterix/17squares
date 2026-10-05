"""Python-Replay der vier vollständigen Winkelquadranten, rein rational."""
from pathlib import Path
from fractions import Fraction as F
import sys,json,hashlib,time
from corner_band_cert import polys,bernstein_upper,THI,D

def verify(path):
    start=time.process_time();p=Path(path);d=json.loads(p.read_text());assert d['type']=='occupied_corner_band_exclusion_v1'
    lo,hi,r=map(F,[d['lo'],d['hi'],d['radius']]);assert 0<=lo<hi<=THI and r>=D
    assert F(d['D'])==D and F(d['corner_half_angle_bound'])==THI and len(d['roots'])==4
    seen=set();closed=opened=0
    for k,(sa,sb) in enumerate([(sa,sb) for sa in [-1,1] for sb in [-1,1]]):
        root=d['roots'][k];bounds=[[-THI,F(0)] if sa<0 else [F(0),THI],[-hi,-lo] if sb<0 else [lo,hi]]
        assert root==dict(id='q'+str(k),sa=sa,sb=sb,bounds=[[str(v) for v in b] for b in bounds]);rows=polys(sa,sb,r)
        def walk(name,bounds):
            nonlocal closed,opened
            assert name not in seen;seen.add(name);n=d['nodes'][name]
            if n['kind']=='split':
                dim=n['dim'];cut=F(n['cut']);assert dim in [0,1] and bounds[dim][0]<cut<bounds[dim][1]
                assert len(n['children'])==len(set(n['children']))==2
                left=[list(b) for b in bounds];right=[list(b) for b in bounds];left[dim][1]=cut;right[dim][0]=cut;walk(n['children'][0],left);walk(n['children'][1],right);return
            if n['kind']=='open':opened+=1;return
            assert n['kind']=='closed' and len(n['upper'])==4
            for ps,record in zip(rows,n['upper']):
                s=record['sign'];assert s in [-1,1];u=bernstein_upper(ps[[ -1,1].index(s)],bounds);assert u<0 and str(u)==record['upper']
            closed+=1
        walk(root['id'],bounds)
    assert seen==set(d['nodes']) and closed==d['closed_leaves'] and opened==d['open_leaves'] and d['full_band_excluded']==(not opened)
    out=dict(status='PASS_EXACT_FULL_CORNER_BAND' if not opened else 'PASS_EXACT_PARTIAL_CORNER_BAND',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),radius=str(r),lo=str(lo),hi=str(hi),closed_leaves=closed,open_leaves=opened,cpu=time.process_time()-start)
    p.with_name(p.stem+'_python_verify.json').write_text(json.dumps(out,indent=2));return out
if __name__=='__main__':print(json.dumps(verify(sys.argv[1])))
