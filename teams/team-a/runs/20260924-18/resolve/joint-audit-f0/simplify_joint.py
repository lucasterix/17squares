"""Standalone reproduction of the joint-model simplification rule (R4 repair).

Resolver joint-audit-f0, Team A run 20260924-18.  Own code; imports nothing
from the producer package.  Exact Fraction arithmetic only.

Rule (the coreline rule of research/master/coreline-ceiling-20260924/simplify.py,
applied to the joint-model raw witness):
    factor = (2337/500) / L_raw
    x, y  -> nearest integer to (coordinate * factor * 10^9), divided by 10^9
    cos, sin, near_indices, sigma, note unchanged;  L -> '2337/500'
The script asserts that no coordinate is an exact rounding tie, so the tie rule
(half-even in Python's Fraction.__round__) is immaterial.

This step is PROVENANCE ONLY.  The certificate (JOINT_CEILING.tex table ==
WITNESS_SIMPLE.json) is verified directly on the simplified data; its truth does
not depend on how those data were obtained.

Usage (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260924-18/resolve/joint-audit-f0/simplify_joint.py
        [--input RAW.json] [--output OUT.json]
Default input: git show 7acccd2:research/master/joint-model-20260924/WITNESS.json.
Default output: SIMPLIFIED_WITNESS.json next to this script.  Never run with -O.
"""
from fractions import Fraction as Fr
from pathlib import Path
import json
import subprocess
import sys

if not __debug__:
    raise SystemExit("refusing to run under python -O")

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
PIN = "7acccd2"
RAW = "research/master/joint-model-20260924/WITNESS.json"
HERE = Path(__file__).resolve().parent
SCALE = 10 ** 9
L_NEW = Fr(2337, 500)


def git_show(commit, path):
    return subprocess.run([GIT, "show", f"{commit}:{path}"], check=True,
                          capture_output=True, text=True).stdout


def nearest(q):
    """Nearest integer to a Fraction; refuses exact ties."""
    fl = q.numerator // q.denominator
    frac = q - fl
    if frac == Fr(1, 2):
        raise AssertionError("exact rounding tie: rule not tie-independent")
    return fl + (1 if frac > Fr(1, 2) else 0)


def simplify(d):
    factor = L_NEW / Fr(d["L"])
    out = json.loads(json.dumps(d))  # deep copy, preserves key order
    max_err = Fr(0)
    for o in out["squares"]:
        for k in ("x", "y"):
            v = Fr(o[k]) * factor * SCALE
            n = nearest(v)
            max_err = max(max_err, abs(Fr(n) - v) / SCALE)
            o[k] = str(Fr(n, SCALE))
    out["L"] = str(L_NEW)
    assert max_err <= Fr(1, 2 * SCALE)
    return out, factor, max_err


def main(argv):
    inp = outp = None
    if "--input" in argv:
        inp = argv[argv.index("--input") + 1]
    if "--output" in argv:
        outp = argv[argv.index("--output") + 1]
    raw = json.loads(Path(inp).read_text() if inp else git_show(PIN, RAW))
    out, factor, max_err = simplify(raw)
    text = json.dumps(out, indent=2) + "\n"
    target = Path(outp) if outp else HERE / "SIMPLIFIED_WITNESS.json"
    target.write_text(text)
    print(f"simplified: max_rounding_error={max_err} (<= 1/(2*10^9)) -> {target.name}")
    return text


if __name__ == "__main__":
    main(sys.argv[1:])
