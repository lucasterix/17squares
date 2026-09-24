"""Exact erosion of a free region and strip capacities for axis-parallel squares.

The initial example fixes the seven non-axis obstacles of the admitted E1V
control. Its ten axis squares are omitted; no fixed-pattern optimality claim.
"""
from fractions import Fraction as F
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent

def clean(p):
    out=[]
    for q in p:
        if not out or q!=out[-1]:out.append(q)
    if len(out)>1 and out[-1]==out[0]:out.pop()
    return out

def clip(poly,n,h):
    # Closed half plane n dot x <= h, including lines and points.
    if not poly:return []
    result=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        da=h-n[0]*a[0]-n[1]*a[1];db=h-n[0]*b[0]-n[1]*b[1]
        if da>=0:result.append(a)
        if (da<0<db) or (db<0<da):
            r=da/(da-db);result.append((a[0]+r*(b[0]-a[0]),a[1]+r*(b[1]-a[1])))
    return clean(result)

def forbidden(sq,b):
    x,y,c,t=(F(sq[k]) for k in ('x','y','cos','sin'))
    if c*c+t*t!=1:raise ValueError('not unit orientation')
    w=abs(c)+abs(t); a=F(sq.get('side','1'))
    if a<=0:raise ValueError('obstacle side')
    normals=[((F(1),F(0)),(a*w+b)/2),((F(0),F(1)),(a*w+b)/2),
             ((c,t),(a+b*w)/2),((-t,c),(a+b*w)/2)]
    return [( (sg*n[0],sg*n[1]), h+sg*(n[0]*x+n[1]*y)) for n,h in normals for sg in (1,-1)]

def subtract_open(polys,facets):
    out=[]
    for p in polys:
        remaining=p
        for n,h in facets:
            piece=clip(remaining,(-n[0],-n[1]),-h)
            if piece:out.append(piece)
            remaining=clip(remaining,n,h)
            if not remaining:break
    # Repeated boundary pieces are safe but not needed.
    unique={tuple(sorted(set(p))):p for p in out}
    return list(unique.values())

def erosion(L,b,obs):
    lo,hi=b/2,L-b/2
    polygons=[[(lo,lo),(hi,lo),(hi,hi),(lo,hi)]]
    for sq in obs:polygons=subtract_open(polygons,forbidden(sq,b))
    return polygons

def intervals(polys,a,b):
    out=[]
    for p in polys:
        q=clip(clip(p,(-F(1),F(0)),-a),(F(1),F(0)),b)
        if q:out.append((min(x[1] for x in q),max(x[1] for x in q)))
    out.sort(); merged=[]
    for lo,hi in out:
        if merged and lo<=merged[-1][1]:merged[-1]=(merged[-1][0],max(hi,merged[-1][1]))
        else:merged.append((lo,hi))
    return merged

def capacity(ivals,b):
    points=[]
    for lo,hi in ivals:
        z=lo if not points else max(lo,points[-1]+b)
        while z<=hi:
            points.append(z);z+=b
    return points

def bound(polys,L,b,phase):
    xmin,xmax=b/2,L-b/2
    i0=(xmin-phase)//b;i1=(xmax-phase)//b
    data=[]
    for k in range(i0,i1+1):
        a,z=phase+k*b,phase+(k+1)*b
        iv=intervals(polys,a,z);pts=capacity(iv,b)
        data.append({'strip':[str(a),str(z)],'projection':[[str(l),str(h)] for l,h in iv],
                     'capacity':len(pts),'greedy_points':list(map(str,pts))})
    return sum(x['capacity'] for x in data),data

def main():
    d=json.loads((HERE/'inputs/e1v.json').read_text())
    obs=[q for q in d['squares'] if F(q['sin'])!=0]
    L=F(d['L']); b=F(1); polygons=erosion(L,b,obs)
    print('obstacles',len(obs),'free-centre polygons',len(polygons),flush=True)
    results=[]
    for k in range(21):
        phase=F(k,20)
        n,data=bound(polygons,L,b,phase)
        print('phase',phase,'capacity',n,flush=True)
        results.append((n,phase,data))
    n,phase,data=min(results,key=lambda x:x[0])
    (HERE/'centre_capacity_result.json').write_text(json.dumps({'status':'EXACT_BOUND','obstacles':len(obs),'b':str(b),'L':str(L),'phase':str(phase),'capacity_upper_bound':n,'polygons':len(polygons),'strips':data,'scope':'Axis-parallel unit squares among these seven fixed obstacles only; minimum over tested phases is not a global phase optimum.'},indent=2)+'\n')

if __name__=='__main__':main()
