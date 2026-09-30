"""VERIFIZIERT-EXAKT membership of the stored EXACT family members in a SEMI-Burns ball (default SB-rec).
For each exact member (fa-nearpack shadows, e3 band/census/mirror configurations) with L - T < DLMAX:
float gauge -> (g, labelling, beta*); exact D4 image and relabelling; certificate JSON (cert/members/*.json);
path A here (Fraction containment + SAT, Fraction chart rows, arb angles) and path B = verify_ub_arb.main.
usage: member_cert.py rp ra b0 b1 [DLMAX]"""
import sys, json, math, ast, os, numpy as np
from fractions import Fraction as Fr
import flint
from gauge import pocket_spec, gauge
import verify_ub as A
import verify_ub_arb as B
T=4.675530093604551
P2='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2'; E3=P2+'/E2/e3-burns-rim/runs/'
def members(dlmax):
    out=[]
    for fn in ('burns_f10c4_exact.json','burns_f11c3_exact.json'):
        d=json.load(open(P2+'/F/fa-nearpack/'+fn)); out.append((fn.split('_exact')[0],Fr(d['L']),[[Fr(s[k]) for k in ('x','y','cos','sin')] for s in d['squares']]))
    for fn,tag in (('conf_band_f10c4.jsonl','band10'),('conf_band_f11c3.jsonl','band11'),('conf_f10c4.jsonl','cen10'),('conf_f11c3r1.jsonl','cen11'),('conf_mirror_surv5.jsonl','mirror')):
        for k,l in enumerate(open(E3+fn)):
            d=json.loads(l); sq=d['squares']; sq=ast.literal_eval(sq) if isinstance(sq,str) else sq
            out.append(('%s_%03d'%(tag,k),Fr(d['L']),[[Fr(v) for v in s[:4]] for s in sq]))
    return [m for m in out if float(m[1])-T<dlmax]
def d4x(S,L,g):
    R=[]
    for (x,y,c,s) in S:
        if g==0: R.append((x,y,c,s))
        elif g==1: R.append((L-x,y,c,-s))
        elif g==2: R.append((x,L-y,c,-s))
        elif g==3: R.append((L-x,L-y,c,s))
        elif g==4: R.append((y,x,c,-s))
        elif g==5: R.append((L-y,x,c,s))
        elif g==6: R.append((y,L-x,c,s))
        else: R.append((L-y,L-x,c,-s))
    return R
def pathA(S,L,ch,beta_deg):
    ok_cont=all(0<=v[0]<=L and 0<=v[1]<=L for s in S for v in A.verts(s))
    ok_sep=all(A.separated(S[i],S[j]) for i in range(17) for j in range(i+1,17))
    R=A.ref(); rp=Fr(ch['rp']).limit_denominator(10**9)+Fr(1,10**8); ra=math.radians(ch['ra_deg'])+1e-8
    raf=math.radians(ch['raf_deg'])+1e-8 if ch.get('raf_deg') else ra
    c14,s14=R[14][2],R[14][3]; u=(c14,s14); v=(-s14,c14)
    sl={14:(u,v,ch['s14']),4:(v,u,ch['s4']),16:((Fr(1),Fr(0)),(Fr(0),Fr(1)),ch['s16'])}
    ok_pos=True
    for q in (3,14,11,10,16,13,9,4):
        dx=S[q][0]-R[q][0]; dy=S[q][1]-R[q][1]
        if q in sl:
            a,b,(sa,sb)=sl[q]; ta=a[0]*dx+a[1]*dy; tb=b[0]*dx+b[1]*dy
            ok_pos&=(Fr(sa).limit_denominator(10**6)-rp<=ta<=Fr(sb).limit_denominator(10**6)+rp) and (-rp<=tb<=rp)
        else: ok_pos&=(abs(dx)<=rp and abs(dy)<=rp)
    beta=flint.arb(math.radians(beta_deg)); b0,b1=(math.radians(b) for b in ch['beta_deg'])
    dth={q:A.wrap(A.arb_angle(S[q][2],S[q][3])-A.arb_angle(R[q][2],R[q][3])) for q in (3,14,11,10,16,13,9,4)}
    ok_ang=all(bool(abs(dth[q]-beta)<=ra) for q in (14,11,10,4)) and all(bool(abs(dth[q])<=raf) for q in (3,16,13,9)) and b0<=math.radians(beta_deg)<=b1
    return ok_cont and ok_sep and ok_pos and ok_ang, (ok_cont,ok_sep,ok_pos,ok_ang)
if __name__=='__main__':
    rp,ra,b0,b1=(float(x) for x in sys.argv[1:5]); dlmax=float(sys.argv[5]) if len(sys.argv)>5 else 0.01
    ch=dict(rp=rp,ra_deg=ra,raf_deg=None,beta_deg=[b0,b1],s14=[-0.15,0.05],s4=[-0.26,0.05],s16=[-0.08,0.05])
    sp=pocket_spec(beta=(math.radians(b0),math.radians(b1)))
    os.makedirs('../cert/members_SBcore',exist_ok=True); nA=nB=n=0; bad=[]
    for name,L,S in members(dlmax):
        Pf=[(float(x),float(y),math.atan2(float(s),float(c))) for (x,y,c,s) in S]
        lam,g,m,beta,pv,av=gauge(Pf,float(L),sp,rp,math.radians(ra))
        Sg=d4x(S,L,g); core=sp['core']; lab=[None]*17; used=set()
        for i,q in enumerate(core): lab[q]=Sg[m[i]]; used.add(m[i])
        rest=[j for j in range(17) if j not in used]; k=0
        for q in range(17):
            if lab[q] is None: lab[q]=Sg[rest[k]]; k+=1
        # beta hint: midpoint of the feasible float window (lam computed with the gauge's beta)
        bdeg=math.degrees(beta)
        okA,parts=pathA(lab,L,ch,bdeg)
        cf='../cert/members_SBcore/%s.json'%name
        json.dump(dict(name=name,Lprime=str(L),chart=ch,squares=[[str(a) for a in s] for s in lab],beta_hint_deg=bdeg,gauge_float=lam),open(cf,'w'))
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()): okB=B.main(cf)
        n+=1; nA+=okA; nB+=okB
        if not (okA and okB): bad.append((name,float(L)-T,lam,parts,okB))
    print('members (L-T<%g): %d  pathA ok: %d  pathB ok: %d'%(dlmax,n,nA,nB))
    for b in bad[:10]: print('  FAIL',b)
    sys.exit(0 if (nA==n and nB==n and n>0) else 1)
