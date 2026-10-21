"""Structural (not compiled) LaTeX check of Team B's DTL .tex files read from
immutable commits with git show.  No TeX engine exists on this machine.
Replay (from worktree root):
  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/tex_structure.py
Expected: TEX-STRUCTURE: OK (2 files)"""
import re, subprocess, sys
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
P = "teams/team-b/runs/20260922-01/"
FILES = [("532630f", P + "dtl-audit/DTL_REPAIRED.tex"), ("f01df2d", P + "dtl-coupled/COUPLED.tex")]
bad = 0
for c, f in FILES:
    s = subprocess.run([GIT, "show", c + ":" + f], capture_output=True, text=True, check=True).stdout
    body = re.sub(r"(?<!\\)%.*", "", s)
    body = re.sub(r"\\begin\{verbatim\}.*?\\end\{verbatim\}", "", body, flags=re.S)
    stack = []
    for m in re.finditer(r"\\(begin|end)\{([^}]*)\}", body):
        if m.group(1) == "begin":
            stack.append(m.group(2))
        elif not stack or stack.pop() != m.group(2):
            print("  mismatch at", m.group(0), "in", f); bad += 1
    depth = 0
    for ch in re.sub(r"\\[{}]", "", body):
        depth += (ch == "{") - (ch == "}")
        if depth < 0: break
    dollars = len(re.findall(r"(?<!\\)\$", re.sub(r"\\\[|\\\]", "", body)))
    refs = set(re.findall(r"\\ref\{([^}]*)\}", body)); labels = set(re.findall(r"\\label\{([^}]*)\}", body))
    print("%s@%s: envs balanced=%s braces=%d dollars even=%s undefined refs=%s" % (f.split('/')[-1], c, not stack, depth, dollars % 2 == 0, sorted(refs - labels)))
    bad += bool(stack) + (depth != 0) + (dollars % 2) + len(refs - labels)
print("TEX-STRUCTURE: OK (2 files)" if bad == 0 else "TEX-STRUCTURE: %d issues" % bad)
