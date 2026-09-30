"""Path A (Fraction + arb angles): certify that a chart ball contains a packing with side <= Lclaim.
Input JSON: {X: 17x3 float (x,y,theta), L: float, chart: {rp, ra_deg, raf_deg|null, beta_deg:[b0,b1], s14, s4, s16}, kappa, name}.
Steps: (1) expand about the container centre by (1+kappa); (2) rationalise centres (binary-exact floats) and angles
(t = tan(theta/2) rounded to a rational, cos/sin Pythagorean-exact); (3) exact containment in [0,L'] with
L' = smallest 1e-12-grid value >= max vertex extent; (4) exact SAT separation of all 136 pairs; (5) chart
membership with radii + tol (positions exact Fractions; angles via python-flint arb atan enclosure);
exit 0 iff all hold; prints L' - U."""
import sys, json, math
from fractions import Fraction as Fr
import flint
flint.ctx.prec=200
U=Fr(4675530093604550951634,10**21)   # U rounded down at 1e-21 (U = 4.675530093604550951634111...)
P2='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2'
def ref():
    d=json.load(open(P2+'/E/le4-atlas-exact/data/burns_F2_exact.json'))
    return [(Fr(s['x']),Fr(s['y']),Fr(s['cos']),Fr(s['sin'])) for s in d['squares']]
def verts(s):
    x,y,c,si=s; h=Fr(1,2)
    return [(x+c*a*h-si*b*h, y+si*a*h+c*b*h) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))]
def separated(s,t):
    vs,vt=verts(s),verts(t)
    for (c,si) in ((s[2],s[3]),(-s[3],s[2]),(t[2],t[3]),(-t[3],t[2])):
        ps=[c*x+si*y for x,y in vs]; pt=[c*x+si*y for x,y in vt]
        if max(ps)<=min(pt) or max(pt)<=min(ps): return True
    return False
def rat_pose(x,y,th):
    t=Fr(math.tan(th/2)).limit_denominator(10**15)
    c=(1-t*t)/(1+t*t); s=2*t/(1+t*t)
    return (Fr(x),Fr(y),c,s)
def arb_angle(c,s):
    return flint.arb.atan2(flint.arb(s.numerator)/s.denominator, flint.arb(c.numerator)/c.denominator)
def wrap(a):  # arb angle -> (-pi/4, pi/4] representative using midpoint to choose the branch
    q=math.floor((float(a.mid())+math.pi/4)/(math.pi/2))
    return a-q*flint.arb.pi()/2
