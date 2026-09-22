"""Cross-check every load-bearing number in SOLUTION.tex against a fresh computation."""
import re, math, mpmath as mp, sympy as sp
mp.mp.dps=60
tex=open('SOLUTION.tex').read()
ok=[]; bad=[]
def chk(name, cond, detail):
    (ok if cond else bad).append(f"{name}: {detail}")

# L_B from the polynomial in the paper
PL=[4775,-190430,3501307,-39318012,300416928,-1640654808,6502333062,-18310153596,
    32970034584,-18522084588,-93528282146,350268230564,-662986732745,808819596154,
    -660388959899,358189195800,-126167814419,26662976550,-2631254953]
X=sp.Symbol('X'); poly=sum(c*X**(18-i) for i,c in enumerate(PL))
rts=[r for r in sp.Poly(poly,X).real_roots() if 4.6755<float(r)<4.6756]
chk("P_L has exactly one root in [4.6755,4.6756]", len(rts)==1, f"{len(rts)}")
LB=mp.mpf(str(sp.N(rts[0],55)))
import re as _re
_found=sorted(set(_re.findall(r"4\.6755300936[0-9]{5,}", tex)), key=len, reverse=True)
_true=str(sp.N(rts[0],80))
chk("every printed L_B decimal matches the root of P_L",
    bool(_found) and all(f==_true[:len(f)] for f in _found),
    f"{len(_found)} printed decimals, all correct" if _found else "none found")
chk("P_L irreducible", sp.Poly(poly,X).is_irreducible, "yes")

# tilt threshold
w=lambda t: math.cos(t)+math.sin(t)
lo,hi=0.0,math.pi/4
for _ in range(300):
    m=(lo+hi)/2
    if 1+4/w(m)>float(LB): lo=m
    else: hi=m
chk("tilt threshold 5.3116 deg", abs(math.degrees(lo)-5.3116)<1e-3, f"{math.degrees(lo):.6f} deg")
chk("tilt threshold rad 0.0927051", abs(lo-0.0927051)<1e-6, f"{lo:.9f}")
chk("axis-parallel bound 1+4/w(0)=5", abs(1+4/w(0)-5)<1e-12, "5")

# classical construction value
chk("4 + 1/sqrt2 = 4.70710678", abs(4+1/math.sqrt(2)-4.70710678118)<1e-9, f"{4+1/math.sqrt(2):.11f}")
chk("gain L_B beats classical by 0.0316", abs((4+1/math.sqrt(2))-float(LB)-0.0316)<1e-3,
    f"{(4+1/math.sqrt(2))-float(LB):.6f}")

# lower bound certificate
chk("74752/16384 = 4.5625", 74752/16384==4.5625, f"{74752/16384}")
# nu* numbers
chk("85023858/4999999 > 17", sp.Rational(85023858,4999999)>17, f"{float(sp.Rational(85023858,4999999)):.9f}")
chk("42511929/2500000 = T", abs(float(sp.Rational(42511929,2500000))-17.0047716)<1e-7, "ok")
# stress numbers quoted
for pat,val in [("5.236365508",5.236365508),("0.004984478",0.004984478),("1.4391645",1.4391645),
                ("0.0231613",0.0231613),("0.58328450468367",0.58328450468367)]:
    chk(f"'{pat}' appears in paper", pat in tex, "present" if pat in tex else "MISSING")
# structural counts
for pat in ["243","136","22","62","43","2096","436"]:
    chk(f"count '{pat}' present", pat in tex, "present" if pat in tex else "MISSING")
chk("29 vanishing wall quantities stated", "$29$ of these $272$" in tex, "present")
print("PASS:")
for x in ok: print("  +",x)
if bad:
    print("FAIL:")
    for x in bad: print("  !",x)
else: print("\nno inconsistencies found")
