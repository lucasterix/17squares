"""whatif.py (information only): open 3-multisets of SI remaining if the pair combos of the
given --select file were all complete (decoupled closure).  usage: whatif.py SI SELFILE"""
import itertools, json, sys
import plan as P, c14x_run as R
si = int(sys.argv[1]); sel = json.load(open(sys.argv[2]))
assume = set(tuple(tuple(r) for r in x[1]) for x in sel if x[0] == si)
cells, openc, tr = P.analyse(si)
left = [t for t in tr if not any((t[a], t[b]) in assume for a, b in ((0, 1), (0, 2), (1, 2)))]
for t in left: print(" ".join(R.reg_code(c) for c in t))
print(len(left), "left")
