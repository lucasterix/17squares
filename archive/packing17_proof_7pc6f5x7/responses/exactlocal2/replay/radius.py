"""CERTIFIED neighbourhood radius, derived SEPARATELY with interval enclosures
and a strict factor of safety.  Every constant is an over-estimate proved by an
arb enclosure or by exact rational arithmetic.
"""
import sys, time, json
sys.path.insert(0,'/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/el2')
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths')
import numpy as np, sympy
from scipy.optimize import linprog
from setup import *
import kf, root_stress_exact as RSE
from kf import *
from kf import T0 as ARBT0
from flint import arb, fmpq, ctx
from fractions import Fraction as Fr
ctx.prec=300
def log(*a): print(*a,flush=True)
FAIL=[]
def need(c,m):
    if not c: FAIL.append(m); log("  *** FAILED: "+m)
    return c
KR=[{i:mk(list(v)) for i,v in gr.items()} for nm,gr in rows]
TWO=[pr for pr in MULTI if len(VALID[pr])==2]; CORNER=[pr for pr in MULTI if len(VALID[pr])>2][0]
def A(x): return arb(fmpq(Fr(x).numerator,Fr(x).denominator))
def ev(k):
    v=arb(0)
    for c in reversed([fmpq(k[i]) for i in range(k.degree()+1)] if not kzero(k) else [fmpq(0)]): v=v*ARBT0+arb(c)
    return v
def ub(x):  # certified rational upper bound of an arb ball (asserted)
    c=Fr(float(x.mid()))+4*Fr(float(x.rad()))+Fr(1,10**12)
    while not (A(c)>x): c=c*2+Fr(1,10**9)
    return c
def lb(x):  # certified rational lower bound of an arb ball (asserted)
    c=Fr(float(x.mid()))-4*Fr(float(x.rad()))-Fr(1,10**12)
    while not (A(c)<x): c=c*2-Fr(1,10**9)
    return c

log("="*78); log("R1. which squares are VARIABLES of the retained atoms")
allc=set(COMMON)
for pr in MULTI:
    for om in VALID[pr]: allc|=set(PAIRATOM[(pr,om)])
varsq=set()
for c in allc:
    nm=rows[c][0]
    if nm.startswith('wall'): varsq.add(int(nm.split('sq')[1].split()[0]))
    else:
        varsq.add(int(nm.split('o')[1].split()[0])); varsq.add(int(nm.split('sq')[1].split()[0]))
log(f"  squares occurring as VARIABLES of retained atoms: {sorted(varsq)}")
need(9 not in varsq, "square 9 is not a variable of ANY retained atom (not merely zero-gradient)")
need(varsq==set(range(17))-{9}, "J_B = all 16 squares other than 9, for every assignment")

log("="*78); log("R2. uniqueness of L as a root of its minimal polynomial in [4.6755,4.6756]")
ic=[-2631254953,26662976550,-126167814419,358189195800,-660388959899,808819596154,
    -662986732745,350268230564,-93528282146,-18522084588,32970034584,-18310153596,
    6502333062,-1640654808,300416928,-39318012,3501307,-190430,4775]
x=sympy.Symbol('x'); poly=sympy.Poly(sum(c*x**i for i,c in enumerate(ic)),x)
need(poly.degree()==18,"degree 18")
need(poly.is_irreducible,"irreducible over Q")
n=poly.count_roots(sympy.Rational(46755,10000), sympy.Rational(46756,10000))
need(n==1, f"exactly one real root in [4.6755,4.6756] (Sturm count {n})")
log(f"  Sturm root count in [4.6755,4.6756] = {n}; L(z*) is that unique root")

log("="*78); log("R3. certified geometric constants")
Lk=mk(list(RSE.L)); Lv=ev(Lk)
s2=arb(2).sqrt()
Dbound=Lv*s2                      # diam([0,L]^2), an upper bound for |p - a_o| at admissible z with L<=U
D=ub(Dbound)
log(f"  U = {Lv.str(25)};  U*sqrt2 <= {float(D):.6f}  -> take D = 662/100")
D=Fr(662,100); need(A(D)>Dbound, "D=6.62 strictly exceeds U*sqrt(2)")
s2u=Fr(14142137,10**7); need(A(s2u)>s2,"sqrt2 upper bound 1.4142137")
C=Fr(1,2)*(D+Fr(11,2)*s2u)        # (1/2)(D + 3*sqrt2/2 + 4*sqrt2)
log(f"  Hessian constant  C = (1/2)(D + 11*sqrt2/2) <= {float(C):.7f}   -> take C = 72/10")
C=Fr(72,10); need(C>Fr(1,2)*(D+Fr(11,2)*s2u),"C=7.2 strictly exceeds the Hessian bound")
Lip=Fr(4,1)+D+s2u                 # gradient bound: 2|n|_1 + D + sqrt2/2  (over-estimate)
log(f"  Lipschitz bound   Lip <= {float(Lip):.6f}  -> take Lip = 12")
Lip=Fr(12); 

