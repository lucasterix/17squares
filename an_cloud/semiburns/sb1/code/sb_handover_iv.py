"""Path B (independent re-implementation, mpmath interval arithmetic at 60 digits) of the SEMI-Burns box handover test.
Same semantics as sb_handover.py; returns True only if every inequality is certified by the interval comparison."""
import json, math, sys
from fractions import Fraction as Fr
from mpmath import iv
iv.dps=60
Tq=iv.mpf(4675530093604551)/iv.mpf(10**15); Uq=iv.mpf(4675530093604550951634)/iv.mpf(10**21); LMINq=iv.mpf(466001)/iv.mpf(100000)
F2='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/data/burns_F2_exact.json'
def q_(s):
    f=Fr(s); return iv.mpf(f.numerator)/iv.mpf(f.denominator)
def check(box,ch,mu='1/2000'):
    d=json.load(open(F2)); S=d['squares']
    ref={q:(q_(S[q]['x']),q_(S[q]['y']),q_(S[q]['cos']),q_(S[q]['sin'])) for q in range(17)}
    mu=q_(mu); deg=iv.pi/180
    rp=q_(str(Fr(ch['rp']).limit_denominator(10**9)))
    ra=q_(str(Fr(ch['ra_deg']).limit_denominator(10**6)))*deg
    raf=q_(str(Fr(ch.get('raf_deg') or ch['ra_deg']).limit_denominator(10**6)))*deg
    b0=q_(str(Fr(ch['beta_deg'][0]).limit_denominator(10**6)))*deg; b1=q_(str(Fr(ch['beta_deg'][1]).limit_denominator(10**6)))*deg
    th={q:iv.atan2(ref[q][3],ref[q][2]) for q in ref}
    need_lo=[]; allow_hi=[]
    for q in (14,11,10,4):
        a0=q_(box[str(q)]['th_deg'][0])*deg-th[q]; a1=q_(box[str(q)]['th_deg'][1])*deg-th[q]
        need_lo.append(a1-ra); allow_hi.append(a0+ra)
    for q in (3,16,13,9):
        a0=q_(box[str(q)]['th_deg'][0])*deg-th[q]; a1=q_(box[str(q)]['th_deg'][1])*deg-th[q]
        if not ((abs(a0)<=raf) is True and (abs(a1)<=raf) is True): return False,'frame angle'
    # exists beta: max(need_lo, b0) <= min(allow_hi, b1): certify every pair
    lows=need_lo+[b0]; highs=allow_hi+[b1]
    if not all((l<=h) is True for l in lows for h in highs): return False,'block angle'
    c,s=ref[14][2],ref[14][3]; u=(c,s); v=(-s,c)
    def slot(k): return q_(str(Fr(ch[k][0]).limit_denominator(10**6)))-rp, q_(str(Fr(ch[k][1]).limit_denominator(10**6)))+rp
    rows={14:[(u,)+slot('s14'),(v,-rp,rp)],4:[(v,)+slot('s4'),(u,-rp,rp)],16:[((1,0),)+slot('s16'),((0,1),-rp,rp)]}
    for tau in ('1/2','1/4','3/4','0','1'):
        tq=q_(tau); good=True
        for q in (3,14,11,10,16,13,9,4):
            rw=rows.get(q,[((1,0),-rp,rp),((0,1),-rp,rp)]); b=box[str(q)]
            for L in (LMINq,Uq):
                t=tq*(Uq+mu-L)
                for xs in b['x']:
                    for ys in b['y']:
                        dx=q_(xs)*L/Tq+t-ref[q][0]; dy=q_(ys)*L/Tq+t-ref[q][1]
                        for (a,lo,hi) in rw:
                            val=a[0]*dx+a[1]*dy
                            if not ((lo<=val) is True and (val<=hi) is True): good=False
            if not good: break
        if good: return True,'tau='+tau
    return False,'position'
if __name__=='__main__':
    d=json.load(open(sys.argv[1])); ok,why=check(d['box'],d['chart'])
    print(json.dumps(dict(name=d.get('name'),handover=ok,why=why))); sys.exit(0 if ok else 1)
