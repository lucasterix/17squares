"""
(a) Re-decide the producer's 245-triple grid with MY kernel and diff against
    producer_sweep_output.txt (their table, captured as data).
(b) Extended coverage map (my own grid) to describe what the family covers:
    for each delta and a, the largest b on a 1/20-degree grid that certifies.
Every verdict is an exact rational certificate check (COMPUTED_RIGOROUS per
grid point); the frontier BETWEEN grid points is only described (COMPUTED).
"""
import re, sys
from fractions import Fraction as F
sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/r2_20260922/audit-typed-cell")
from my_kernel import certify, quantities, eye, floor_den

TARGET = F(11689, 2500)
HERE = "/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/r2_20260922/audit-typed-cell/"

# ---------------- (a) diff against the producer's table ----------------------
rows = []
for line in open(HERE + "producer_sweep_output.txt"):
    m = re.match(r"\s+(\S+)\s+(\S+)\s+(\S+)\s+(PASS|FAIL)\s+([\d.]+)\s*$", line)
    if m:
        rows.append((F(m.group(1)), F(m.group(2)), F(m.group(3)), m.group(4) == "PASS", m.group(5)))
print("producer table rows parsed:", len(rows))
assert len(rows) == 245
agree = 0; disagree = []
mine_pass = 0
for delta, a, b, their_ok, their_bound in rows:
    # producer used the 64-piece subdivision for beta; replay both modes
    Rsub = certify(delta, a, b, TARGET, beta_mode="subdiv", K=64)
    Rend = certify(delta, a, b, TARGET, beta_mode="endpoint")
    my_ok = Rsub["ok"]
    mine_pass += Rend["ok"]
    same_bound = eye(Rsub["bound"], 6) == their_bound
    if my_ok == their_ok and same_bound:
        agree += 1
    else:
        disagree.append((delta, a, b, their_ok, their_bound, my_ok, eye(Rsub["bound"], 6), Rend["ok"]))
print("agree (verdict AND printed 6-digit bound) on %d / 245 ; disagreements: %d" % (agree, len(disagree)))
for d in disagree: print("   DISAGREE:", d)
print("with the endpoint (analytic) beta, PASS count on the same grid = %d (producer: 102)" % mine_pass)
# endpoint-mode passes must be a superset of subdivision-mode passes
for delta, a, b, their_ok, _ in rows:
    if their_ok: assert certify(delta, a, b, TARGET, beta_mode="endpoint")["ok"]
print("every producer PASS also passes in endpoint mode: OK")

# ---------------- (b) extended coverage map ----------------------------------
print()
print("EXTENDED COVERAGE MAP (my grid).  Entry = largest b (step 1/20 deg) with 1+2C1+2C2 >= 11689/2500,")
print("bound shown for that b.  '-' = nothing certifies.  C1,C2 = floor6 of the exact maxima.")
deltas = [F(0), F(1, 4), F(1, 2), F(1), F(3, 2), F(2), F(5, 2), F(3), F(7, 2), F(4), F(9, 2), F(5), F(21, 4), F(53, 10)]
a_list = [F(107, 20), F(11, 2), F(6), F(13, 2), F(7), F(29, 4)]
bs = [F(k, 20) for k in range(107, 153)]      # 5.35 .. 7.60
header = "delta \\ a " + "".join("%12s" % a for a in a_list) + "     also: a=delta+1/20"
print(header)
frontier = {}
for delta in deltas:
    line = "%-9s" % delta
    for a in a_list:
        best = None
        if a > delta:
            for b in bs:
                if b < a: continue
                R = certify(delta, a, b, TARGET, beta_mode="endpoint")
                if R["ok"]: best = (b, R["bound"])
        line += "%12s" % (("%s(%s)" % (best[0], eye(best[1], 4))) if best else "-")
        frontier[(delta, a)] = best
    # narrow band starting just above delta
    a0 = delta + F(1, 20); best = None
    for b in [a0 + F(k, 20) for k in range(0, 60)]:
        if b > F(45) / 2 or b + delta > 45: break
        R = certify(delta, a0, b, TARGET, beta_mode="endpoint")
        if R["ok"]: best = (b, R["bound"])
    line += "     a=%s: b<=%s" % (a0, best[0] if best else "-")
    print(line)

# single-tilt frontier (a=b): largest tau with delta=0 and delta=1/4 on a 1/100 grid
print()
for delta in (F(0), F(1, 4), F(1, 2)):
    best = None
    for k in range(700, 760):
        tau = F(k, 100)
        if tau <= delta: continue
        R = certify(delta, tau, tau, TARGET, beta_mode="endpoint")
        if R["ok"]: best = (tau, R["bound"])
    print("single tilt band a=b=tau, delta=%s: largest tau on 1/100 grid = %s  (bound %s)" % (delta, best[0], eye(best[1], 6)))
# largest delta with ANY certified band (a=b=delta+1/20)
print()
for delta in [F(k, 20) for k in range(96, 110)]:
    a0 = delta + F(1, 20)
    R = certify(delta, a0, a0, TARGET, beta_mode="endpoint")
    print("delta=%s a=b=%s: bound %s  %s" % (delta, a0, eye(R["bound"], 6), "PASS" if R["ok"] else "FAIL"))
