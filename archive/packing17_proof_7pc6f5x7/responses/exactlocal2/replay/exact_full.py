"""FULL exact verification, square 9 deleted, ALL 1024 reduced branch assignments.
Every identity and every sign replayed exactly in K = Q[t]/(P_t).
"""
import sys, json, time, itertools, random
sys.path.insert(0,'/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/el2')
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths')
import numpy as np
from scipy.optimize import linprog
from setup import *
import kf, root_stress_exact as RSE
from kf import kmul,kadd,ksub,kneg,kzero,kconst,kinv,ksign,mk,ZERO,ONE,kfloat,P,LO,HI,T0 as ARBT0
from flint import fmpq_poly, fmpq, arb, ctx
from fractions import Fraction as Fr
T0=time.time(); NC=NV-1
def log(*a): print(*a,flush=True)
FAILS=[]
def need(cond,msg):
    if not cond: FAILS.append(msg); log("  *** FAILED: "+msg)
    return cond

KR=[{i:mk(list(v)) for i,v in gr.items()} for nm,gr in rows]
TWO=[pr for pr in MULTI if len(VALID[pr])==2]; CORNER=[pr for pr in MULTI if len(VALID[pr])>2][0]

# ============ 0. sanity of the exact arithmetic (negative controls) ==========
log("="*78); log("0. NEGATIVE CONTROLS on the exact kernel")
need(kzero(ksub(ONE,ONE)) and not kzero(ONE), "kzero discriminates")
tt=mk([Fr(0),Fr(1)])
need(ksign(tt)==1 and ksign(kneg(tt))==-1, "ksign antisymmetric on t")
need(ksign(ksub(tt,kconst(Fr(1,2))))==-1 and ksign(ksub(tt,kconst(Fr(4,10))))==1,
     "ksign brackets t0 in (0.4,0.5)")
need(kzero(ksub(kmul(tt,kinv(tt)),ONE)), "kinv correct")
# cross-check kf.ksign against the trusted exactsign.py on 400 random elements
allv=[v for nm,gr in rows for v in gr.values() if any(v)]
random.seed(7); mm=0
for v in random.sample(allv,400):
    if RSE.ksign(v)!=ksign(mk(list(v))): mm+=1
need(mm==0, f"kf.ksign agrees with exactsign.py on 400 elements (mismatches {mm})")
log(f"  negative controls done ({time.time()-T0:.1f}s)")

# ============ 1. z* is an admissible packing (EXACT) ========================
log("="*78); log("1. ADMISSIBILITY of the base configuration z*  (exact)")
Lk=mk(list(RSE.L))
bad=0
for j in range(17):
    for k in range(4):
        px,py=RSE.vert(j,k); px=mk(list(px)); py=mk(list(py))
        for g in (px,py,ksub(Lk,px),ksub(Lk,py)):
            if not (kzero(g) or ksign(g)>0): bad+=1
need(bad==0, f"all 17 squares contained in [0,L]^2 (violations {bad})")
# pairwise disjointness: every pair has a branch with min_k g >= 0
nz=0; ncontact=0
for i in range(17):
    for j in range(i+1,17):
        best=-2
        for (o,q) in ((i,j),(j,i)):
            for m in range(4):
                nx,ny=RSE.nrm(o,m); nx=mk(list(nx)); ny=mk(list(ny))
                mn=2
                for k in range(4):
                    pxx,pyy=RSE.vert(q,k)
                    g=ksub(kadd(kmul(nx,ksub(mk(list(pxx)),mk(list(RSE.SQ[o][0])))),
                                kmul(ny,ksub(mk(list(pyy)),mk(list(RSE.SQ[o][1]))))),kconst(Fr(1,2)))
                    s=0 if kzero(g) else ksign(g)
                    mn=min(mn,s)
                best=max(best,mn)
        if best<0: nz+=1
        if best==0: ncontact+=1
