#!/bin/zsh
# builds build/try_ot1.xdv from ../chain_lemma.tex with cached-only tectonic (syntax/reference check; PDF step needs fonts not in cache)
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/build
cp ../chain_lemma.tex try_ot1.tex
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python - << 'PY'
s = open('try_ot1.tex').read()
s = s.replace(r'\documentclass[11pt]{article}', r'''\documentclass[11pt]{article}
\usepackage[OT1]{fontenc}
\makeatletter
\renewcommand\section{\@startsection{section}{1}{\z@}{-3ex}{1.5ex}{\normalsize\bfseries}}
\renewcommand\subsection{\@startsection{subsection}{2}{\z@}{-2.5ex}{1ex}{\normalsize\bfseries}}
\makeatother''')
s = s.replace(r'{\large\bfseries The layered', r'{\bfseries The layered')
s = s.replace(r'\begin{center}\small', r'\begin{center}')
open('try_ot1.tex', 'w').write(s)
PY
/opt/homebrew/bin/tectonic -C --outfmt xdv --keep-logs try_ot1.tex 2>&1 | grep -v "^note" | grep -v Underfull
grep -i -E "undefined|Error" try_ot1.log | grep -v "Font shape"
echo "exit-ok"
