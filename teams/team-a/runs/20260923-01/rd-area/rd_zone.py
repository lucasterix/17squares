"""rd_zone.py -- exact checker for Theorem ZC (zone count) and Corollary RD-EMPTY (RD_AREA.txt).

It verifies, in exact rational arithmetic:
 (Z1) the zone constants for the maximal tilt T: w_T <= w_hi(T), l_T = l_s(w_T) >= l_s(w_hi(T)),
      sigma_T = s + h - l_T <= s + h - l_s(w_hi(T)) and 2 sigma^2 < 1 (one centre per zone cell);
 (Z2) the container condition g(w) = w - s(w^2-1)/2 >= s on [1, w_hi(T)] (g concave, both ends);
 (Z3) the certificate files certs/<name>.json: status PASS, weight sha256 equal to the weight file,
      one common theta, and bins covering [0, T] degrees without gaps;
 (Z4) theta > 8/9, i.e. 17 - 9(1 - theta) > 16.
Usage: python3 rd_zone.py T WEIGHT.json CERT1 [CERT2 ...]
Example (Corollary RD-EMPTY):
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 rd_zone.py 8.28 weights/W_T8.28.json \
      certs/T828_lo.json certs/T828_mid.json certs/T828_hi.json
"""
import sys, json, hashlib
from fractions import Fraction as Fr
from rd_kernel import V, S, D, H, w_hi, tan_lo, tan_hi

def ls(w):   # l_s(w) = w - s (w^2 - 1), decreasing on [1, sqrt 2] since 1 - 2 s w < 0
    return w - S * (w * w - 1)

def g(w):    # (w + l_s(w)) / 2
    return w - S * (w * w - 1) / 2

def main():
    T = Fr(sys.argv[1]); wfn = sys.argv[2]; certs = sys.argv[3:]
    wT = w_hi(T)
    # (Z1)
    lT = ls(wT)
    sigma = S + H - lT
    z1 = (lT > 0) and (2 * sigma * sigma < 1) and (lT / 2 - H > 0)
    print(f"(Z1) w_hi(T) = {float(wT):.12f}, l_s >= {float(lT):.9f}, zone cell side <= {float(sigma):.9f}, "
          f"2 sigma^2 = {float(2*sigma*sigma):.6f} < 1: {z1}")
    print(f"     zone (mod s) contained in ({float(lT/2 - H):.6f}, {float(S - lT/2):.6f})")
    # (Z2)
    z2 = g(Fr(1)) >= S and g(wT) >= S
    print(f"(Z2) g(1) = 1 >= s and g(w_hi(T)) = {float(g(wT)):.9f} >= s = {float(S)}: {z2}")
    # (Z3)
    wsha = hashlib.sha256(open(wfn, "rb").read()).hexdigest()
    thetas = set(); ivals = []; z3 = True
    for fn in certs:
        J = json.load(open(fn))
        ok = (J["status"] == "PASS" and J["weight_sha256"] == wsha and J.get("pin") in (None, [])
              and not J["fails"])
        z3 &= ok
        thetas.add(Fr(J["theta"]))
        ivals.append((Fr(J["a"]), Fr(J["b"])))
        # the stored tangent bounds must be the kernel's outward bounds of the stated degrees
        z3 &= (Fr(J["m1"]) == tan_lo(Fr(J["a"]))) and (Fr(J["m2"]) == tan_hi(Fr(J["b"])))
        print(f"     {fn}: [{J['a']}, {J['b']}] deg, theta {J['theta']}, {J['status']}, leaves {J['leaves']}, ok={ok}")
    ivals.sort()
    cover = ivals[0][0] == 0 and all(ivals[i][1] >= ivals[i + 1][0] for i in range(len(ivals) - 1)) \
        and max(b for a, b in ivals) >= T
    z3 &= cover and len(thetas) == 1
    theta = min(thetas)
    print(f"(Z3) certificates PASS, same weight, one theta = {theta}, cover [0, {T}]: {z3}")
    # (Z4)
    z4 = theta > Fr(8, 9) and 17 - 9 * (1 - theta) > 16
    print(f"(Z4) theta = {float(theta):.6f} > 8/9 = {8/9:.6f}; 17 - 9(1 - theta) = {float(17 - 9*(1-theta)):.6f} > 16: {z4}")
    assert z1 and z2 and z3 and z4
    print(f"ZONE THEOREM CHECK PASS: no packing with L <= V has all unsigned tilts <= {T} deg.")

if __name__ == "__main__":
    main()
