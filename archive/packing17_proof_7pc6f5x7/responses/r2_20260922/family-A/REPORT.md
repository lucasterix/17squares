# Family A — Phase-order geometry (checkpoint)

Status: STARTED 2026-09-22. Nothing proved yet.

Task: for an individually feasible extra square Q of class (k,r): prove or refute
  k <= 1  =>  sup S(Q) = s,    k >= 2  =>  inf S(Q) = d.

Scale: L = V = 11689/2500, s = 3937/4000, d = V - 4s = 3693/5000, gamma = V - 4 = 1689/2500.

## Checkpoint 1 (float discovery, not proof)
Random search + pattern search over (tilt, x_c, y_c) for a class-(1,r) square with sup F_x < 2s
finds POSITIVE slack ~1.6e-4 at tilt ~43.4 deg, x_c~1.468, y_c~3.445, r=3 (and mirror r=0).
Binding constraints identified by hand: the two edges parallel to u=(cos t, sin t) must pass
between P1=(s, 3+gamma) [outside upper-left edge] and P2=(1+gamma, 3s) [outside lower-right edge].
Feasible iff  sin t*(1+gamma-s) + cos t*(3+gamma-3s) >= 1.   Note (1+gamma-s)+(3+gamma-3s)=gamma+d<sqrt2
(so 45 deg FAILS by 1.36e-5), but (1+gamma-s)^2+(3+gamma-3s)^2 = 1.000477 > 1, so tilts near
arctan((1+gamma-s)/(3+gamma-3s)) ~ 43.7 deg SUCCEED. Frame (21/29,20/29) gives margin 2.3e-4.
k=0 (and k=3 by reflection): PROVED below (F_x contains the open superlevel interval of vertical
chords > gamma, of length f_gamma > d, whose right end is >= 1 > s).
