#!/opt/homebrew/bin/python3
"""multinotch-apply exact checker (Team A run 20260925-02, A-018 part 2).
Exact Fraction arithmetic only. No search, no LP. Never run with -O (asserts are load-bearing).
Input: run-20 notch-consumer premise table (existing immutable data, sha256-pinned).
"""
import json, hashlib, sys
from fractions import Fraction as F
from itertools import product
P='teams/team-a/runs/20260924-20/notch-consumer/premise_check_output.json'
PIN='cf3b6ea33075b5077774789595531d967097f91911da85e3b088f5e8bf903279'
raw=open(P,'rb').read(); assert hashlib.sha256(raw).hexdigest()==PIN, 'input hash mismatch'
D=json.loads(raw); items=D['centre_premise_subboxes']['items']; bands=D['xr_structure']['bands']
s=F(3937,4000); dd=F(3693,5000); V=F(11689,2500)
assert V-4*s==dd
out={'input':P,'input_sha256':PIN}
# ---------- geometry of the notches (from xr_structure: band edges, windows) ----------
def band(axis,k):
    for b in bands:
        if b['axis']==axis and b['band']==k: return b
    raise KeyError
def notch_rects(it):
    """Return (edge, window, [rect_lo, rect_hi]) in world coordinates, rectangles as ((x0,x1),(y0,y1))."""
    b=band(it['axis'],it['band']); G=[F(v) for v in b['edge']]
    assert G==[it['band']*s+dd,(it['band']+1)*s]
    w=[F(v) for v in it['window']]
    wins=[(F(x[0]),F(x[1])) for x in b['windows']]
    assert (w[0],w[1]) in wins
    # rectangles of the band are the complements of consecutive windows inside [0,V]
    lo_rect=(max(x[1] for x in wins if x[1]<=w[0]),w[0]) if w[0]>0 else None
    hi_rect=(w[1],min(x[0] for x in wins if x[0]>=w[1])) if w[1]<V else None
    assert lo_rect and hi_rect and lo_rect[1]>lo_rect[0] and hi_rect[1]>hi_rect[0]   # positive sizes
    edge=G[1] if it['side']=='+' else G[0]
    if it['axis']=='v': R=[(tuple(G),lo_rect),(tuple(G),hi_rect)]
    else: R=[(lo_rect,tuple(G)),(hi_rect,tuple(G))]
    return edge,w,R
def box(it):
    a=[F(v) for v in it['across']]; b=[F(v) for v in it['along']]
    return (a,b) if it['axis']=='v' else (b,a)
def inter(b1,b2):
    x=[max(b1[0][0],b2[0][0]),min(b1[0][1],b2[0][1])]; y=[max(b1[1][0],b2[1][0]),min(b1[1][1],b2[1][1])]
    return (x,y) if x[0]<x[1] and y[0]<y[1] else None
def vecs(it,x,y):
    """Audited cardinal table (multinotch-audit item 1): W/N {(al,d),(d,be)}, E/S {(be,d),(d,al)};
    al = clearance on +y side (W/E) or +x side (S/N). Also returns d and clearances for the hypotheses."""
    e,w,_=notch_rects(it)
    if it['axis']=='v':
        dj=(x-e) if it['side']=='+' else (e-x); al=w[1]-y; be=y-w[0]
        V2=[(al,dj),(dj,be)] if it['side']=='+' else [(be,dj),(dj,al)]
    else:
        dj=(y-e) if it['side']=='+' else (e-y); al=w[1]-x; be=x-w[0]
        V2=[(be,dj),(dj,al)] if it['side']=='+' else [(al,dj),(dj,be)]
    return V2,dj,al,be
def hyp(it,x,y):
    V2,dj,al,be=vecs(it,x,y); return 0<dj<F(1,2) and al>=0 and be>=0 and al+be<1
def dot(a,b): return a[0]*b[0]+a[1]*b[1]
def segmin(v,w):
    """exact min |tv+(1-t)w|^2 over t in [0,1], with the clamp t (audited formula)."""
    dx=(v[0]-w[0],v[1]-w[1]); n=dot(dx,dx)
    if n==0: return dot(v,v),F(1)
    t=max(F(0),min(F(1),-dot(w,dx)/n)); z=(t*v[0]+(1-t)*w[0],t*v[1]+(1-t)*w[1]); return dot(z,z),t
def hullmin(Vs):
    best=None
    for i in range(len(Vs)):
        for j in range(i,len(Vs)):
            q,t=segmin(Vs[i],Vs[j])
            if best is None or q<best[0]: best=(q,t,i,j)
    return best
