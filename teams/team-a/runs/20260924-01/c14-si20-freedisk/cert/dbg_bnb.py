import sys, collections
import fd_bnb as B, fd_core as C
from fractions import Fraction as F
P = (F(sys.argv[1]), F(sys.argv[2])); rho = F(sys.argv[3])
m1, m2, s1, s2 = sys.argv[4].split(",")
T = (C.Tilt(F(m1), F(m1), int(s1)), C.Tilt(F(m2), F(m2), int(s2)))
g = B.Gen(P, rho, T, {"aa"}, max_nodes=int(sys.argv[5]))
seq = collections.Counter(); path_log = []
old_run = B.Gen.run
def run(self, box=None, chosen=None, used=None, depth=0):
    if len(path_log) < 60:
        path_log.append((depth, sorted(used) if used else []))
    r = old_run(self, box, chosen, used, depth)
    if "b" in r:
        seq[(r["b"], sum(1 for c in r["ch"] if "d" not in c))] += 1
    return r
B.Gen.run = run
try:
    g.run(); print("CERT", g.nodes)
except TimeoutError:
    print("BUDGET")
except ValueError as e:
    print("OPEN", e)
for d, u in path_log[:25]: print(d, u)
print(seq.most_common(20))