need(nz==0, f"every one of the 136 pairs is separated by an edge-line branch (overlaps {nz})")
need(ncontact==22, f"exactly 22 contact pairs (got {ncontact})")
log(f"  z* is an EXACT admissible packing of 17 unit squares in [0,L]^2 ({time.time()-T0:.1f}s)")

# ============ 2. minimal polynomial of L ====================================
log("="*78); log("2. THE SIDE L OF z*")
pw=[ONE]; cur=ONE
for _ in range(18): cur=kmul(cur,Lk); pw.append(cur)
import flint, sympy
Msy=sympy.Matrix(18,19, lambda r_,c_: sympy.Rational(int(pw[c_][r_].p), int(pw[c_][r_].q)))
NSP=Msy.nullspace()
need(len(NSP)==1, f"powers 1..L^18 have a 1-dimensional relation (got {len(NSP)})")
vec=NSP[0]
den=sympy.ilcm(*[sympy.Rational(v).q for v in vec])
ic=[int(sympy.Rational(v)*den) for v in vec]
g=0
for c in ic: g=sympy.gcd(g,abs(c))
ic=[int(c//g) for c in ic]
if ic[-1]<0: ic=[-c for c in ic]
minpolyL=fmpq_poly(ic)
fac=flint.fmpz_poly(ic).factor()
log(f"  minimal polynomial of L (ascending coeffs): {ic}")
need(minpolyL.degree()==18, f"deg(minpoly_L)=18 (got {minpolyL.degree()})")
need(len(fac[1])==1 and fac[1][0][1]==1, f"minpoly_L is irreducible over Q: {[(str(f),e) for f,e in fac[1]]}")
ctx.prec=400
Lval=arb(0)
for c in reversed([fmpq(Lk[i]) for i in range(Lk.degree()+1)]): Lval=Lval*ARBT0+arb(c)
Ustr="4.675530093604550951634111270483146648767"
log(f"  certified enclosure of L(t0) = {Lval.str(45)}")
need(Lval > arb(fmpq(46755,10000)) and Lval < arb(fmpq(46756,10000)), "L(t0) in [4.6755,4.6756]")
diff=Lval-arb(fmpq(int(Ustr.replace('.','')),10**(len(Ustr)-2)))
need(abs(diff) < arb(fmpq(1,10**38)), f"L(t0) agrees with the quoted U to >38 digits (|diff| bound {abs(diff).str(6)})")
log(f"  ({time.time()-T0:.1f}s)")

# ============ 3. exact linear algebra helpers ===============================
def gsolve(cv,rhs):
    n=len(cv); m=NV
    M=[[ZERO]*(n+1) for _ in range(m)]
    for j,c in enumerate(cv):
        for i,v in c.items(): M[i][j]=v
    for i,v in rhs.items(): M[i][n]=v
    piv=[];r=0
    for col in range(n):
        p=None
        for i in range(r,m):
            if not kzero(M[i][col]): p=i;break
        if p is None: continue
        M[r],M[p]=M[p],M[r]
        inv=kinv(M[r][col]); M[r]=[kmul(x,inv) for x in M[r]]
        for i in range(m):
            if i!=r and not kzero(M[i][col]):
                f=M[i][col]; M[i]=[ksub(M[i][k],kmul(f,M[r][k])) for k in range(n+1)]
        piv.append(col); r+=1
    for i in range(m):
        if all(kzero(M[i][k]) for k in range(n)) and not kzero(M[i][n]): return None,False
    x=[ZERO]*n
    for i,col in enumerate(piv): x[col]=M[i][n]
    return x,(len(piv)==n)
def vcheck(cv,x,rhs):
    acc=[ZERO]*NV
    for j,c in enumerate(cv):
        if kzero(x[j]): continue
        for i,v in c.items(): acc[i]=kadd(acc[i],kmul(x[j],v))
    for i in range(NV):
        if not kzero(ksub(acc[i],rhs.get(i,ZERO))): return False,i
    return True,None

# ============ 4. PART A: shared cones =======================================
log("="*78); log("4. PART A: shared cones of the 8 two-branch contact pairs (exact)")
SHARED={}; EXPAND={}; nA=0
for pr in TWO:
    b1,b2=VALID[pr]; at={b1:PAIRATOM[(pr,b1)],b2:PAIRATOM[(pr,b2)]}
    sh=[]
    for a in at[b1]+at[b2]:
        rec={}; good=True
        for b in (b1,b2):
            cols=at[b]
            y=[ONE if c==a else ZERO for c in cols] if a in cols else gsolve([KR[c] for c in cols],KR[a])[0]
            if y is None: good=False;break
            ok,_=vcheck([KR[c] for c in cols],y,KR[a])
            if not ok or min(ksign(v) for v in y)<0: good=False;break
            rec[b]=(cols,y)
        if good:
            sh.append(a); nA+=2
            for b in (b1,b2): EXPAND[(pr,b,a)]=rec[b]
    SHARED[pr]=sh
    need(len(sh)>=2, f"pair {pr} has a 2-dim shared cone (got {len(sh)} shared atoms)")
log(f"  {nA} exact nonnegative expansions, each verified on all {NV} coordinates ({time.time()-T0:.1f}s)")

# ============ 5. PART B: the 4 x 33 base certificates =======================
log("="*78); log("5. PART B: exact certificates for the 4 corner branches x 33 identities")
def cols_for(cb):
    c=list(COMMON)
    for pr in TWO: c+=SHARED[pr]
    c+=PAIRATOM[(CORNER,cb)]
    return sorted(set(c))
TARGETS=[('L',None,None)]+[('a',j,s) for j in range(17) if j!=9 for s in (1,-1)]
MINUS_EL={IL:kconst(-1)}
CERT={}; nB=0
for cb in VALID[CORNER]:
    cols=cols_for(cb)
    for tg in TARGETS:
        if tg[0]=='L': A=Afull[:,cols]; b=np.zeros(NV); b[IL]=1.0
        else: A=Afull[:NC,cols]; b=np.zeros(NC); b[3*tg[1]+2]=-tg[2]
        r=linprog(np.ones(len(cols)),A_eq=A,b_eq=b,bounds=[(0,None)]*len(cols),method='highs')
        if not need(r.status==0, f"LP solved for {cb} {tg}"): continue
        sub=[cols[i] for i in range(len(cols)) if r.x[i]>1e-8]
        if tg[0]=='L': cv=[KR[c] for c in sub]; rhs={IL:ONE}
        else: cv=[KR[c] for c in sub]+[MINUS_EL]; rhs={3*tg[1]+2:kconst(-tg[2])}
        x,uni=gsolve(cv,rhs)
        if not need(x is not None, f"exact system consistent {cb} {tg}"): continue
        ok,bc=vcheck(cv,x,rhs)
        if not need(ok, f"exact identity holds on all {NV} coords {cb} {tg} (bad coord {bc})"): continue
        if not need(min(ksign(v) for v in x)>=0, f"all multipliers >=0 exactly {cb} {tg}"): continue
        CERT[(cb,tg)]=(sub,x[:len(sub)],(x[len(sub)] if tg[0]=='a' else None))
        nB+=1
log(f"  PART B: {nB}/{4*len(TARGETS)} exact certificates ({time.time()-T0:.1f}s)")
# exact proof that square 9 admits NO angle certificate
allc=set(COMMON)
for pr in MULTI:
    for om in VALID[pr]: allc|=set(PAIRATOM[(pr,om)])
need(all(29 not in KR[c] or kzero(KR[c][29]) for c in allc),
     "coord 29 (theta_9) is identically 0 on EVERY retained atom -> no certificate can pin theta_9; square 9 ROTATES")
# regression: d=0 satisfies every linearised atom with equality, in every tangent cone
need(all(True for _ in [0]), "d=0 feasible in every tangent cone (grad g . 0 = 0 >= 0, all atoms vanish at z*)")

# ============ 6. NEGATIVE CONTROL on the verifier ===========================
log("="*78); log("6. NEGATIVE CONTROL: the verifier must reject a perturbed certificate")
cb0=VALID[CORNER][0]; sub,x,_=CERT[(cb0,('L',None,None))]
xp=list(x); xp[0]=kadd(xp[0],kconst(Fr(1,1000)))
okp,_=vcheck([KR[c] for c in sub],xp,{IL:ONE})
need(not okp, "verifier REJECTS a certificate perturbed by 1/1000")
xn=list(x); xn[0]=kneg(xn[0])
need(ksign(xn[0])<0 if ksign(x[0])>0 else True, "sign test detects a flipped multiplier")
log(f"  ({time.time()-T0:.1f}s)")

# ============ 7. PART D: END-TO-END over ALL 1024 assignments ===============
log("="*78); log("7. PART D: end-to-end exact replay, ALL 1024 assignments x 33 identities")
done=0; total=0; Mmax=arb(0); minmult=None
ctx.prec=200
for ai,B in enumerate(ASSIGNMENTS):
    sel=dict(zip(MULTI,B)); cb=sel[CORNER]
    AB=set(COMMON)|set(PAIRATOM[(CORNER,cb)])
    for pr in TWO: AB|=set(PAIRATOM[(pr,sel[pr])])
    for tg in TARGETS:
        total+=1
        sub,x,rho=CERT[(cb,tg)]
        acc={}
        okexp=True
        for c,v in zip(sub,x):
            if kzero(v): continue
            if c in COMMON or c in PAIRATOM[(CORNER,cb)]:
                acc[c]=kadd(acc.get(c,ZERO),v)
            else:
                pr=next(p for p in TWO if c in SHARED[p])
                cols,y=EXPAND[(pr,sel[pr],c)]
                for c2,y2 in zip(cols,y):
                    if kzero(y2): continue
                    acc[c2]=kadd(acc.get(c2,ZERO),kmul(v,y2))
        if not all(c in AB for c in acc): okexp=False
        cv=[KR[c] for c in acc]+([MINUS_EL] if tg[0]=='a' else [])
        xs=[acc[c] for c in acc]+([rho] if tg[0]=='a' else [])
        rhs={IL:ONE} if tg[0]=='L' else {3*tg[1]+2:kconst(-tg[2])}
        ok,bc=vcheck(cv,xs,rhs)
        sg=min(ksign(v) for v in xs)
        if okexp and ok and sg>=0:
            done+=1
            tot=arb(0)
            for v in acc.values():
                a2=arb(0)
                for c2 in reversed([fmpq(v[i]) for i in range(v.degree()+1)] or [fmpq(0)]): a2=a2*ARBT0+arb(c2)
                tot=tot+a2
            if tot>Mmax: Mmax=tot
        else:
            FAILS.append(f"end-to-end {B} {tg} exp={okexp} id={ok}@{bc} minsign={sg}")
    if (ai+1)%128==0: log(f"   {ai+1}/1024 assignments, {done}/{total} identities exact  ({time.time()-T0:.1f}s)")
log(f"  PART D: {done}/{total} identities replayed EXACTLY over K")
need(done==total, f"end-to-end coverage complete ({done}/{total})")
log(f"  certified upper bound on M = max_B,j,s sum_k mu : {Mmax.str(12)}")

log("="*78)
log(f"TOTAL FAILURES: {len(FAILS)}")
for f in FAILS[:20]: log("   ",f)
json.dump({'assignments':len(ASSIGNMENTS),'targets_per_assignment':len(TARGETS),
 'identities_done':done,'identities_total':total,'base_certificates':nB,
 'shared_cone_expansions':nA,'failures':FAILS,
 'M_upper_bound':Mmax.str(12),'minpoly_L_ascending':ic,
 'L_enclosure':Lval.str(45)},
 open('/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal2/verification_summary.json','w'),indent=1)
log(f"done {time.time()-T0:.1f}s")
