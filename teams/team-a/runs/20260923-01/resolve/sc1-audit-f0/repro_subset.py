"""sc1-audit-f0 reproducibility re-run (INFORMATION about the record, not independent geometry).

Runs a byte-identical COPY of sc1-audit's verifier (copy_sc1audit/sc1_exact.py, leaf_replay.py; hashes checked
against the originals by check_evidence.py) on selected certificate cells, writing into repro_out/, and compares
every field except wall-clock 'seconds' with the recorded sc1-audit/out/replay_<mode>_k<k>r<r>.json.
Usage (from this directory): /opt/homebrew/bin/python3 -B repro_subset.py MODE k r [k r ...]
Prints one line per cell: REPRODUCED (all fields equal, incl. the exact rational min margin) or DIFFERS.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'copy_sc1audit'))
sys.dont_write_bytecode = True
import leaf_replay as LR  # the copy
LR.SRC = os.path.join(ROOT, 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B')
LR.OUT = os.path.join(HERE, 'repro_out')
REC = os.path.join(ROOT, 'teams/team-a/runs/20260923-01/sc1-audit/out')
os.makedirs(LR.OUT, exist_ok=True)
mode = sys.argv[1]; toks = ' '.join(sys.argv[2:]).split()
cells = [(int(toks[i]), int(toks[i + 1])) for i in range(0, len(toks), 2)]
allrep = True
for (k, r) in cells:
    name = 'replay_%s_k%dr%d.json' % (mode, k, r)
    if os.path.exists(os.path.join(LR.OUT, name)):     # force a genuine recomputation (run_cell would resume)
        os.remove(os.path.join(LR.OUT, name))
    LR.run_cell(mode, k, r)
    new = json.load(open(os.path.join(LR.OUT, name))); old = json.load(open(os.path.join(REC, name)))
    keys = sorted((set(new) | set(old)) - {'seconds'})
    diff = [x for x in keys if new.get(x) != old.get(x)]
    rep = not diff
    allrep = allrep and rep
    print('%s cell (%d,%d): %s%s' % (mode, k, r, 'REPRODUCED' if rep else 'DIFFERS ', '' if rep else str(diff)), flush=True)
sys.exit(0 if allrep else 1)
