#!/usr/bin/env python3
"""Assemble preprint.tex from the fragments in ../src (p2-s35-preprint).  Single-file output for arXiv.
Fails if the result is not pure ASCII or still contains project status tags or internal placeholders."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
ORDER = [
    "00_preamble.tex", "01_abstract.tex", "02a_intro_problem.tex", "le_intro.tex", "02b_intro_rest.tex",
    "03_methods.tex", "03b_partI.tex", "le_math.tex",
    "04_partII.tex", "ch_main.tex", "ch_numerics.tex", "04b_forcing_head.tex", "fo_setting.tex", "fo_octagon.tex",
    "fo_e1word.tex", "pk_main.tex", "pk_burns.tex", "pk_scope.tex",
    "05_partIII.tex", "06a_certs_head.tex", "le_indep.tex", "le_datatable.tex", "06b_certs_partII.tex", "pk_repro.tex",
    "06c_certs_kleddamag.tex", "06d_certs_hashes.tex", "hash_rows.tex", "06e_certs_end.tex",
    "07_ai.tex", "08_data.tex", "09_end.tex",
]
parts = []
for name in ORDER:
    t = (SRC / name).read_text(encoding="ascii")
    parts.append("%%%%%% fragment %s\n" % name + t.rstrip("\n") + "\n")
out = "\n".join(parts)
out, n_conj = re.subn(r"(\\begin\{conjecture\}[^\n]*?)\\CONJ(\\ )?", r"\1", out)
print("conjecture tags removed:", n_conj)
problems = []
if any(ord(ch) > 127 for ch in out):
    problems.append("non-ASCII characters")
for pat in [r"\\st\{", r"\\lab\{", "BEWIESEN", "VERIFIZIERT", "VERMUTUNG", "WIDERLEGT", r"\bOFFEN\b", r"\bFLOAT\b(?!\\_)", "/Users/"]:
    for m in re.finditer(pat, out):
        line = out.count("\n", 0, m.start()) + 1
        problems.append(f"{pat} at line {line}")
allow_placeholder = "--allow-placeholders" in sys.argv
if not allow_placeholder and "PLACEHOLDER" in out:
    problems.append("PLACEHOLDER left")
(ROOT / "preprint.tex").write_text(out, encoding="ascii")
print("preprint.tex:", len(out.splitlines()), "lines")
for p in problems:
    print("PROBLEM:", p)
sys.exit(1 if problems else 0)
