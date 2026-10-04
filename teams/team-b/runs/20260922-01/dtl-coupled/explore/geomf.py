# DISCOVERY ONLY (floats). Geometry for the R_perp relaxation: octagon cores + line budgets.
import math, json
SQ2=math.sqrt(2)
def sq_vertices(x,y,c,s):
    # vertices of Q = centre + R(theta)[-1/2,1/2]^2, ccw
    out=[]
    for (u,v) in ((0.5,0.5),(-0.5,0.5),(-0.5,-0.5),(0.5,-0.5)):
        out.append((x+c*u-s*v, y+s*u+c*v))
    return out
def normals(c,s):
    # edge normals of Q_theta and of its mirror Q_-theta (mirror in horizontal line)
    return [(c,s),(-s,c),(c,-s),(s,c)]
def clip(poly, n, off):
    # keep {p: <p,n> <= off}
    out=[]; m=len(poly)
    for i in range(m):
        P=poly[i]; Q=poly[(i+1)%m]
        dp=P[0]*n[0]+P[1]*n[1]-off; dq=Q[0]*n[0]+Q[1]*n[1]-off
        if dp<=0: out.append(P)
        if (dp<0<dq) or (dq<0<dp):
            t=dp/(dp-dq); out.append((P[0]+t*(Q[0]-P[0]),P[1]+t*(Q[1]-P[1])))
    return out
def octagon(x,y,c,s):
    poly=sq_vertices(x,y,c,s)
    for n in ((c,-s),(s,c)):
        for sg in (1,-1):
            nn=(sg*n[0],sg*n[1]); off=nn[0]*x+nn[1]*y+0.5
            poly=clip(poly,nn,off)
    return poly
def proj(poly,n):
    vals=[p[0]*n[0]+p[1]*n[1] for p in poly]; return min(vals),max(vals)
def overlap_depth(P,Q,axes):
    best=1e9
    for n in axes:
        a0,a1=proj(P,n); b0,b1=proj(Q,n)
        ov=min(a1,b1)-max(a0,b0)
        if ov<best: best=ov
    return best  # >0 means interiors intersect (if axes complete)
def chord(poly,u,t):
    # length of {p in poly: <p,u>=t}; u unit normal of the line; poly convex
    pts=[]; m=len(poly)
    for i in range(m):
        P=poly[i]; Q=poly[(i+1)%m]
        dp=P[0]*u[0]+P[1]*u[1]-t; dq=Q[0]*u[0]+Q[1]*u[1]-t
        if dp==0: pts.append(P)
        if (dp<0<dq) or (dq<0<dp):
            r=dp/(dp-dq); pts.append((P[0]+r*(Q[0]-P[0]),P[1]+r*(Q[1]-P[1])))
    if len(pts)<2: return 0.0
    d=(-u[1],u[0])
    vs=[p[0]*d[0]+p[1]*d[1] for p in pts]
    return max(vs)-min(vs)
DIRS=[(0.0,1.0),(1.0,0.0),(1/SQ2,1/SQ2),(1/SQ2,-1/SQ2)]
def line_violation(sqs,L,eps=1e-7):
    polys=[sq_vertices(*q) for q in sqs]
    box=[(0,0),(L,0),(L,L),(0,L)]
    worst=-1e9; arg=None
    for u in DIRS:
        bps=set()
        for P in polys+[box]:
            for p in P: bps.add(p[0]*u[0]+p[1]*u[1])
        bps=sorted(bps)
        for t0 in bps:
            for t in (t0-eps,t0+eps):
                S=chord(box,u,t)
                if S<=0: continue
                tot=sum(chord(P,u,t) for P in polys)
                v=tot-S
                if v>worst: worst=v; arg=(u,t,tot,S)
    return worst,arg
def contain_violation(sqs,L):
    worst=-1e9
    for (x,y,c,s) in sqs:
        w=abs(c)+abs(s)
        for z in (x,y):
            worst=max(worst,w/2-z,z-(L-w/2))
    return worst
def octagon_violation(sqs):
    octs=[octagon(*q) for q in sqs]
    worst=-1e9; arg=None
    for i in range(len(sqs)):
        for j in range(i+1,len(sqs)):
            axes=normals(sqs[i][2],sqs[i][3])+normals(sqs[j][2],sqs[j][3])
            d=overlap_depth(octs[i],octs[j],axes)
            if d>worst: worst=d; arg=(i,j)
    return worst,arg
def square_overlaps(sqs):
    polys=[sq_vertices(*q) for q in sqs]; res=[]
    for i in range(len(sqs)):
        for j in range(i+1,len(sqs)):
            axes=[(sqs[i][2],sqs[i][3]),(-sqs[i][3],sqs[i][2]),(sqs[j][2],sqs[j][3]),(-sqs[j][3],sqs[j][2])]
            d=overlap_depth(polys[i],polys[j],axes)
            if d>1e-12: res.append((i,j,d))
    return res
def load_e1():
    d=json.load(open(r'C:\Users\Lucas\Documents\Programmieren\17squares-team-b\archive\legacy_workspace\candidate_data.json'))
    L=float(d['L']); sqs=[(float(q['x']),float(q['y']),float(q['cos']),float(q['sin'])) for q in d['squares']]
    return L,sqs
if __name__=='__main__':
    L,sqs=load_e1()
    print('E1 L',L)
    print('contain',contain_violation(sqs,L))
    print('octagon',octagon_violation(sqs))
    print('lines',line_violation(sqs,L))
    print('square overlaps',square_overlaps(sqs)[:5])
