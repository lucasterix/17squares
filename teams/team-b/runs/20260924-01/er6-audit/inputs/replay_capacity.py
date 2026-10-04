"""Alternative exact erosion projection via a line arrangement.

Same author as centre_capacity.py; a separate non-author audit is still required.
"""
from fractions import Fraction as F
from pathlib import Path
import json, importlib.util
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('cap',HERE/'centre_capacity.py')
cap=importlib.util.module_from_spec(spec);spec.loader.exec_module(cap)

def need(x,m):
    if not x:raise ValueError(m)

def merge(ivals):
    ans=[]
    for lo,hi in sorted(ivals):
        if ans and lo<=ans[-1][1]:ans[-1]=(ans[-1][0],max(hi,ans[-1][1]))
        else:ans.append((lo,hi))
    return ans

def free_slice(y,xlo,xhi,obstacles):
    allowed=[(xlo,xhi)]
    for facets in obstacles:
        lower=None;upper=None;empty=False
        for (a,b),c in facets:
            if not a:
                if b*y>=c:empty=True;break
            else:
                z=(c-b*y)/a
                if a>0:upper=z if upper is None else min(upper,z)
                else:lower=z if lower is None else max(lower,z)
        if empty:continue
        need(lower is not None and upper is not None,'bounded obstacle section')
        if lower>=upper:continue
        new=[]
        for a,b in allowed:
            if a<=min(b,lower):new.append((a,min(b,lower)))
            if max(a,upper)<=b:new.append((max(a,upper),b))
        allowed=merge(new)
    return allowed

def project(xlo,xhi,ylo,yhi,obs):
    if xlo>xhi:return []
    rows=[x for ob in obs for x in ob]+[((F(1),F(0)),xlo),((F(1),F(0)),xhi),((F(0),F(1)),ylo),((F(0),F(1)),yhi)]
    ys={ylo,yhi}
    for i,((a,b),c) in enumerate(rows):
        for (e,f),g in rows[i+1:]:
            det=a*f-b*e
            if det:
                x=(c*f-b*g)/det;y=(a*g-c*e)/det
                if xlo<=x<=xhi and ylo<=y<=yhi:ys.add(y)
    ys=sorted(ys);parts=[]
    for y in ys:
        if free_slice(y,xlo,xhi,obs):parts.append((y,y))
    for a,b in zip(ys,ys[1:]):
        if free_slice((a+b)/2,xlo,xhi,obs):parts.append((a,b))
    return merge(parts)

def main():
    data=json.loads((HERE/'inputs/e1v.json').read_text());L=F(data['L'])
    obs=[q for q in data['squares'] if F(q['sin'])]
    axis=[q for q in data['squares'] if not F(q['sin'])]
    out=[]
    for b in (F(1),F(64,65)):
        polys=cap.erosion(L,b,obs);num,stripdata=cap.bound(polys,L,b,F(0));facets=[cap.forbidden(q,b) for q in obs]
        # Compare ALL projected intervals, not just their capacities.
        for strip in stripdata:
            lo,hi=map(F,strip['strip']);lo=max(lo,b/2);hi=min(hi,L-b/2)
            expected=project(lo,hi,b/2,L-b/2,facets)
            got=[tuple(map(F,z)) for z in strip['projection']]
            need(got==expected,'projection disagreement')
        for q in axis:
            x,y=F(q['x']),F(q['y'])
            need(b/2<=min(x,y,L-x,L-y),'positive centre containment')
            need(all(any(n[0]*x+n[1]*y>=h for n,h in ob) for ob in facets),'positive centre collides')
        need(num>=len(axis),'excluded admitted packing')
        out.append({'core_side':str(b),'polygons':len(polys),'capacity':num,
                    'strip_capacities':[x['capacity'] for x in stripdata],
                    'all_projection_intervals_rederived':True,'actual_axis_centres_checked':len(axis)})
    # Direct rational corridor obstruction: x=1/2, y-x>=1 and y-x<=0.
    # Vertical free chords have length one for x in (0,1), hence old line capacity=1.
    corridor=[(F(1,2),F(1,2)),(F(3,2),F(1,2)),(F(3,2),F(3,2)),(F(1,2),F(3,2))]
    for n,h in [((F(-1),F(0)),F(0)),((F(1),F(0)),F(1)),((F(1),F(-1)),F(0)),((F(-1),F(1)),F(1))]:
        corridor=cap.clip(corridor,n,h-(abs(n[0])+abs(n[1]))/2)
    need(not corridor,'corridor erosion must be empty')
    record={'status':'EROSION_CAPACITY_PASS','cases':out,
            'corridor_control':{'vertical_capacity':1,'axis_unit_square_capacity':0},
            'scope':'Fixed seven admitted E1V obstacles; no universal side bound or all-phase optimum.',
            'audit_status':'Alternative projection formula by same author; non-author audit pending.'}
    (HERE/'capacity_replay.json').write_text(json.dumps(record,indent=2)+'\n')
    print('EROSION CAPACITY PASS',out)

if __name__=='__main__':main()
