import json, math
from fractions import Fraction
D = json.load(open("/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"))
t0 = float(D["t0_float"])
def kv(co):
    r = 0.0
    for c in reversed([Fraction(s) for s in co]):
        r = r * t0 + float(c)
    return r
E = {}
for rec in D["squares"]:
    x, y, c, s = (kv(rec[k]) for k in ("x", "y", "cos", "sin"))
    E[rec["i"]] = (x, y, math.atan2(s, c))
if __name__ == "__main__":
    U = float(str(D["U_float"]).split()[0].strip('['))
    print("U", U, "t0", t0, "thB deg", math.degrees(2*math.atan(t0)))
    for i in range(17):
        x, y, th = E[i]
        print(i, "%.6f %.6f th=%.6f rad (%.4f deg)" % (x, y, th, math.degrees(th)))
    print("keys", D["squares"][0].keys())
