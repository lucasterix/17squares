"""COMPUTED (eye only): compare lem:chord's superlevel-interval length f_g(t)=w-g*sin2t with a
direct vertical-chord computation of a rotated unit square, and confirm the interval is centred
and strictly inside the projection. Also confirm the chord >= 1 on the centred ell(t)-interval."""
import math, random
def chord(t, x):
    # square centre 0, edge dirs u=(cos t, sin t), v=(-sin t, cos t); vertical line at x
    c, s_ = math.cos(t), math.sin(t)
    lo, hi = -1e9, 1e9
    # |x c + y s| <= 1/2 ; |-x s + y c| <= 1/2
    if s_ > 1e-15:
        lo = max(lo, (-0.5 - x*c)/s_); hi = min(hi, (0.5 - x*c)/s_)
    else:
        if abs(x) > 0.5: return 0.0
    lo = max(lo, (-0.5 + x*s_)/c); hi = min(hi, (0.5 + x*s_)/c)
    return max(0.0, hi - lo)
random.seed(1)
maxerr = 0.0
for _ in range(2000):
    t = random.uniform(1e-6, math.pi/4)
    g = random.uniform(0, 0.999)
    w = math.cos(t) + math.sin(t)
    f = w - g*math.sin(2*t)
    # endpoints of the claimed open interval
    e = f/2
    # just inside: chord > g ; just outside: chord < g  (when f < w, i.e. g sin2t > 0)
    eps = 1e-7
    inside = chord(t, e - eps) > g and chord(t, -e + eps) > g
    outside = chord(t, e + eps) < g and chord(t, -e - eps) < g
    strictly_in_proj = e < w/2
    if not (inside and outside and strictly_in_proj):
        maxerr += 1
    # ell interval: chord >= 1 on (-(ell)/2, ell/2)
    ell = w - math.sin(2*t)
    if chord(t, ell/2 - eps) < 1 - 1e-9: maxerr += 1
    if chord(t, 0) < 1 - 1e-12: maxerr += 1
print("chord-profile numeric mismatches:", maxerr, "of 2000 (0 expected)")
# t = pi/4 exact triangle check: f_g = sqrt2 - g
t = math.pi/4; g = 0.6756
print(" t=pi/4: f_g =", math.sqrt(2) - g, " chord at +-(f/2 - 1e-7):", chord(t, (math.sqrt(2)-g)/2 - 1e-7))
print("CHORD_NUMERIC_DONE")
