#!/usr/bin/env python3
"""writes MANIFEST.json: SHA-256 and size of every file in this directory (except MANIFEST.json itself)."""
import os, json, hashlib, time
ROOT = os.path.dirname(os.path.abspath(__file__))
DESC = {
 'b3/check_tree_v2.py': 'B3 checker version 2 (mode-correct W, pinned domain/R_loc/modes/sha256, mpmath.iv endpoint trig, validity side conditions)',
 'b3/neg_controls_v2.py': 'negative controls for check_tree_v2 (tamper T3, perturbed struts, W1-only / synthetic W, feasible boxes)',
 'b3/trig_sanity.py': 'sanity check of the rigorous endpoint trig enclosures against arb and numpy',
 'b3/run_all_v2.sh': 'full replay of the 7 trees with check_tree_v2 (theorem mode)',
 'b3/run_final_controls.sh': 'final runs: controls, then the 7 trees, with the final code',
 'b3/runs/final_status.txt': 'exit codes of the final runs (all as required)',
 'b3/runs/final_code_sha256.txt': 'SHA-256 of check_tree_v2.py and neg_controls_v2.py used for the final runs',
 'b3/runs/v2_exitcodes.txt': 'exit codes of the 7 theorem-mode tree verifications (final code)',
 'b3/runs/neg_controls_v2_feasible_wsyn.json': 'final feasible-box and synthetic-W controls (all behave)',
 'b3/runs/neg_controls_v2_tamper_w_perturbed.json': 'final tamper, W1-only and perturbed-strut controls (all behave)',
 'REPAIRS.md': 'repair table issue -> location -> old -> new -> verified how',
 'RESULT.md': 'structured result of p2-s3-repairs',
 'STATE.md': 'state / log of p2-s3-repairs',
 'tex/pocket_theorem_v2.tex': 'pocket theorem, version 2 (review rev-b3-pocket repairs)',
 'tex/chain_lemma_v2.tex': 'layered-chain lemma, version 2 (review rev-b1-b4 repairs, B1 part)',
 'tex/forcing_v2.tex': 'chain forcing, version 2 (review rev-b1-b4 repairs, B4 part)',
 'tex/pocket_theorem_v2.pdf': 'compiled with tectonic (exit 0)', 'tex/chain_lemma_v2.pdf': 'compiled with tectonic (exit 0)',
 'tex/forcing_v2.pdf': 'compiled with tectonic (exit 0)',
 'b3/runs/drafts/draft1_neg_controls_all.log': 'DRAFT run (superseded): pre-fix controls; NC fail boxes wrongly assumed feasible, perturbed-B3 W used closed forms (1232)',
 'b3/runs/drafts/draft1_neg_controls_all.json': 'DRAFT run (superseded), summary of the above',
 'b3/runs/drafts/draft3_neg_controls_feasible_wsyn.log': 'DRAFT run (superseded): random feasible NT poses flagged because F (f>U, nothing to prove) was not excluded',
}
out = {'generated': time.strftime('%Y-%m-%d %H:%M:%S %Z'), 'label': 'p2-s3-repairs', 'files': {}}
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d != '__pycache__']
    for f in sorted(fn):
        full = os.path.join(dp, f); rel = os.path.relpath(full, ROOT)
        if rel == 'MANIFEST.json': continue
        h = hashlib.sha256(open(full, 'rb').read()).hexdigest()
        out['files'][rel] = dict(sha256=h, bytes=os.path.getsize(full), **({'description': DESC[rel]} if rel in DESC else {}))
json.dump(out, open(os.path.join(ROOT, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
print(len(out['files']), 'files')
