"""a4-lemmas (FLOAT, 80-digit base): explicit genuine 17-square packing near E1 violating the VERTEX shelf row
y(P_{6,2}) >= 1 while satisfying the MIDPOINT row.  Construction (Remark rem:vertexshelf):
 base = E1-family member: Du4=+0.0231613, Du13=+0.0471613 (slides along u_B), square 2 slid by s=0.1, square 9
 axis-parallel slid by 0.1 (flush with 2);  then (1) translate all squares by (0.002,0); (2) rotate square 6 by
 psi=+0.002 about the top-left corner of square 2; (3) translate all squares except 2,6,9 by (0.001,0.001).
 Container side U+0.003."""
import numpy as np
from geom import Z0, U, N, sep_gap, wall_margin, vert
th = Z0[2]; ub = np.array([np.cos(th), np.sin(th)])
z = Z0.copy(); z[-1] = U + 0.003
z[3*4:3*4+2] += 0.0231613*ub; z[3*13:3*13+2] += 0.0471613*ub
s = 0.1; z[3*2] += s; z[3*9] += s
for i in range(N): z[3*i] += 0.002
psi = 0.002; piv = np.array([z[3*2] - 0.5, z[3*2+1] + 0.5])   # top-left corner of square 2
a6 = z[3*6:3*6+2]; R = np.array([[np.cos(psi), -np.sin(psi)], [np.sin(psi), np.cos(psi)]])
z[3*6:3*6+2] = piv + R @ (a6 - piv); z[3*6+2] += psi
for i in range(N):
    if i not in (2, 6, 9): z[3*i] += 0.001; z[3*i+1] += 0.001
mg = min(sep_gap(z, i, j) for i in range(N) for j in range(i+1, N))
wm = min(wall_margin(z, i) for i in range(N))
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
delta = max(max(abs(z[3*i]-Z0[3*i]), abs(z[3*i+1]-Z0[3*i+1]), abs(z[3*i+2]-Z0[3*i+2])) for i in CORE)
y62 = vert(z, 6, 2)[1]; y63 = vert(z, 6, 3)[1]; ym = z[3*6+1] - 0.5*np.cos(z[3*6+2])
print("container side L = U + %.4f ; min pair SAT gap %.3e ; min wall margin %.3e" % (z[-1]-U, mg, wm))
print("core chart distance delta = %.5f" % delta)
print("y(P_{6,2}) = %.7f  (vertex row y>=1: %s) ; y(P_{6,3}) = %.7f ; midpoint y(M6) = %.7f (midpoint row: %s)" % (
      y62, "VIOLATED" if y62 < 1 else "ok", y63, ym, "ok" if ym >= 1 else "VIOLATED"))
ok = mg >= -1e-12 and wm >= -1e-12 and y62 < 1 and ym >= 1
print("RESULT", "COUNTEREXAMPLE CONFIRMED" if ok else "FAILED"); raise SystemExit(0 if ok else 1)
