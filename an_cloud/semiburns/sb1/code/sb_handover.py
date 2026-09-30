"""Prototype SEMI-Burns handover test for a residual box (path A: Fractions for positions, python-flint arb for angles).
Box semantics (frame programme, T-scaled, already in the Burns orientation after the D4 element of the node):
core square q has T-scaled centre c^T in [x0,x1]x[y0,y1] and angle theta (deg, representative near theta^B) in [a0,a1];
actual side L in [L_lo, L_hi] (L_hi <= U); actual centre c = c^T L/T. Translation lemma: Q + t with t = tau (U+mu-L)(1,1),
tau in [0,1], is a packing of side L + t < U + mu. The box is handed over iff for some tau in {0,1/4,1/2,3/4,1} every
chart row holds at all 4 box corners x 2 L endpoints (rows are bilinear in (c^T, L)), and the angle rows hold for some
beta in I_beta. Exit code / return: True iff handed over."""
import json, math, sys
from fractions import Fraction as Fr
import flint
flint.ctx.prec=200
T=Fr(4675530093604551,10**15); U=Fr(4675530093604550951634,10**21); LMIN=Fr(466001,100000)
P2='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2'
_R=None
def ref():
    global _R
    if _R is None:
        d=json.load(open(P2+'/E/le4-atlas-exact/data/burns_F2_exact.json'))
        _R=[(Fr(s['x']),Fr(s['y']),Fr(s['cos']),Fr(s['sin'])) for s in d['squares']]
    return _R
def rows_for(q,ch,R):
    c14,s14=R[14][2],R[14][3]; u=(c14,s14); v=(-s14,c14); ex=(Fr(1),Fr(0)); ey=(Fr(0),Fr(1))
    rp=Fr(ch['rp']).limit_denominator(10**9)
    sl=lambda k: (Fr(ch[k][0]).limit_denominator(10**6)-rp, Fr(ch[k][1]).limit_denominator(10**6)+rp)
    if q==14: return [(u,)+sl('s14'),(v,-rp,rp)]
    if q==4: return [(v,)+sl('s4'),(u,-rp,rp)]
    if q==16: return [(ex,)+sl('s16'),(ey,-rp,rp)]
    return [(ex,-rp,rp),(ey,-rp,rp)]
def check(box,ch,mu=Fr(1,2000),Llo=LMIN,Lhi=None):
    R=ref(); Lhi=U if Lhi is None else Lhi
    # angles (independent of tau)
    rad=lambda d: flint.arb(Fr(d).numerator)/Fr(d).denominator*flint.arb.pi()/180
    ra=rad(Fr(ch['ra_deg']).limit_denominator(10**6)); raf=rad(Fr(ch.get('raf_deg') or ch['ra_deg']).limit_denominator(10**6))
    thB={q:flint.arb.atan2(flint.arb(R[q][3].numerator)/R[q][3].denominator,flint.arb(R[q][2].numerator)/R[q][2].denominator) for q in (3,14,11,10,16,13,9,4)}
    blo=rad(Fr(ch['beta_deg'][0]).limit_denominator(10**6)); bhi=rad(Fr(ch['beta_deg'][1]).limit_denominator(10**6))
    lo_need=None; hi_allow=None; ok_frame=True
    for q in (3,14,11,10,16,13,9,4):
        a0=rad(Fr(box[str(q)]['th_deg'][0])); a1=rad(Fr(box[str(q)]['th_deg'][1]))
        d0=a0-thB[q]; d1=a1-thB[q]
        if q in (14,11,10,4):
            l=d1-ra; h=d0+ra
            lo_need=l if lo_need is None else flint.arb.max(lo_need,l)
            hi_allow=h if hi_allow is None else flint.arb.min(hi_allow,h)
        else:
            ok_frame&=bool(abs(d0)<=raf) and bool(abs(d1)<=raf)
    L_=flint.arb.max(lo_need,blo); H_=flint.arb.min(hi_allow,bhi)
    ok_ang=ok_frame and bool(L_<=H_)
    if not ok_ang: return False,'angle'
    for tau in (Fr(1,2),Fr(1,4),Fr(3,4),Fr(0),Fr(1)):
        good=True
        for q in (3,14,11,10,16,13,9,4):
            b=box[str(q)]; X=[Fr(b['x'][0]),Fr(b['x'][1])]; Y=[Fr(b['y'][0]),Fr(b['y'][1])]
            rws=rows_for(q,ch,R)
            for L in (Llo,Lhi):
                t=tau*(U+mu-L)
                for x in X:
                    for y in Y:
                        dx=x*L/T+t-R[q][0]; dy=y*L/T+t-R[q][1]
                        for (a,lo,hi) in rws:
                            val=a[0]*dx+a[1]*dy
                            if not (lo<=val<=hi): good=False; break
                        if not good: break
                    if not good: break
                if not good: break
            if not good: break
        if good: return True,'tau=%s'%tau
    return False,'position'
if __name__=='__main__':
    d=json.load(open(sys.argv[1])); ok,why=check(d['box'],d['chart'])
    print(json.dumps(dict(name=d.get('name'),handover=ok,why=why))); sys.exit(0 if ok else 1)
