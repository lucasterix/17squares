# Adversary exact arithmetic checks (Fraction only). Geometry is analytic (see REPORT.txt).
from fractions import Fraction as F
ok=True
def chk(name,c):
    global ok; ok=ok and c; print(("PASS " if c else "FAIL ")+name)
L0=F(23099,5000); V=F(11689,2500)
t=lambda L: 32-2*(L-1)**2
chk("threshold(L0)=144852398/25000000 in (5,6)", t(L0)==F(144852398,25000000) and 5<t(L0)<6)
chk("threshold(V) in (4,5]", 4<t(V)<=5)
chk("(L0-1)^2>13 (so 1+sqrt13<L0)", (L0-1)**2>13)
chk("(L0-1)^2>23/2", (L0-1)**2>F(23,2))
# fan bounds with |xy|^2<=2: b=3:1, b=4:2, b=5: 1+1+(1/2)(2sqrt2)(sqrt2)=4
for b,K in [(3,1),(4,2),(5,4)]:
    chk(f"b={b}: |K|+b/2+1={K+F(b,2)+1}<17", K+F(b,2)+1<17)
g=lambda b: F(b*b,6)+F(b,2)+1
chk("g(8)=47/3<17", g(8)==F(47,3)<17)
chk("g increasing b=1..20", all(g(b)<g(b+1) for b in range(1,20)))
chk("g(9)>=17 (bound does not exclude b=9)", g(9)>=17)
# unconditional (no H): 17 discs r=1/2 in K+B(1/2): 17pi/4 <= |K|+per/2+pi/4
pl,pu=F(31415,10000),F(31416,10000); s2u=F(14143,10000)
chk("sqrt2<14143/10000", s2u**2>2); 
chk("b<=5 SB unconditional: 4+5*s2u/2+pu/4 < 17*pl/4", 4+5*s2u/2+pu/4 < 17*pl/4)
print("ALL ADVERSARY CHECKS PASS" if ok else "SOME CHECK FAILED")