# ---------- direct geometry (independent of the table): closed unit square vs closed rectangle ----------
def sq_poly(c,u):
    e1=(u[0]/2,u[1]/2); e2=(-u[1]/2,u[0]/2)
    return [(c[0]+sx*e1[0]+sy*e2[0],c[1]+sx*e1[1]+sy*e2[1]) for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1))]
def interiors_meet(Pa,Pb):
    """SAT on edge normals: interiors meet iff no axis gives weak separation (u unit rational)."""
    axes=[]
    for Pg in (Pa,Pb):
        for i in range(len(Pg)):
            a,b=Pg[i],Pg[(i+1)%len(Pg)]; axes.append((b[1]-a[1],a[0]-b[0]))
    for n in axes:
        pa=[dot(n,p) for p in Pa]; pb=[dot(n,p) for p in Pb]
        if max(pa)<=min(pb) or max(pb)<=min(pa): return False
    return True
def rect_poly(R): (x0,x1),(y0,y1)=R; return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def frame(m): return ((1-m*m)/(1+m*m),2*m/(1+m*m))
# ---------- tilt arcs of the actual model ----------
M0=F(497689,1280000)
I={7:(M0-F(1,32)+F(7,256),M0-F(1,32)+F(8,256)),8:(M0-F(1,32)+F(8,256),M0-F(1,32)+F(9,256))}
def arcs(T):
    p,q=frame(I[T][0]),frame(I[T][1])
    return {'arc_t':(p,q),'arc_90-t':((p[1],p[0]),(q[1],q[0]))}   # both sign conventions (sign-free)
def row_fails_on_arc(v,p,q):
    """Proved: u on minor arc pq => u=lam p+mu q, lam,mu>=0, (lam+mu)^2<=2/(1+p.q); so v.u<=M*sqrt(2/(1+p.q))
    with M=max(v.p,v.q)>0 (v,u nonneg). Certificate: M^2*2/(1+p.q)<1/4."""
    M=max(dot(v,p),dot(v,q)); assert M>0
    return M*M*2/(1+dot(p,q))<F(1,4)
# ---------- 1. corner domains ----------
doms=[]
for i in range(len(items)):
    for j in range(i+1,len(items)):
        a,b=items[i],items[j]
        if a['T']!=b['T']: continue
        J=inter(box(a),box(b))
        if J: doms.append((a,b,J))
assert len(doms)==6
out['corner_domains']=[{'T':a['T'],'notch1':[a['axis'],a['band'],a['side'],a['window']],'notch2':[b['axis'],b['band'],b['side'],b['window']],
    'x':[str(v) for v in J[0]],'y':[str(v) for v in J[1]]} for a,b,J in doms]
# ---------- 2. named split points (chosen from labelled float discovery disc_corners.py; now exact) ----------
PTS={('v',0,'+','h',3,'-'):(F(14777,10000),F(3228,1000)),
     ('v',2,'-','h',1,'+'):(F(22513,10000),F(24652,10000)),
     ('v',2,'-','h',3,'-'):(F(22366,10000),F(31944,10000))}
