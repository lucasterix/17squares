"""FLOAT DISCOVERY ONLY (not a certificate): grid minimum of the aligned diagonal count
N(rho, u0) = sum_{j=1..6} #{k : |u0 + k rho| <= (D - j)/2}, D = V sqrt2, h = 1."""
import math
V = 11689 / 2500; D = V * math.sqrt(2)
def N(rho, u0):
    t = 0
    for j in range(1, 7):
        a = (D - j) / 2
        t += max(0, math.floor((a - u0) / rho + 1e-12) - math.ceil((-a - u0) / rho - 1e-12) + 1)
    return t
best = (99, None)
for i in range(1, 3001):
    rho = 0.25 + 0.75 * i / 3000
    for k in range(400):
        u0 = rho * k / 400 + 1e-7
        n = N(rho, u0)
        if n < best[0]: best = (n, (rho, u0))
print("float grid min N =", best[0], "at (rho, u0) ~", best[1])
