"""DISCOVERY ONLY: why do random switch squares fail their atoms?"""
import sys, os, random, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fractions import Fraction as Fr
import jlp as J, myR
S,D,V=J.S,J.D,J.V
random.seed(1)
cnt=collections.Counter()
for trial in range(3000):
    m = Fr(random.randint(0, 8000), 100000); sg=random.choice((1,-1)); j=random.choice((0,1))
    aval = Fr(random.randint(int(D*10000), int(S*10000)), 10000)
    f = J.f_of_w(J.w_of(m)); w=J.w_of(m)
    cx = (S, S+aval) if j==0 else (2*S+aval, 3*S+D)
    if cx[1]-cx[0] < f: cnt['short']+=1; continue
    x = cx[0]+f/2 + (cx[1]-cx[0]-f)*Fr(random.randint(0,1000),1000)
    y = S+f/2 + (S+D-f)*Fr(random.randint(0,1000),1000)
    Vx = myR.vertices((x,y),(J.c_of(m), sg*J.a_of(m)))
    if any(not (0<=p[0]<=V and 0<=p[1]<=V) for p in Vx): cnt['container']+=1; continue
    a=[D,D,aval,S,S]
    knots=(sorted({p[0] for p in Vx}), sorted({p[1] for p in Vx}))
    fail=None
    for axis,k,lo,hi,kind in myR.pieces_for(1,a,S,D):
        if kind!='full' or not lo<hi: continue
        cuts=sorted({lo,hi}|{t for t in knots[axis] if lo<t<hi})
        for p,q in zip(cuts,cuts[1:]):
            ch=myR.chord_limits(Vx,axis,p,q)
            if ch is None: continue
            if myR.gap_signed(ch,J.G)>0: fail=(axis,k); break
        if fail: break
    cnt[str(fail)]+=1
print(cnt)
