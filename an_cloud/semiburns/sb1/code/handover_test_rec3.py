"""Boxes of width (w_p, w_a) with random offsets around every exact family member (Burns orientation, T-scaled)
-> both handover paths; plus negative-control boxes. FLOAT inputs, exact/interval decisions."""
import json, glob, math, random, sys
from fractions import Fraction as Fr
import sb_handover as A, sb_handover_iv as B
T=Fr(4675530093604551,10**15)
CH=dict(rp=0.15,ra_deg=3,raf_deg=3,beta_deg=[-5,2],s14=[-0.15,0.05],s4=[-0.26,0.05],s16=[-0.08,0.05])
R=A.ref(); thB={q:math.degrees(math.atan2(float(R[q][3]),float(R[q][2]))) for q in range(17)}
def core_of(cert):
    c=json.load(open(cert)); L=Fr(c['Lprime']); S=[[Fr(v) for v in s] for s in c['squares']]
    out={}
    for q in (3,14,11,10,16,13,9,4):
        x,y,cc,ss=S[q]; th=math.degrees(math.atan2(float(ss),float(cc)))
        th=thB[q]+((th-thB[q]+45)%90-45)
        out[q]=(x*T/L,y*T/L,th)
    return out
def box_around(core,wp,wa,rng,shift=None):
    b={}
    for q,(x,y,th) in core.items():
        ox=Fr(rng.random()).limit_denominator(1000)*Fr(wp).limit_denominator(1000); oy=Fr(rng.random()).limit_denominator(1000)*Fr(wp).limit_denominator(1000)
        oa=rng.random()*wa
        x0=Fr(float(x)).limit_denominator(10**7)-ox; y0=Fr(float(y)).limit_denominator(10**7)-oy
        if shift and q==shift[0]: x0+=Fr(shift[1]).limit_denominator(1000)
        b[str(q)]=dict(x=[str(x0),str(x0+Fr(wp).limit_denominator(1000))],y=[str(y0),str(y0+Fr(wp).limit_denominator(1000))],
                       th_deg=[str(Fr(th-oa).limit_denominator(10**6)),str(Fr(th-oa+wa).limit_denominator(10**6))])
    return b
rng=random.Random(5); certs=sorted(glob.glob('../cert/members_SBrec3/*.json'))
res={}
for wp,wa in ((0.05,1.0),(0.05,2.0),(0.1,2.0),(0.2,2.0)):
    na=nb=0
    for cf in certs:
        bx=box_around(core_of(cf),wp,wa,rng)
        oa=A.check(bx,CH)[0]; ob=B.check(bx,CH)[0]; na+=oa; nb+=ob
        if oa and not ob: pass
    res[(wp,wa)]=(na,nb,len(certs)); print('boxes %.2f / %.1f deg around %d exact members: pathA %d, pathB %d handed over'%(wp,wa,len(certs),na,nb),flush=True)
# negative controls
e1=core_of('../ub/ub_E1near_rp0.2_ra6.cert.json'); bur=core_of('../cert/members_SBrec3/burns_f10c4.json')
ncs=[('E1 near copy 0.05/1',box_around(e1,0.05,1.0,rng)),('f10c4 box, S11 shifted +0.2',box_around(bur,0.05,1.0,rng,shift=(11,0.2))),
     ('f10c4 box width 0.4',box_around(bur,0.4,1.0,rng)),('f10c4 box angle width 6 deg',box_around(bur,0.05,6.0,rng))]
bad=0
for nm,bx in ncs:
    oa,wa_=A.check(bx,CH); ob,wb=B.check(bx,CH); bad+=(oa or ob)
    print('NC %-30s pathA %s (%s) pathB %s (%s)'%(nm,oa,wa_,ob,wb))
print('NC accepted: %d (must be 0)'%bad)
