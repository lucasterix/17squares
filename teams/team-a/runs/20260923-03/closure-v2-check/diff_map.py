#!/usr/bin/env python3
"""closure-v2-check: independent hunk map v1 -> v2 (difflib), each hunk assigned to a finding by
v1 line range; reports the environment context of each hunk in v1, verifies that every theorem-like
environment of v1 is byte-identical in v2 (except lem:gaps's D1 braces), and that no unmapped hunk exists.
Run from the worktree root. Writes only out/diff_map.json next to this file."""
import difflib, hashlib, json, os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
V1P = 'teams/team-a/runs/20260923-01/closure-writeup/FIFTEEN_CORE_CLOSURE.tex'
V2P = 'teams/team-a/runs/20260923-03/closure-v2/FIFTEEN_CORE_CLOSURE_v2.tex'
v1b = subprocess.run([GIT, 'show', '7bac6d4:' + V1P], capture_output=True, check=True).stdout
assert hashlib.sha256(v1b).hexdigest().startswith('c3809c47c0e61327'), 'pinned v1 mismatch'
assert open(V1P, 'rb').read() == v1b, 'working-tree v1 differs from 7bac6d4'
v1 = v1b.decode().split('\n'); v2 = open(V2P, encoding='utf-8').read().split('\n')
# finding map by v1 line (1-based, inclusive ranges of the ORIGINAL lines replaced, or insertion point)
FIND = [((17, 20), 'V0'), ((25, 26), 'D4'), ((39, 40), 'V1'), ((81, 85), 'CONSTANTS-a'),
        ((93, 94), 'T1-a'), ((184, 184), 'D1'), ((275, 277), 'T1-b'), ((290, 292), 'AUD-a'),
        ((438, 438), 'F1-a'), ((497, 497), 'T1-c'), ((499, 501), 'T3'), ((575, 575), 'PROV-I'),
        ((659, 659), 'AUD-b'), ((672, 672), 'PROV-II'), ((747, 748), 'T4'), ((831, 831), 'PROV-III'),
        ((881, 884), 'T2'), ((906, 907), 'F1-b'), ((954, 954), 'STAT'), ((956, 961), 'AUD-c/AUD-d'),
        ((976, 976), 'CONSTANTS-b'), ((987, 987), 'PROV-R'), ((1003, 1004), 'PROV-III-b'), ((1014, 1014), 'PROV-A')]
sm = difflib.SequenceMatcher(None, v1, v2, autojunk=False)
hunks = []
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal':
        continue
    a, b = (i1 + 1, i2) if tag != 'insert' else (i1, i1)   # v1 1-based range; insertion: after line i1
    ids = [f for (lo, hi), f in FIND if not (b < lo or a > hi)]
    # environment context in v1
    stack = []
    for ln in v1[:i1]:
        for m in re.finditer(r'\\(begin|end)\{([^}]*)\}', ln):
            if m.group(1) == 'begin': stack.append(m.group(2))
            elif stack and stack[-1] == m.group(2): stack.pop()
    hunks.append(dict(tag=tag, v1=[i1 + 1, i2], v2=[j1 + 1, j2], finding=ids, env=stack[-3:],
                      removed=len(v1[i1:i2]), added=len(v2[j1:j2])))
unmapped = [h for h in hunks if not h['finding']]
# theorem-like environments
THM = r'\\begin\{(theorem|lemma|corollary|proposition|definition|remark)\}(\[.*?\])?(.*?)\\end\{\1\}'
def envs(txt):
    d, cnt = {}, {}
    for m in re.finditer(THM, txt, re.S):
        lab = re.search(r'\\label\{([^}]*)\}', m.group(0))
        if lab: key = (m.group(1), lab.group(1))
        else:
            cnt[m.group(1)] = cnt.get(m.group(1), 0) + 1; key = (m.group(1), '#%d' % cnt[m.group(1)])
        d[key] = m.group(0)
    return d
e1, e2 = envs('\n'.join(v1)), envs('\n'.join(v2))
same, diff_env = 0, []
for k, t in e1.items():
    t2 = e2.get(k)
    if t2 == t: same += 1
    elif t2 is not None and t2 == t.replace('repair $E\\subset[0,L]$]', 'repair {$E\\subset[0,L]$}]'): same += 1; diff_env.append((k, 'D1 braces only'))
    else: diff_env.append((k, 'CHANGED' if t2 else 'MISSING'))
new_envs = [k for k in e2 if k not in e1]
# verbatim hash appendix
def verb(txt):
    m = re.search(r'\\begin\{verbatim\}(.*?)\\end\{verbatim\}', txt, re.S); return m.group(1) if m else None
verb_same = verb('\n'.join(v1)) == verb('\n'.join(v2))
# fractions of the whole document
fr = lambda txt: sorted(re.findall(r'\\t?frac\{?(\d+)\}?\{?(\d+)\}?', txt)) + sorted(re.findall(r'(\d+)/(\d+)', txt))
fr1 = set(fr('\n'.join(v1))); fr2 = set(fr('\n'.join(v2)))
out = dict(hunks=hunks, n_hunks=len(hunks), unmapped=unmapped, theorem_envs_v1=len(e1),
           theorem_envs_identical=same, env_differences=[str(x) for x in diff_env], new_envs=[str(x) for x in new_envs],
           verbatim_appendix_identical=verb_same, fractions_only_in_v1=sorted(fr1 - fr2), fractions_new_in_v2=sorted(fr2 - fr1))
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, 'out', 'diff_map.json'), 'w'), indent=1)
for h in hunks:
    print(f"{h['tag']:8s} v1 {h['v1'][0]:5d}-{h['v1'][1]:5d} -> v2 {h['v2'][0]:5d}-{h['v2'][1]:5d}  -{h['removed']:2d} +{h['added']:3d}  {','.join(h['finding']):12s} env={h['env']}")
print('hunks', len(hunks), 'unmapped', len(unmapped))
print('theorem-like envs v1', len(e1), 'identical (mod D1)', same, 'diffs', diff_env, 'new in v2', new_envs)
print('verbatim appendix identical', verb_same)
print('fractions only in v1', sorted(fr1 - fr2), 'new in v2', sorted(fr2 - fr1))
ok = not unmapped and same == len(e1) and verb_same and not (fr1 - fr2)
print('DIFF MAP PASS' if ok else 'DIFF MAP FAIL')
