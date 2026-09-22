"""Decimal/constant audit for SOLUTION.tex Section 6 (structure). Exact where possible; mpmath at 60 digits for transcendental checks.
Every printed decimal in the new section is recomputed here from its definition; mismatches are reported."""
import re, mpmath as mp
from fractions import Fraction as F
mp.mp.dps=60
tex=open('SOLUTION.tex').read()
i=tex.find('\\section{What every packing below'); j=tex.find('\\section{Why this method cannot reach the optimum}')
sec=tex[i:j]
L0=F(11689,2500); s=F(3937,4000); d=L0-4*s; g=L0-4; D=s+d; W=F(121,100)
w=lambda t: mp.cos(t)+mp.sin(t); deg=lambda x: mp.mpf(x)*mp.pi/180
ok=True
def chk(name,cond,val=""):
    global ok; ok&=bool(cond); print(("  + " if cond else "  ! FAIL ")+name, val)
def present(sn,label=None):
    chk(f"'{sn}' present in Section 6", sn in sec)
# five-chain
v=2+3/w(deg('7.45')); chk("printed lower bound 4.675658464 <= exact 2+3/w(7.45deg) (DIRECTION)", mp.mpf('4.675658464')<=v, mp.nstr(v,14)); present('4.675658464'); chk("old rounded-up 4.675658465 must be ABSENT", '4.675658465' not in sec)
chk("2+3/w(7.45deg) > 11689/2500", v>mp.mpf(11689)/2500, mp.nstr(v-mp.mpf(11689)/2500,4)); present('5.8\\cdot10^{-5}')
chk("2+3/w(7.46deg) < L0", 2+3/w(deg('7.46'))<mp.mpf(11689)/2500)
chk("1+4/w vs 2+3/w: gain 1-1/w >0 at 7.45", (2+3/w(deg('7.45')))-(1+4/w(deg('7.45')))>0)
k1=2+2/w(deg('11.7'))+1/w(mp.mpf(1)/64); chk("K1: printed 4.676767 <= exact (DIRECTION) and > L0", mp.mpf('4.676767')<=k1 and k1>mp.mpf(11689)/2500, mp.nstr(k1,12)); present('4.676767')
band=w(deg(6))+1/w(deg(6))+3/w(deg('7.7')); chk("band [6,7.7]: printed 4.675666 <= exact (DIRECTION) and > L0", mp.mpf('4.675666')<=band and band>mp.mpf(11689)/2500, mp.nstr(band,12)); present('4.675666')
# two tilts
ell=lambda t: w(t)-mp.sin(2*t)
chk("ell(1/64) >= 1548095/1572864", ell(mp.mpf(1)/64)>=mp.mpf(1548095)/1572864, mp.nstr(ell(mp.mpf(1)/64),12)); present('1548095'); present('1572864')
chk("1548095/1572864 - 3937/4000 = 451/196608000", F(1548095,1572864)-s==F(451,196608000)); present('451/196608000')
chk("L0/5 = 11689/12500 < 3937/4000", L0/5==F(11689,12500) and F(11689,12500)<s); present('11689/12500')
chk("7071^2 = 49999041 < 50000000", 7071**2==49999041 and 2*5000**2==50000000); present('49999041')
thr=(2*mp.mpf(11689)/2500-4-mp.sqrt(2))/4; chk("(2L0-4-sqrt2)/4 = 0.98424661..", abs(thr-mp.mpf('0.98424661'))<1e-8, mp.nstr(thr,12)); present('0.98424661')
dmax=mp.findroot(lambda t: ell(t)-thr, 0.0156); chk("delta_max printed 0.8958548 is an UPPER bound claim ('cannot be pushed above'): printed >= exact (DIRECTION)", mp.mpf('0.8958548')>=mp.degrees(dmax)-mp.mpf('1e-7') , mp.nstr(mp.degrees(dmax),12)); present('0.8958548')
chk("1/64 rad = 0.89525 deg", abs(mp.degrees(mp.mpf(1)/64)-mp.mpf('0.8952465'))<1e-7); present('0.89525')
# fifteen-core
chk("(gamma+d)^2<2 with gamma+d=7071/5000", g+d==F(7071,5000) and (g+d)**2<2); present('34457}{20000'); present('3693}{5000'); present('1689}{2500')
f0=W-g*(W*W-1); chk("f0 = 22411351/25000000", f0==F(22411351,25000000)); present('22411351/25000000')
chk("2f0-D = 437863/6250000 > 0", 2*f0-D==F(437863,6250000) and 2*f0-D>0); present('437863/6250000')
chk("1/W-(D-f0) = 152221/3025000000 > 0", 1/W-(D-f0)==F(152221,3025000000)); present('152221/3025000000')
chk("margin 152221/3025000000 ~ 5.0e-5", abs(float(F(152221,3025000000))-5.03e-5)<1e-6); present('5.0\\cdot10^{-5}')
ang=mp.degrees(mp.asin(mp.mpf(121)/(100*mp.sqrt(2)))-mp.pi/4); chk("printed 13.8259955 <= exact angle (DIRECTION)", mp.mpf('13.8259955')<=ang, mp.nstr(ang,13)); present('13.8259955'); chk("'13.826^' (rounded up) ABSENT from Section 6", '13.826^' not in sec); chk("'13.8259^' <= exact", mp.mpf('13.8259')<=ang)
Wstar=mp.findroot(lambda x: (x-mp.mpf(g.numerator)/g.denominator*(x*x-1))+1/x-mp.mpf(D.numerator)/D.denominator, 1.21); chk("W*-1.21 < 4e-5", 0<Wstar-mp.mpf('1.21')<4e-5, mp.nstr(Wstar,12)); present('4\\cdot10^{-5}')
axis=3/mp.sqrt(2)-mp.mpf(g.numerator)/g.denominator-(2*mp.mpf(D.numerator)/D.denominator-2); chk("axis partner margin 3/sqrt2-gamma-(2D-2) > 2e-5", axis>2e-5, mp.nstr(axis,6)); present('2\\cdot10^{-5}')
chk("2 gamma > 1", 2*g>1); chk("sqrt2-gamma > d", mp.sqrt(2)-mp.mpf(g.numerator)/g.denominator>mp.mpf(d.numerator)/d.denominator)
chk("chord sum 511433/400000 > gamma", F(511433,400000)>g); present('511433/400000'); present('59/20')
chk("4s<L0<5s, 4<L0<5", 4*s<L0<5*s and 4<L0<5)
print("\nRESULT:", "no inconsistencies found in Section 6" if ok else "INCONSISTENCIES FOUND")