RADII=[F(1,2000),F(1,10000)]
res=[]
for a,b,J in doms:
    key=(a['axis'],a['band'],a['side'],b['axis'],b['band'],b['side']); x,y=PTS[key]
    assert J[0][0]<x<J[0][1] and J[1][0]<y<J[1][1]
    assert hyp(a,x,y) and hyp(b,x,y)
    va,_,_,_=vecs(a,x,y); vb,_,_,_=vecs(b,x,y)
    q1,_=segmin(*va); q2,_=segmin(*vb); qh,t,ii,jj=hullmin(va+vb)
    rec={'T':a['T'],'domain':key,'P':[str(x),str(y)],'seg1_sq':str(q1),'seg2_sq':str(q2),'hull_sq':str(qh),
         'cert':{'v':[str(c) for c in (va+vb)[ii]],'w':[str(c) for c in (va+vb)[jj]],'t':str(t)}}
    rec['each_notch_separately_feasible_all_angles']= q1>=F(1,4) and q2>=F(1,4)
    rec['shared_angle_excluded_all_angles']= qh<F(1,4)
    assert rec['each_notch_separately_feasible_all_angles'] and rec['shared_angle_excluded_all_angles']
    # 2b. uniform centre box around P via the monotone corollary (upper bounds; entries affine in x,y)
    for r in RADII:
        corners=[(x+sx*r,y+sy*r) for sx,sy in product((-1,1),repeat=2)]
        if not all(hyp(a,*c) and hyp(b,*c) for c in corners): continue
        allv=[vecs(a,*c)[0]+vecs(b,*c)[0] for c in corners]
        ub=[(max(A[k][0] for A in allv),max(A[k][1] for A in allv)) for k in range(4)]
        v,w=ub[ii],ub[jj]; z=(t*v[0]+(1-t)*w[0],t*v[1]+(1-t)*w[1])
        if dot(z,z)<F(1,4):
            rec['uniform_box']={'radius':str(r),'ub_cert_sq':str(dot(z,z))}; break
    assert 'uniform_box' in rec
    # 3. ACTUAL model angle: per-notch rows already fail on each whole tilt arc (uniformly on the box, via ub)
    r=F(rec['uniform_box']['radius'])
    corners=[(x+sx*r,y+sy*r) for sx,sy in product((-1,1),repeat=2)]
    ubA=[(max(vecs(a,*c)[0][k][0] for c in corners),max(vecs(a,*c)[0][k][1] for c in corners)) for k in range(2)]
    ubB=[(max(vecs(b,*c)[0][k][0] for c in corners),max(vecs(b,*c)[0][k][1] for c in corners)) for k in range(2)]
    rec['actual_arc']={}
    for nm,(p,q) in arcs(a['T']).items():
        f=[n for n,U in (('notch1',ubA),('notch2',ubB)) if any(row_fails_on_arc(v,p,q) for v in U)]
        rec['actual_arc'][nm]=f
        assert f, 'a split would survive at the actual arc'
    # 4. direct geometry cross-check of the table at P for a few rational frames incl. arc endpoints
    fr=[frame(m) for m in (F(1,3),F(1,2),F(2,3),I[a['T']][0],I[a['T']][1])]
    fr=fr+[(u[1],u[0]) for u in fr]
    agree=0
    for u in fr:
        for it in (a,b):
            V2,_,_,_=vecs(it,x,y); rows=all(dot(v,u)>=F(1,2) for v in V2)
            geo=not any(interiors_meet(sq_poly((x,y),u),rect_poly(R)) for R in notch_rects(it)[2])
            assert rows==geo; agree+=1
    rec['table_vs_direct_SAT_agree']=agree
    res.append(rec)
out['split_points']=res
# ---------- 5. controls ----------
c=D['controls']['S1J-WIT78'][0]; x,y=F(c['centre'][0]),F(c['centre'][1]); m=F(c['m'])
dom=[(a,b) for a,b,J in doms if a['T']==7 and J[0][0]<=x<=J[0][1] and J[1][0]<=y<=J[1][1]]
assert len(dom)==1; a,b=dom[0]
Vall=vecs(a,x,y)[0]+vecs(b,x,y)[0]; qh=hullmin(Vall)[0]
u1=frame(m); u2=(u1[1],u1[0])
rowok={str(k):all(dot(v,u)>=F(1,2) for v in Vall) for k,u in (('arc_t',u1),('arc_90-t',u2))}
geook={}
for k,u in (('arc_t',u1),('arc_90-t',u2)):
    geook[k]=not any(interiors_meet(sq_poly((x,y),u),rect_poly(R)) for it in (a,b) for R in notch_rects(it)[2])
assert rowok==geook and any(rowok.values()) and qh>=F(1,4)
out['control_S1J_WIT78_T0']={'centre':[str(x),str(y)],'domain':[a['axis'],a['band'],a['side'],b['axis'],b['band'],b['side']],
    'hull_sq':str(qh),'rows_hold_at_frame':rowok,'direct_SAT_misses_all_4':geook,'verdict':'kept by MULTI-NOTCH (forward implication consistent)'}
out['E1']='k=7 tilted squares (run-20 table); outside si12/C14; no claim made at any L; untouched'
json.dump(out,open('teams/team-a/runs/20260925-02/multinotch-apply/apply_check_output.json','w'),indent=1,sort_keys=True)
print('PASS multinotch-apply exact checks')
for r in res: print(r['T'],r['domain'],'P',r['P'],'seg1',float(F(r['seg1_sq'])),'seg2',float(F(r['seg2_sq'])),'hull',float(F(r['hull_sq'])),'box r',r['uniform_box']['radius'],'arc-fail',r['actual_arc'])
print('control S1J-WIT78 T0',out['control_S1J_WIT78_T0']['rows_hold_at_frame'],float(F(out['control_S1J_WIT78_T0']['hull_sq'])))
