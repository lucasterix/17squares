"""xa_negctl.py -- adversary's negative controls and sharpness witnesses (xaudit-rd-area).  Own code.

 N1  For W_T8.28 at tilt <= 8.28 deg and W10_T9.0 at tilt <= 9 deg: a float search (DISCOVERY only)
     locates a near-minimiser of I_W over centres; the square is then rebuilt with an EXACT rational
     rotation of unsigned tilt <= T (checked exactly against a rigorous lower bound of tan T) and its
     I_W is evaluated EXACTLY.  Output: an exact witness value I_W(Q) with theta_cert <= I_W(Q) < theta_neg.
     So theta_neg is false (a certifier must FAIL there), and the certified theta is within
     (I_W(Q) - theta_cert) of optimal for that weight.
 N2  xa_bb.py negative-control jobs (xa_jobs_neg.txt, coarse size limits) must FAIL at theta_neg.
Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 xa_negctl.py
        PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 xa_bb.py xa_jobs_neg.txt 2 out_neg
"""
import json, os, math
from fractions import Fraction as Fr
from xa_kernel import S, O, Weight, green_integral, load_weight_json, PI_LO
from xa_tanbounds import tan_lower

HERE = os.path.dirname(os.path.abspath(__file__))

def square(z, c, sn):
    x0, y0 = z
    return [(x0 + (x * c - y * sn) / 2, y0 + (x * sn + y * c) / 2) for (x, y) in ((1, -1), (1, 1), (-1, 1), (-1, -1))]

def fsq(x, y, t):
    c, s = math.cos(t), math.sin(t)
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))]

def witness(wfile, T, theta_cert, theta_neg):
    W = Weight(load_weight_json(json.load(open(os.path.join(HERE, wfile)))))
    # exact rational rotation with tilt slightly below T
    u = Fr(math.tan(math.radians(float(T)) / 2) * (1 - 1e-9)).limit_denominator(10 ** 8)
    c, sn = (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)
    assert c * c + sn * sn == 1 and 0 <= sn / c <= tan_lower(Fr(T))
    t = math.atan2(float(sn), float(c))
    best = (9.0, None)
    n = 60
    for i in range(n + 1):
        for j in range(n + 1):
            x = float(O) + float(S) / 2 * i / n; y = float(O) + float(S) / 2 * j / n
            v = green_integral(fsq(x, y, t), W, exact=False)
            if v < best[0]:
                best = (v, (x, y))
    (x, y) = best[1]; step = float(S) / (2 * n)
    while step > 1e-7:
        improved = False
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            v = green_integral(fsq(x + dx * step, y + dy * step, t), W, exact=False)
            if v < best[0] - 1e-15:
                best = (v, (x + dx * step, y + dy * step)); x, y = best[1]; improved = True
        if not improved:
            step /= 2
    z = (Fr(x).limit_denominator(10 ** 9), Fr(y).limit_denominator(10 ** 9))
    val = green_integral(square(z, c, sn), W, exact=True)
    ok = theta_cert <= val < theta_neg
    print(f"N1 {wfile}: exact square, tilt {math.degrees(t):.6f} deg <= {T}, centre ({float(z[0]):.6f}, {float(z[1]):.6f}):"
          f" I_W = {float(val):.9f} (exact); certified {float(theta_cert)} <= I_W < {float(theta_neg)}: {ok}")
    return ok, {"weight": wfile, "tilt_deg": math.degrees(t), "u": str(u), "centre": [str(z[0]), str(z[1])],
                "I_W_exact_float": float(val), "theta_cert": str(theta_cert), "theta_neg": str(theta_neg), "ok": ok}

if __name__ == "__main__":
    ok1, r1 = witness("../rd-area/weights/W_T8.28.json", "8.28", Fr(9005, 10000), Fr(912, 1000))
    ok2, r2 = witness("../rd-area/weights/W10_T9.0.json", "9", Fr(8895, 10000), Fr(9, 10))
    json.dump({"N1_W_T8.28": r1, "N1_W10_T9.0": r2, "ok": ok1 and ok2},
              open(os.path.join(HERE, "xa_negctl.json"), "w"), indent=1)
    print("XA_NEGCTL N1:", "ALL OK" if (ok1 and ok2) else "FAILURE")