# ---- additions 22 Sep 20:40: SC1 and FF1 constants (direction-checked) ----
print("\n--- SC1 / FF1 ---")
chk("SC1 cor(a) identity f(1041/1000)+q-gamma-D = 571691/2500000000", (F(1041,1000)-g*(F(1041,1000)**2-1))+F(141421356,10**8)-g-D==F(571691,2500000000)); present('571691/2500000000')
chk("SC1 cor(b) identity 2f(6311/5000)-D = 2727731/31250000000", 2*(F(6311,5000)-g*(F(6311,5000)**2-1))-D==F(2727731,31250000000)); present('2727731/31250000000')
a240=mp.degrees(mp.asin(mp.mpf(1041)/(1000*mp.sqrt(2)))-mp.pi/4); chk("printed 2.40 <= exact angle for w=1041/1000 (DIRECTION)", mp.mpf('2.40')<=a240, mp.nstr(a240,10))
a1819=mp.degrees(mp.asin(mp.mpf(6311)/(5000*mp.sqrt(2)))-mp.pi/4); chk("printed 18.19 <= exact angle for w=6311/5000 (DIRECTION)", mp.mpf('18.19')<=a1819, mp.nstr(a1819,10)); present('18.19^'); present('2.40^')
chk("L0-2-2s = 7071/10000 and 2*7071^2 = 99998082 < 10^8", L0-2-2*s==F(7071,10000) and 2*7071**2==99998082<10**8); present('99998082')
chk("q=141421356/10^8 < sqrt2", F(141421356,10**8)**2<2)
chk("2 gamma > 1 (f decreasing)", 2*g>1)
# FF1 at delta=1/64, b=8 deg with exact-ish sigma,bmin (lower enclosures)
sig=1/w(mp.mpf(1)/64); bmin=1/w(deg(8)); rho=mp.mpf(11689)/2500-4*sig; z=w(deg(8))/2-rho*mp.sin(deg(8))*mp.cos(deg(8))
chk("FF1 (C1) 2+sigma+2bmin > L0", 2+sig+2*bmin>mp.mpf(11689)/2500)
chk("FF1 (C2) 5 sigma > L0 and rho > 1/2", 5*sig>mp.mpf(11689)/2500 and rho>0.5)
chk("FF1 sigma >= bmin", sig>=bmin)
pmin={2:1+bmin/2,3:1+3*bmin/2,4:1+5*bmin/2}; pmax={2:mp.mpf(11689)/2500-1-5*bmin/2,3:mp.mpf(11689)/2500-1-3*bmin/2,4:mp.mpf(11689)/2500-1-bmin/2}
lo=max(mp.mpf(11689)/2500-1-3*sig, max(pmax[k+1]-z-k*sig for k in (1,2,3))); hi=min(sig, min(pmin[k+1]+z-k*sig for k in (1,2,3)))
chk("FF1 (C3) window nonempty at b=8 deg, width ~1.1e-3", hi>lo and abs((hi-lo)-mp.mpf('1.08e-3'))<2e-4, mp.nstr(hi-lo,6))
def thr(delta_rad):
    def ok(bdeg):
        sig=1/w(delta_rad); bm=1/w(deg(bdeg)); rho=mp.mpf(11689)/2500-4*sig; zz=w(deg(bdeg))/2-rho*mp.sin(deg(bdeg))*mp.cos(deg(bdeg))
        pmn={2:1+bm/2,3:1+3*bm/2,4:1+5*bm/2}; pmx={2:mp.mpf(11689)/2500-1-5*bm/2,3:mp.mpf(11689)/2500-1-3*bm/2,4:mp.mpf(11689)/2500-1-bm/2}
        l=max(mp.mpf(11689)/2500-1-3*sig, max(pmx[k+1]-zz-k*sig for k in (1,2,3))); h=min(sig, min(pmn[k+1]+zz-k*sig for k in (1,2,3)))
        return (2+sig+2*bm>mp.mpf(11689)/2500) and (5*sig>mp.mpf(11689)/2500) and (h>l)
    lo_,hi_=mp.mpf(7),mp.mpf(9)
    for _ in range(60):
        m=(lo_+hi_)/2
        if ok(m): lo_=m
        else: hi_=m
    return lo_
for name,dl,printed in [("1/64",mp.mpf(1)/64,'8.031'),("1/2deg",deg(0.5),'8.141'),("0",mp.mpf(0),'8.289')]:
    th=thr(dl); chk(f"FF1 threshold delta={name}: printed {printed} <= exact threshold (DIRECTION)", mp.mpf(printed)<=th, mp.nstr(th,8)); present(printed+'^')
print("\nRESULT (with SC1/FF1):", "no inconsistencies found" if ok else "INCONSISTENCIES FOUND")
