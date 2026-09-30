import math, numpy as np
from chart import burns_ref, WORD
from nlp import Chart
LB,REF=burns_ref()
POCKET=[3,14,11,10,16,13,9,4]; BLOCKP=[14,11,10,4]; BLOCKW=[14,1,4,11,10]
bB=REF[1,2]; U_=np.array([math.cos(bB),math.sin(bB),0.0]); V_=np.array([-math.sin(bB),math.cos(bB),0.0])
EX=np.array([1.0,0,0]); EY=np.array([0,1.0,0]); ET=np.array([0,0,1.0])
def iso(core,rp,ra,block=(),beta=(0.0,0.0)):
    rows=[]
    for q in core:
        rows+=[(q,EX,0.0,-rp,rp),(q,EY,0.0,-rp,rp),(q,ET,-1.0 if q in block else 0.0,-ra,ra)]
    return Chart(REF,rows,beta)
def slide(rp,ra,beta=(0.0,0.0),s14=(-0.15,0.05),s4=(-0.26,0.05),s16=(-0.08,0.05),core=POCKET,extra=(),raf=None):
    import os
    if raf is None and os.environ.get('SB1_RAF'): raf=math.radians(float(os.environ['SB1_RAF']))
    """pocket chart with slides: 14 along block-u, 4 along block-v, 16 along x; others isotropic."""
    rows=[]
    for q in core:
        cb=-1.0 if q in BLOCKW else 0.0
        if q==14: rows+=[(q,U_,0.0,s14[0]-rp,s14[1]+rp),(q,V_,0.0,-rp,rp)]
        elif q==4: rows+=[(q,V_,0.0,s4[0]-rp,s4[1]+rp),(q,U_,0.0,-rp,rp)]
        elif q==16: rows+=[(q,EX,0.0,s16[0]-rp,s16[1]+rp),(q,EY,0.0,-rp,rp)]
        else: rows+=[(q,EX,0.0,-rp,rp),(q,EY,0.0,-rp,rp)]
        rr=ra if (cb!=0 or raf is None) else raf
        rows.append((q,ET,cb,-rr,rr))
    return Chart(REF,rows,beta)
