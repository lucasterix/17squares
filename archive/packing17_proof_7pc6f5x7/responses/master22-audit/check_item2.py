import sympy as sp, mpmath as mp, itertools, random
mp.mp.dps=50
a,b,t=sp.symbols('a b t',positive=True)

# p(a,b) for 0<a<=b<=pi/4  (same sign representatives)
p = (1+sp.cos(b-a)+sp.sin(b-a))/(2*(sp.cos(b)+sp.sin(b)))
dp = sp.simplify(sp.diff(p,b))
claim = 2*sp.sin(a)-(sp.cos(b)-sp.sin(b))
# sign(dp) == sign(claim):  dp * (positive) == claim * (positive)?
ratio = sp.simplify(dp/claim)
print("dp/[2 sin a-(cos b-sin b)] =", ratio)
print("is ratio positive on (0,pi/4]^2? sample:",
      [float(ratio.subs({a:x,b:y})) for x,y in [(0.1,0.2),(0.3,0.7),(0.01,0.78),(0.78,0.78)]])
print("d/db of claim =", sp.simplify(sp.diff(claim,b)))   # sin b + cos b > 0

# endpoint values
print("p(a,a) =", sp.simplify(p.subs(b,a)))
print("p(a,pi/4) =", sp.simplify(sp.expand_trig(p.subs(b,sp.pi/4))))

# delta_star
U = mp.mpf('4.6755300936045509516341112704831466487671')
q = (U-1)/4
print("\nq =", q, " 1/q =", 1/q, " in (1,sqrt2):", 1<1/q<mp.sqrt(2))
ds = mp.asin(1/(q*mp.sqrt(2)))-mp.pi/4
print("delta_* =", ds, "rad =", ds*180/mp.pi, "deg ; w(delta_*)=", mp.cos(ds)+mp.sin(ds), " 1/q=",1/q)
print("second endpoint bound (1+1/sqrt2)/2 =", (1+1/mp.sqrt(2))/2, " < q:", (1+1/mp.sqrt(2))/2<q)
qlo=(mp.mpf('4.6755')-1)/4; print("q_lo from U>4.6755:", qlo, ">0.85356:", qlo>(1+1/mp.sqrt(2))/2)

# brute force: max over a in (ds,pi/4], b in [a,pi/4] of p  -- must be < q
def pf(x,y): return (1+mp.cos(y-x)+mp.sin(y-x))/(2*(mp.cos(y)+mp.sin(y)))
mx=0; arg=None
N=1200
for i in range(N+1):
    x = ds + (mp.pi/4-ds)*i/N
    for j in range(N+1):
        y = x + (mp.pi/4-x)*j/N
        v=pf(x,y)
        if v>mx: mx=v; arg=(x,y)
print("sup_{a>delta_*} p (grid, heuristic) =", mx, " at", arg, " < q:", mx<q)
print("  (endpoint a->delta_*, b=a gives 1/w(delta_*) = q exactly)")

# m x n domination inequality, exhaustive over integer grids and normals
print("\nm x n domination: check c/m+s/n >= (c+s)/4 for all m<=n, mn<=16, c>=s>=0")
bad=[]
for m in range(1,17):
    for n in range(m,17):
        if m*n>16: continue
        for _ in range(4000):
            th=random.uniform(0,mp.pi/2); c=abs(mp.cos(th)); s=abs(mp.sin(th))
            if c<s: c,s=s,c
            if c/m+s/n - (c+s)/4 < -1e-30: bad.append((m,n,float(c),float(s)))
print(" grids tested:", [(m,n) for m in range(1,17) for n in range(m,17) if m*n<=16])
print(" violations:", bad[:5], "count", len(bad))
# also the identity
c,s,mm,nn=sp.symbols('c s m n')
print(" identity check:", sp.simplify(c/mm+s/nn-(c+s)/4 - ((c-s)*(1/mm-sp.Rational(1,4))+s*(1/mm+1/nn-sp.Rational(1,2)))))
