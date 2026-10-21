"""mkselect.py -- shard const-0 helper (information only): writes --select lists
for c14x_run.py.  sel_easy.json = every labelled pair multiset of si 3 and 20
except the 12 known-hard same-hole pairs; sel_hard.json = those 12 (as multisets)."""
import itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
import c14x_tile as TT
sts = TT.load_structures()
hard = {(3, "0101"), (20, "0101"), (20, "0202")}
easy, hardl = [], []
for si in (3, 20):
    regs = R.labeled_regions(sts[si])
    for rs in itertools.combinations_with_replacement(regs, 2):
        codes = [R.reg_code(r) for r in rs]
        ent = [si, [list(r) for r in rs]]
        if codes[0] == codes[1] and (si, codes[0]) in hard:
            hardl.append(ent)
        else:
            easy.append(ent)
json.dump(easy, open(os.path.join(HERE, "sel_easy.json"), "w"))
json.dump(hardl, open(os.path.join(HERE, "sel_hard.json"), "w"))
print(len(easy), len(hardl))