def main(fn, tol_len=Fr(1,10**8), tol_ang=1e-8, nc=None):
    d=json.load(open(fn)); X=d['X']; L=d['L']; ch=d['chart']; kap=d.get('kappa',2e-9)
    c0=L/2
    S=[rat_pose(c0+(1+kap)*(x-c0), c0+(1+kap)*(y-c0), th) for (x,y,th) in X]
    if nc=='move':   # push the square of the tightest pair (float SAT gap) towards its partner by 1e-6
        import numpy as np
        from nlp import sat_gap
        Xf=np.array([[float(s_[0]),float(s_[1]),math.atan2(float(s_[3]),float(s_[2]))] for s_ in S])
        best=min(((sat_gap(Xf,i,j),i,j) for i in range(17) for j in range(i+1,17) if np.hypot(*(Xf[i,:2]-Xf[j,:2]))<1.5))
        _,i,j=best; dvec=Xf[j,:2]-Xf[i,:2]; dvec=dvec/np.hypot(*dvec)
        x,y,c,s_=S[i]; S[i]=(x+Fr(dvec[0]*1e-6),y+Fr(dvec[1]*1e-6),c,s_)
    lox=min(v[0] for s in S for v in verts(s)); loy=min(v[1] for s in S for v in verts(s))
    sh=(Fr(math.floor(float(-lox)*10**12)+1,10**12) if lox<0 else Fr(0), Fr(math.floor(float(-loy)*10**12)+1,10**12) if loy<0 else Fr(0))
    S=[(s[0]+sh[0],s[1]+sh[1],s[2],s[3]) for s in S]
    ext=max(max(v[0],v[1]) for s in S for v in verts(s))
    ok_cont = min(min(v[0],v[1]) for s in S for v in verts(s))>=0
    Lp=Fr(math.ceil(ext*10**12),10**12)
    if nc=='shrink': Lp=Lp-Fr(1,10**6)
    ok_cont = ok_cont and all(max(v[0],v[1])<=Lp for s in S for v in verts(s))
    npair=0; ok_sep=True
    for i in range(17):
        for j in range(i+1,17):
            npair+=1
            if not separated(S[i],S[j]): ok_sep=False
    # chart membership (g=id, pi=id labelling of the pocket core)
    R=ref(); rp=Fr(ch['rp']).limit_denominator(10**9)+tol_len
    ra=math.radians(ch['ra_deg'])+tol_ang; raf=math.radians(ch['raf_deg'])+tol_ang if ch.get('raf_deg') else ra
    if nc=='radius': rp=rp-Fr(1,10**3); ra=ra-math.radians(0.01); raf=raf-math.radians(0.01)
    b0,b1=(math.radians(b) for b in ch['beta_deg'])
    c14,s14=R[14][2],R[14][3]; u=(c14,s14); v=(-s14,c14)
    sl={14:(u,v,ch['s14']),4:(v,u,ch['s4']),16:((Fr(1),Fr(0)),(Fr(0),Fr(1)),ch['s16'])}
    ok_pos=True
    for q in (3,14,11,10,16,13,9,4):
        dx=S[q][0]-R[q][0]; dy=S[q][1]-R[q][1]
        if q in sl:
            a,b,(sa,sb)=sl[q]; ta=a[0]*dx+a[1]*dy; tb=b[0]*dx+b[1]*dy
            if not (Fr(sa).limit_denominator(10**6)-rp<=ta<=Fr(sb).limit_denominator(10**6)+rp and -rp<=tb<=rp): ok_pos=False
        elif not (abs(dx)<=rp and abs(dy)<=rp): ok_pos=False
    dth={q:wrap(arb_angle(S[q][2],S[q][3])-arb_angle(R[q][2],R[q][3])) for q in (3,14,11,10,16,13,9,4)}
    blk=[dth[q] for q in (14,11,10,4)]
    lo_=max(float((b-ra).upper()) for b in blk); hi_=min(float((b+ra).lower()) for b in blk)
    # need beta in [b0,b1] with |dth-beta|<=ra for all block squares: rigorous: choose beta rational in the float window
    beta=None
    lo2,hi2=max(lo_,b0),min(hi_,b1)
    if lo2<=hi2:
        beta=flint.arb(0.5*(lo2+hi2))
        ok_ang=all(bool(abs(b-beta)<=ra) for b in blk) and b0<=float(beta.mid())<=b1
    else: ok_ang=False
    ok_ang=ok_ang and all(bool(abs(dth[q])<=raf) for q in (3,16,13,9))
    ok=ok_cont and ok_sep and ok_pos and ok_ang
    if nc is None and ok:
        json.dump(dict(name=d.get('name'),Lprime=str(Lp),chart=ch,squares=[[str(a) for a in s_] for s_ in S],
                       beta_hint_deg=math.degrees(float(beta.mid()))),open(fn.replace('.json','.cert.json'),'w'))
    print(json.dumps(dict(name=d.get('name'),nc=nc,ok=ok,cont=ok_cont,sep=ok_sep,pos=ok_pos,ang=ok_ang,pairs=npair,
          Lprime=str(Lp),Lprime_minus_U=float(Lp-U),beta_deg=math.degrees(float(beta.mid())) if beta is not None else None)))
    return ok
if __name__=='__main__':
    fn=sys.argv[1]; ok=main(fn)
    bad=[main(fn,nc=k) for k in ('shrink','move','radius')]
    print('primary ok=%s; negative controls accepted=%s (all must be False)'%(ok,bad))
    sys.exit(0 if ok and not any(bad) else 1)