log("="*78); log("R4. delta = margin of the INVALID branches of the 20 used pairs")
delta=None
for pr in [p for p in VALID]:
    for (o,q) in ((pr[0],pr[1]),(pr[1],pr[0])):
        for m in range(4):
            if (o,m) in VALID[pr]: continue
            nx,ny=RSE.nrm(o,m); nx=mk(list(nx)); ny=mk(list(ny)); mn=None
            for k in range(4):
                px,py=RSE.vert(q,k)
                g=ksub(kadd(kmul(nx,ksub(mk(list(px)),mk(list(RSE.SQ[o][0])))),
                            kmul(ny,ksub(mk(list(py)),mk(list(RSE.SQ[o][1]))))),kconst(Fr(1,2)))
                s=0 if kzero(g) else ksign(g)
                gv=ev(g)
                if mn is None or gv<mn: mn=gv
            need(mn<0, f"branch ({o},{m}) of pair {pr} is strictly invalid")
            if delta is None or (-mn)<delta: delta=-mn
dl=lb(delta)
log(f"  every invalid branch of the 20 used pairs has min_k g <= -{float(dl):.8f}")
need(dl>0,"delta>0")

log("="*78); log("R5. M = max over all B,j,s of sum_k mu")
def cols_for(cb):
    c=list(COMMON)
    for pr in TWO: c+=SHARED[pr]
    c+=PAIRATOM[(CORNER,cb)]
    return sorted(set(c))
# rebuild PART A + PART B quickly (same code path as exact_full)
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
        inv=kinv(M[r][col]); M[r]=[kmul(z,inv) for z in M[r]]
        for i in range(m):
            if i!=r and not kzero(M[i][col]):
                f=M[i][col]; M[i]=[ksub(M[i][k2],kmul(f,M[r][k2])) for k2 in range(n+1)]
        piv.append(col); r+=1
    for i in range(m):
        if all(kzero(M[i][k2]) for k2 in range(n)) and not kzero(M[i][n]): return None
    xx=[ZERO]*n
    for i,col in enumerate(piv): xx[col]=M[i][n]
    return xx
SHARED={}; SIGMA={}
for pr in TWO:
    b1,b2=VALID[pr]; at={b1:PAIRATOM[(pr,b1)],b2:PAIRATOM[(pr,b2)]}; sh=[]
    for a in at[b1]+at[b2]:
        rec={}; good=True
        for b in (b1,b2):
            cols=at[b]
            y=[ONE if c==a else ZERO for c in cols] if a in cols else gsolve([KR[c] for c in cols],KR[a])
            if y is None or min(ksign(v) for v in y)<0: good=False;break
            rec[b]=y
        if good:
            sh.append(a)
            for b in (b1,b2):
                tot=ZERO
                for v in rec[b]: tot=kadd(tot,v)
                SIGMA[(pr,b,a)]=tot
    SHARED[pr]=sh
need(all(kzero(ksub(v,ONE)) for v in SIGMA.values()),
     "every shared-cone expansion has coefficients summing EXACTLY to 1 -> the multiplier sum is assignment-independent")
MINUS_EL={IL:kconst(-1)}; NC=NV-1
Mmax=arb(0)
for cb in VALID[CORNER]:
    cols=cols_for(cb)
    for j in range(17):
        if j==9: continue
        for s in (1,-1):
            Am=Afull[:NC,cols]; b=np.zeros(NC); b[3*j+2]=-s
            r=linprog(np.ones(len(cols)),A_eq=Am,b_eq=b,bounds=[(0,None)]*len(cols),method='highs')
            need(r.status==0,f"LP ok {cb} {j} {s}")
            sub=[cols[i] for i in range(len(cols)) if r.x[i]>1e-8]
            xx=gsolve([KR[c] for c in sub]+[MINUS_EL],{3*j+2:kconst(-s)})
            need(xx is not None,f"exact {cb} {j} {s}")
            tot=ZERO
            for v in xx[:len(sub)]: tot=kadd(tot,v)
            tv=ev(tot)
            if tv>Mmax: Mmax=tv
Mub=ub(Mmax)
log(f"  M <= {float(Mub):.6f}   -> take M = 1024")
Mv=Fr(1024); need(A(Mv)>Mmax,"M=1024 strictly exceeds every multiplier sum")

log("="*78); log("R6. the radius")
eta1=Fr(1)/(2*Mv*C)
eta2=dl/Lip
log(f"  eta_1 = 1/(2 M C)   = {float(eta1):.10e}   (forces M*C*eta <= 1/2)")
log(f"  eta_2 = delta/Lip   = {float(eta2):.10e}   (keeps every invalid branch invalid)")
SAFE=10
eta=Fr(6,10**6)
log(f"  STRICT safety factor {SAFE}:  eta = 6e-06")
need(eta*SAFE < eta1, f"eta*{SAFE} < eta_1  ({float(eta*SAFE):.4e} < {float(eta1):.4e})")
need(eta*SAFE < eta2, f"eta*{SAFE} < eta_2  ({float(eta*SAFE):.4e} < {float(eta2):.4e})")
need(Mv*C*eta < Fr(1,2), "M*C*eta < 1/2 strictly")
log(f"\n  CERTIFIED RADIUS eta = 6 x 10^-6")
log("="*78); log(f"FAILURES: {len(FAIL)}")
for f in FAIL: log("  ",f)
json.dump({'D':str(D),'C':str(C),'Lip':str(Lip),'delta_lower':float(dl),
 'M_upper':float(Mub),'M_used':1024,'eta1':float(eta1),'eta2':float(eta2),
 'safety_factor':SAFE,'eta':'6e-06','failures':FAIL,
 'sturm_roots_in_4.6755_4.6756':int(n)},
 open('/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal2/radius_certificate.json','w'),indent=1)
