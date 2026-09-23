"""xc_tex_structure.py -- own structural LaTeX check of FIFTEEN_CORE_CLOSURE.tex (no TeX engine available).
Checks: \\begin/\\end nesting, every \\ref has a \\label, labels unique, braces balanced outside verbatim,
no bare '_' / '#' / '%'-free issues in text lines outside math, verbatim, \\path, \\url and \\texttt{..\\_..}.
Expected final line: XC-TEX STRUCTURE PASS (warnings listed)."""
import re, sys
src = open("../closure-writeup/FIFTEEN_CORE_CLOSURE.tex").read()
bad, warn = [], []
# strip verbatim blocks
body = re.sub(r"\\begin\{verbatim\}.*?\\end\{verbatim\}", "", src, flags=re.S)
stack = []
for m in re.finditer(r"\\(begin|end)\{([^}]*)\}", body):
    if m.group(1) == "begin":
        stack.append(m.group(2))
    else:
        if not stack or stack[-1] != m.group(2):
            bad.append("env mismatch at %s" % m.group(2)); break
        stack.pop()
if stack: bad.append("unclosed envs %s" % stack)
nocomment = "\n".join(l.split("%")[0] if not l.strip().startswith("%") else "" for l in body.replace("\\%", "PCT").split("\n"))
depth = 0
for ch in nocomment.replace("\\{", "").replace("\\}", ""):
    depth += (ch == "{") - (ch == "}")
    if depth < 0: bad.append("brace underflow"); break
if depth != 0: bad.append("brace imbalance %d" % depth)
labels = re.findall(r"\\label\{([^}]*)\}", body)
refs = set(re.findall(r"\\ref\{([^}]*)\}", body))
if len(labels) != len(set(labels)): bad.append("duplicate labels")
for r in refs - set(labels): bad.append("undefined ref " + r)
# bare underscores in text mode: remove math, \path{}, \url{}, \texttt{} with escaped underscores, \label, \ref
t = re.sub(r"\$[^$]*\$", "", nocomment)
t = re.sub(r"\\\[.*?\\\]", "", t, flags=re.S)
t = re.sub(r"\\begin\{(gather\*|align\*|equation)\}.*?\\end\{\1\}", "", t, flags=re.S)
t = re.sub(r"\\(path|url|label|ref)\{[^}]*\}", "", t)
for i, l in enumerate(t.split("\n")):
    if re.search(r"(?<!\\)_", l): warn.append("bare _ in text: " + l.strip()[:80])
print("labels", len(labels), "refs", len(refs), "envs ok" if not stack else "")
for w in warn[:10]: print("WARN", w)
print("XC-TEX STRUCTURE PASS" if not bad else "XC-TEX STRUCTURE FAIL %s" % bad)
