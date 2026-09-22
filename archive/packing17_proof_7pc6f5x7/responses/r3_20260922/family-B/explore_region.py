"""FLOAT EXPLORATION ONLY (for the eye). Surviving same-cell region of TA1:
F = f(t1)+f(t2) > D  and  slack := D - F/2 - p_min >= 0,  p_min = (1+cos(y-x)+sin(y-x))/(2 w(y)), x<=y."""
import math
V = 11689/2500; s = 3937/4000; d = V-4*s; gam = V-4; D = s+d
def w(t): return math.cos(t)+math.sin(t)
def f(t): 
    ww = w(t); return ww - gam*(ww*ww-1)
def pmin(x,y):
    # x<=y unsigned tilts; min over signs attained at same sign: W(y-x)
    return (1+math.cos(y-x)+math.sin(y-x))/(2*w(y))
best = None; pts=[]
N=900
for i in range(N+1):
    x = (math.pi/4)*i/N
    for j in range(i, N+1):
        y = (math.pi/4)*j/N
        F = f(x)+f(y)
        if F <= D: continue
        sl = D - F/2 - pmin(x,y)
        if sl >= 0:
            pts.append((sl,x,y))
            if best is None or sl > best[0]: best=(sl,x,y)
print("D=",D,"gamma=",gam,"d=",d)
print("surviving grid points:", len(pts), "of", (N+1)*(N+2)//2)
print("max slack", best[0], "at tilts deg", math.degrees(best[1]), math.degrees(best[2]))
xs=[math.degrees(p[1]) for p in pts]; ys=[math.degrees(p[2]) for p in pts]
print("t1 range deg", min(xs), max(xs)); print("t2 range deg", min(ys), max(ys))
# also the t1>=1/64 restriction
pts2=[p for p in pts if p[1]>=1/64]
if pts2:
    b2=max(pts2); print("with t1>=1/64: max slack",b2[0],"at",math.degrees(b2[1]),math.degrees(b2[2]))
    print("t1 range deg", min(math.degrees(p[1]) for p in pts2), max(math.degrees(p[1]) for p in pts2))
    print("t2 range deg", min(math.degrees(p[2]) for p in pts2), max(math.degrees(p[2]) for p in pts2))
# losses: gamma*sin(2t1)/2 and gamma*sin(2t2)/2
for sl,x,y in sorted(pts, reverse=True)[:5]:
    print(f"slack {sl:.6f} t1={math.degrees(x):.3f} t2={math.degrees(y):.3f} loss1={gam*math.sin(2*x)/2:.5f} loss2={gam*math.sin(2*y)/2:.5f} f1={f(x):.5f} f2={f(y):.5f} F-D={f(x)+f(y)-D:.5f}")
