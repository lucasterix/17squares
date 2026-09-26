#!/usr/bin/env python3
"""Every number printed in preprint.tex must occur in a source (p2-s35-preprint).
Tokens: decimals (d.ddd) and integers with >= 3 digits, after removing TeX thin spaces (\\,) inside digit groups.
Corpus: the four source manuscripts and the S4 remark source (inputs/), the work-package results that the new text
cites, the web-verified facts, the environment versions and the hash table.  Unmatched tokens are written to
build/numbers_report.md for manual review; the exit code is 0 iff every unmatched token is listed in REVIEWED
(tokens checked by hand, with the reason)."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
WS = pathlib.Path("/Users/lucas/Documents/ChatGPT/maths/17squares-solo")
CORPUS_FILES = [ROOT / "inputs" / n for n in ["local_e1_v2.tex", "pocket_theorem_v2.tex", "chain_lemma_v2.tex", "forcing_v2.tex",
                                                  "burns_open.tex", "hmin_exact.log"]] + [
    WS / "phase2/results/p2-s3-tex.md", WS / "phase2/results/p2-s3-repairs.md", WS / "phase2/results/p2-s4-burns-scout.md",
    WS / "phase2/S7/s7-front/RESULT.md", WS / "phase2/S7/s7-front/sources.json", WS / "phase2/S8/s8-kleddamag/STATE.md",
    WS / "phase2/S8/s8-kleddamag/RESULT.md", WS / "phase2/PLAN.md", WS / "phase1/A/LOCAL_E1_ASSEMBLED.md",
    WS / "phase1/HANDOFF.md", WS / "provenance/PROVENANCE_20260926T115006Z.md", WS / "phase1/results/rev-b3-pocket.md",
    ROOT / "web/verified_facts.md", ROOT / "web/environment_versions.txt", ROOT / "build/hash_table.json",
]
REVIEWED = {
    # token: reason (checked by hand)
}
def norm_src(s):
    s = s.replace("\\,", "").replace("{,}", "")
    s = re.sub(r"(?<=\d)[ ,\u202f\u2009](?=\d{3}\b)", "", s)
    s = re.sub(r"(?<=\d)[ ,\u202f\u2009](?=\d{3}\b)", "", s)
    return s
corpus = "\n".join(norm_src(p.read_text(errors="replace")) for p in CORPUS_FILES if p.exists())
pre = (pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "preprint.tex").read_text()
body = re.sub(r"%[^\n]*", "", pre)                     # drop comments
body = re.sub(r"\\(label|ref|eqref|cite|file|path|url)\{[^}]*\}", "", body)
body = re.sub(r"\\texttt\{[0-9a-f]{16,}\}", "", body)  # hashes (checked by the hash tools)
body = body.replace("\\,", "")
tokens = set(re.findall(r"(?<![\w.])\d+\.\d+|(?<![\w.])\d{3,}(?![\w.])", body))
unmatched = sorted(t for t in tokens if t not in corpus)
lines = ["# Numbers report (tools/check_numbers.py)", "", f"distinct numeric tokens: {len(tokens)}", f"not found in corpus: {len(unmatched)}", ""]
bad = []
for t in unmatched:
    r = REVIEWED.get(t)
    lines.append(f"- `{t}`: {r or 'UNREVIEWED'}")
    if not r:
        bad.append(t)
(ROOT / "build" / "numbers_report.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:4])); print("unreviewed:", bad)
sys.exit(1 if bad else 0)
