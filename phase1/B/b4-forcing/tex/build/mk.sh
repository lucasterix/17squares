#!/bin/zsh
# syntax/reference check of ../forcing.tex with cached-only tectonic (xdv output; PDF step needs fonts not in the offline cache)
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b4-forcing/tex/build
cp ../forcing.tex try.tex
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python - << 'PY'
s = open('try.tex').read()
s = s.replace(r'\documentclass[11pt]{article}', r'''\documentclass[11pt]{article}
\usepackage[OT1]{fontenc}
\makeatletter
\renewcommand\section{\@startsection{section}{1}{\z@}{-3ex}{1.5ex}{\normalsize\bfseries}}
\renewcommand\subsection{\@startsection{subsection}{2}{\z@}{-2.5ex}{1ex}{\normalsize\bfseries}}
\makeatother''')
s = s.replace(r'{\large\bfseries Chain forcing', r'{\bfseries Chain forcing')
open('try.tex', 'w').write(s)
PY
/opt/homebrew/bin/tectonic -C --outfmt xdv --keep-logs try.tex 2>&1 | grep -v "^note" | grep -v Underfull | grep -v Overfull
grep -i -E "undefined|Error|Missing" try.log | grep -v "Font shape"
echo "exit-ok"
