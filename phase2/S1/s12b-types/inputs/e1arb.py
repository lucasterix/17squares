"""a4b-slot-exact: rigorous arb enclosures of the E1 data (own code, no import of A4).

Source: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json (certified by A1).
Every K-element is a list of ascending rational coefficients c_i, value sum c_i t0^i.  t0 is enclosed by the
exact isolating interval stored in the file (P_t(a) < 0 < P_t(b)); we re-check the sign change here with fmpq.
All poses (x, y, cos, sin) are evaluated as arb balls (prec 256 bits); theta = atan2(sin, cos) in arb.
"""
import json, hashlib
from flint import arb, fmpq, fmpq_poly, ctx

ctx.prec = 256
E1PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
E1SHA = "c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b"

_raw = open(E1PATH, "rb").read()
assert hashlib.sha256(_raw).hexdigest() == E1SHA, "e1_exact.json hash mismatch"
D = json.loads(_raw)


def q(s):
    p, _, r = s.partition("/")
    return fmpq(int(p), int(r) if r else 1)


# --- t0 enclosure from the exact isolating interval, sign change re-checked exactly ---
PT = fmpq_poly(list(reversed([fmpq(c) for c in D["P_t_desc"]])))
ta, tb = q(D["t0_isolating_interval"][0]), q(D["t0_isolating_interval"][1])
assert ta < tb and PT(ta) < 0 < PT(tb), "t0 isolating interval check failed"
T0 = arb((ta + tb) / 2, (tb - ta) / 2)
PL = fmpq_poly(list(reversed([fmpq(c) for c in D["P_L_desc"]])))
ua, ub = q(D["U_isolating_interval"][0]), q(D["U_isolating_interval"][1])
assert ua < ub and PL(ua) * PL(ub) < 0, "U isolating interval check failed"
U = arb((ua + ub) / 2, (ub - ua) / 2)
U_hi = ub          # exact rational upper bound of U
U_lo = ua


def kval(coeffs):
    r = arb(0)
    for c in reversed([q(s) for s in coeffs]):
        r = r * T0 + c
    return r


# consistency: L(t0) from K must lie in the U interval
_Lk = kval(D["K"]["L"])
assert (_Lk - U).contains(0) and _Lk.overlaps(U)

SQ = []   # per square: dict(x, y, c, s, th)  (arb)
for rec in D["squares"]:
    x, y = kval(rec["x"]), kval(rec["y"])
    c, s = kval(rec["cos"]), kval(rec["sin"])
    th = arb.atan2(s, c)
    assert (c * c + s * s - 1).contains(0)
    SQ.append(dict(x=x, y=y, c=c, s=s, th=th))
assert len(SQ) == 17

CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
NONCORE = [2, 4, 9, 13]
TH_B = SQ[0]["th"]          # block angle (squares 0,3,4,5,8,13)
TH_7 = SQ[7]["th"]


def fl(a):
    return float(a.mid())


if __name__ == "__main__":
    print("t0 =", T0.str(30), " U =", U.str(30))
    print("theta_B deg =", (TH_B * 180 / arb.pi()).str(15), " theta_7 deg =", (TH_7 * 180 / arb.pi()).str(15))
    for i, r in enumerate(SQ):
        print(i, r["x"].str(18), r["y"].str(18), (r["th"] * 180 / arb.pi()).str(15),
              "maxrad %.1e" % max(float(r[k].rad()) for k in ("x", "y", "c", "s", "th")))
