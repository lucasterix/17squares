#!/usr/bin/env python3
"""Structural (NOT compilation) check of NINE_DEGREE_THEOREM.tex at 04b96a7.

No TeX engine is available on this machine; this script only checks structure:
sha256 pin, brace balance, begin/end nesting, \\left/\\right balance, inline $
parity, label uniqueness and that every \\ref/\\eqref target exists, and that
every used environment is standard or declared.

Replay (from the worktree root):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/cm9-audit-analytic/check_latex_structure.py
"""
import hashlib
import re
import subprocess
import sys

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
PATH = "research/master/chain-chord-mass-20260922/NINE_DEGREE_THEOREM.tex"
SHA = "49483f6851b870d76ec612f3ba7968871eba23a5d5f8d9d2c5028e5ba3acaa48"

raw = subprocess.run([GIT, "show", "04b96a7:" + PATH], check=True, capture_output=True).stdout
assert hashlib.sha256(raw).hexdigest() == SHA, "sha256 mismatch"
tex = raw.decode("utf-8")
body = re.sub(r"(?<!\\)%.*", "", tex)  # strip comments

# braces
depth = 0
for i, ch in enumerate(body):
    if ch in "{}" and i > 0 and body[i - 1] == "\\":
        continue
    depth += (ch == "{") - (ch == "}")
    assert depth >= 0, "unbalanced } near offset %d" % i
assert depth == 0, "unbalanced {"

# environments
stack = []
for m in re.finditer(r"\\(begin|end)\{([^}]*)\}", body):
    kind, env = m.groups()
    if kind == "begin":
        stack.append(env)
    else:
        assert stack and stack[-1] == env, "bad nesting at %s" % env
        stack.pop()
assert not stack, "unclosed environments %s" % stack
envs = set(re.findall(r"\\begin\{([^}]*)\}", body))
declared = set(re.findall(r"\\newtheorem\{([^}]*)\}", body))
standard = {"document", "proof", "align", "gather*", "equation", "array", "aligned"}
assert envs <= standard | declared, "unknown environments %s" % (envs - standard - declared)

# \left / \right
assert len(re.findall(r"\\left[(\[\\.|]", body)) == len(re.findall(r"\\right[)\]\\.|]", body))

# inline $ parity (no $$ used)
assert "$$" not in body
assert body.count("$") % 2 == 0

# labels and references
labels = re.findall(r"\\label\{([^}]*)\}", body)
assert len(labels) == len(set(labels)), "duplicate labels"
refs = set(re.findall(r"\\(?:ref|eqref)\{([^}]*)\}", body))
assert refs <= set(labels), "undefined refs %s" % (refs - set(labels))
unused = sorted(set(labels) - refs)

print("sha256 OK; braces, environments (%s), \\left/\\right, $ parity OK" % ", ".join(sorted(envs)))
print("labels %d, all %d referenced targets defined; labels never referenced: %s"
      % (len(labels), len(refs), unused))
print("LATEX_STRUCTURE_PASS (structure only; NOT compiled: no TeX engine available)")
