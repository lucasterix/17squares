"""Word-level diff of Team A's RW text (8970130) against the corresponding v2 passages.
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp147-v2-check/rw_worddiff.py"""
import difflib, os, re
D = os.path.dirname(os.path.abspath(__file__))
rw = open(os.path.join(D, 'src/wording_repair_8970130.tex'), encoding='utf-8').read().split('\n')
v2 = open(os.path.join(D, 'src/v2/WP147_PROOF_v2.tex'), encoding='utf-8').read().split('\n')
def body(lines):  # drop comment lines
    return ' '.join(l for l in lines if not l.lstrip().startswith('%'))
def words(s):
    return re.sub(r'\s+', ' ', s).strip().split(' ')
# RW fragments by the % separators
blocks, cur = [], []
for l in rw:
    if l.startswith('% ('):
        if cur: blocks.append(cur)
        cur = []
    elif not l.startswith('%'):
        cur.append(l)
blocks.append(cur)
blocks = [b for b in blocks if body(b).strip()]
names = ['RW-1..3', 'RW-4', 'RW-5']
v2ranges = {'RW-1..3': (409, 434), 'RW-4': (504, 515), 'RW-5': (96, 102)}
for nm, b in zip(names, blocks):
    a0, a1 = v2ranges[nm]
    A = words(body(b)); B = words(body(v2[a0-1:a1]))
    print(f'== {nm}: RW words {len(A)}, v2 words {len(B)}')
    sm = difflib.SequenceMatcher(a=A, b=B, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != 'equal':
            print(f'  {op}: RW[{" ".join(A[i1:i2])}] -> v2[{" ".join(B[j1:j2])}]')
