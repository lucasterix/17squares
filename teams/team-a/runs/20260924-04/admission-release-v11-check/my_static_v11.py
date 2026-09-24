"""Non-author static diff check of release v1 -> v1.1 (run 20260924-04, admission-release-v11-check).

Standard library only; no assert statements; nothing from the release is imported (files are read as
bytes/text and parsed with ast).  Inputs: work/v1 and work/v11 (copies, SHA256SUMS-verified by replay.sh)
and, read-only, the v1 release asset.  Each check prints OK/BAD; last line STATIC11 OK|FAIL.

Classification rule (BRIEF item 1): every change must be one of the two repairs (check item 6:
S1 boundary cases + mutant; O-R2-help: R2 parser flags + S7 argv checks) or a pin/sum/changelog/
manifest/integration update forced by them.
Usage: /opt/homebrew/bin/python3 -B my_static_v11.py
"""
import ast
import difflib
import hashlib
import json
import marshal
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1 = HERE/'work'/'v1'
V11 = HERE/'work'/'v11'
RUNS = HERE.parents[1]
V1_ASSET = RUNS/'20260923-04'/'admission-release'/'dist'/'team-a-admission-v1.tar.gz'
VERIFIER_SHA = '122cff2643508dd89d6828127a3cff547d3228ad7dfc003c37735b2eaaa89168'
R2_V1_SHA = '6549fc62fe51cdc2ac2f1db82a45b90248b61260867ac4032f398611796687ae'
BAD = []


def ok(label, cond, detail=''):
    print('%-4s %s%s' % ('OK' if cond else 'BAD', label, (' -- ' + str(detail)) if detail and not cond else ''))
    if not cond:
        BAD.append(label)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def stmts(tree):
    return [ast.dump(s) for s in tree.body]


def fn(tree, name):
    for s in tree.body:
        if isinstance(s, ast.FunctionDef) and s.name == name:
            return s
    return None


def assign_value(tree, name):
    for s in tree.body:
        if isinstance(s, ast.Assign) and getattr(s.targets[0], 'id', None) == name:
            return s.value
    return None


def main():
    names = sorted(p.name for p in V1.iterdir() if p.is_file())
    names11 = sorted(p.name for p in V11.iterdir() if p.is_file())
    ok('same 16 file names in v1 and v1.1', names == names11 and len(names) == 16, (names, names11))
    changed = [n for n in names if sha(V1/n) != sha(V11/n)]
    same = [n for n in names if n not in changed]
    print('     unchanged: %s' % ', '.join(same))
    print('     changed:   %s' % ', '.join(changed))
    allowed = {'CHANGELOG.md', 'INTEGRATION.md', 'MANIFEST.json', 'SHA256SUMS', 'admit_indep_R2.py',
               'crosscheck_v1.py', 'mutants_v1.py', 'test_verifier_v1.py'}
    ok('changed files are exactly the 8 repair/forced files', set(changed) == allowed, changed)
    ok('verifier byte-identical, sha256 122cff26...a89168',
       sha(V11/'verify_rational_packing_v1.py') == VERIFIER_SHA == sha(V1/'verify_rational_packing_v1.py'))

    # --- admit_indep_R2.py: exactly the prior check's scratch sed repair
    old = (V1/'admit_indep_R2.py').read_bytes()
    new = (V11/'admit_indep_R2.py').read_bytes()
    a = b'ap = argparse.ArgumentParser(description="Independent exact admission checker (17 unit squares).")'
    b = a[:-1] + b', add_help=False, allow_abbrev=False)'
    ok('R2 v1 sha256 is the v1 pin 6549fc62...87ae', hashlib.sha256(old).hexdigest() == R2_V1_SHA)
    ok('R2 v1.1 == v1 with the single scratch substitution (r2_help_check.sh sed)',
       old.count(a) == 1 and old.replace(a, b, 1) == new)
    r2_new_sha = hashlib.sha256(new).hexdigest()
    ok('R2 v1.1 sha256 43f9fa9c...589e', r2_new_sha == '43f9fa9c1c2654c016c9674c3224a3c41efa28296f3488d731f5446b8ebd589e')
    t = ast.parse(new)
    kws = [c for c in ast.walk(t) if isinstance(c, ast.Call) and getattr(c.func, 'attr', '') == 'ArgumentParser']
    ok('R2 has one ArgumentParser, keywords description/add_help=False/allow_abbrev=False, no fromfile/exit_on_error',
       len(kws) == 1 and sorted(k.arg for k in kws[0].keywords) == ['add_help', 'allow_abbrev', 'description']
       and all(k.value.value is False for k in kws[0].keywords if k.arg != 'description'))
    adds = [c for c in ast.walk(t) if isinstance(c, ast.Call) and getattr(c.func, 'attr', '') == 'add_argument']
    optnames = sorted(c.args[0].value for c in adds)
    acts = sorted({k.value.value for c in adds for k in c.keywords if k.arg == 'action'})
    ok('R2 arguments: candidate + 4 long store_true flags; no help/version action, no short option',
       optnames == ['--allow-extra-keys', '--quiet', '--require-improvement', '--witnesses', 'candidate']
       and acts == ['store_true'], (optnames, acts))

    # --- crosscheck_v1.py: only the INDEP pin (+2 comment lines)
    l1 = (V1/'crosscheck_v1.py').read_text().splitlines(keepends=True)
    l11 = (V11/'crosscheck_v1.py').read_text().splitlines(keepends=True)
    ops = [o for o in difflib.SequenceMatcher(a=l1, b=l11, autojunk=False).get_opcodes() if o[0] != 'equal']
    good = False
    if len(ops) == 1 and ops[0][0] == 'replace':
        _, i1, i2, j1, j2 = ops[0]
        rem, add = l1[i1:i2], l11[j1:j2]
        code_add = [x for x in add if not x.strip().startswith('#')]
        good = (len(rem) == 1 and len(code_add) == 1 and R2_V1_SHA in rem[0]
                and code_add[0] == rem[0].replace(R2_V1_SHA, r2_new_sha))
    ok('crosscheck: one hunk; the INDEP pin line is replaced by the v1.1 R2 sha256 (plus comments only)', good, ops)
    ok('crosscheck: AST differs from v1 only in PINNED_SHA256', [
        i for i, (x, y) in enumerate(zip(stmts(ast.parse(''.join(l1))), stmts(ast.parse(''.join(l11))))) if x != y]
        == [i for i, s in enumerate(ast.parse(''.join(l1)).body)
            if isinstance(s, ast.Assign) and getattr(s.targets[0], 'id', '') == 'PINNED_SHA256'])
    xt = ast.parse(''.join(l11))
    pv = assign_value(xt, 'PINNED_SHA256')
    pins = {ast.literal_eval(assign_value(xt, k.id)): ast.literal_eval(v) for k, v in zip(pv.keys, pv.values)}
    ok('crosscheck pins == actual sha256 of the v1.1 verifier and R2', pins == {
        'verify_rational_packing_v1.py': sha(V11/'verify_rational_packing_v1.py'), 'admit_indep_R2.py': r2_new_sha})

    # --- mutants_v1.py: docstring + one appended mutant
    m1, m11 = ast.parse((V1/'mutants_v1.py').read_text()), ast.parse((V11/'mutants_v1.py').read_text())
    s1, s11 = stmts(m1), stmts(m11)
    idx = [i for i, s in enumerate(m1.body) if isinstance(s, ast.Assign) and getattr(s.targets[0], 'id', '') == 'MUTANTS']
    diff_idx = [i for i, (x, y) in enumerate(zip(s1, s11)) if x != y]
    ok('mutants_v1: same statement count; differences only in the docstring and MUTANTS',
       len(s1) == len(s11) and set(diff_idx) <= {0} | set(idx), diff_idx)
    M1 = ast.literal_eval(assign_value(m1, 'MUTANTS'))
    M11 = ast.literal_eval(assign_value(m11, 'MUTANTS'))
    ver = (V11/'verify_rational_packing_v1.py').read_text()
    last = M11[-1]
    ok('mutants_v1: v1.1 list = v1 list (25) + A7c-num-len-off-by-one designated {S1}; anchor unique',
       len(M1) == 25 and M11[:-1] == M1 and last[0] == 'A7c-num-len-off-by-one' and last[4] == {'S1'}
       and ver.count(last[2]) == 1 and last[3] == 'if len(num) > MAX_DIGITS + 1 or')

    # --- test_verifier_v1.py
    T1, T11 = ast.parse((V1/'test_verifier_v1.py').read_text()), ast.parse((V11/'test_verifier_v1.py').read_text())
    names1 = [getattr(s, 'name', None) or (getattr(s.targets[0], 'id', None) if isinstance(s, ast.Assign) else None)
              for s in T1.body]
    d = [names1[i] or ('stmt%d' % i) for i, (x, y) in enumerate(zip(stmts(T1), stmts(T11))) if x != y]
    ok('test suite: same top-level structure; differing statements = docstring, INPUT_SHA256, SECTION_COUNTS, section1, section7',
       len(T1.body) == len(T11.body) and d == ['stmt0', 'INPUT_SHA256', 'SECTION_COUNTS', 'section1', 'section7'], d)
    I1 = ast.literal_eval(assign_value(T1, 'INPUT_SHA256'))
    I11 = ast.literal_eval(assign_value(T11, 'INPUT_SHA256'))
    ok('INPUT_SHA256: only admit_indep_R2.py changed, to the actual v1.1 R2 hash; every pin equals the file',
       {k: v for k, v in I1.items() if k != 'admit_indep_R2.py'} == {k: v for k, v in I11.items() if k != 'admit_indep_R2.py'}
       and I1['admit_indep_R2.py'] == R2_V1_SHA and I11['admit_indep_R2.py'] == r2_new_sha
       and all(sha(V11/k) == v for k, v in I11.items()))
    C1 = ast.literal_eval(assign_value(T1, 'SECTION_COUNTS'))
    C11 = ast.literal_eval(assign_value(T11, 'SECTION_COUNTS'))
    ok('SECTION_COUNTS: S1 47->51, S7 17->26, others equal',
       C1['S1'] == 47 and C11['S1'] == 51 and C1['S7'] == 17 and C11['S7'] == 26
       and {k: v for k, v in C1.items() if k not in ('S1', 'S7')} == {k: v for k, v in C11.items() if k not in ('S1', 'S7')})
    f1, f11 = fn(T1, 'section1'), fn(T11, 'section1')
    lists = {}
    for f, tag in ((f1, 'v1'), (f11, 'v11')):
        for s in f.body:
            if isinstance(s, ast.Assign) and getattr(s.targets[0], 'id', '') in ('sub', 'accepted'):
                lists[(tag, s.targets[0].id)] = s.value.elts
    good = True
    for key in ('sub', 'accepted'):
        a1, a11 = lists[('v1', key)], lists[('v11', key)]
        good &= len(a11) == len(a1) + 2 and [ast.dump(x) for x in a1] == [ast.dump(x) for x in a11[:-2]]
    rest1 = [ast.dump(s) for s in f1.body if not (isinstance(s, ast.Assign) and getattr(s.targets[0], 'id', '') in ('sub', 'accepted'))]
    rest11 = [ast.dump(s) for s in f11.body if not (isinstance(s, ast.Assign) and getattr(s.targets[0], 'id', '') in ('sub', 'accepted'))]
    ok('section1: only 2 cases appended to sub (reject) and 2 to accepted; all other statements identical',
       good and rest1 == rest11)
    # evaluate the appended cases (they are constant expressions over str literals and %)
    new_sub = [ast.literal_eval(ast.Tuple(elts=[x.elts[0], x.elts[1]], ctx=ast.Load())) for x in lists[('v11', 'sub')][-2:]]
    vals = []
    for x in lists[('v11', 'sub')][-2:] + lists[('v11', 'accepted')][-2:]:
        vals.append(eval(compile(ast.Expression(x), '<case>', 'eval'), {'__builtins__': {}}, {}))
    Ls = []
    for name, old_, new_ in vals:
        L = json.loads('{%s}' % new_)['L']
        num, _, den = L.partition('/')
        Ls.append((name, old_, len(num), len(den)))
    ok('new S1 cases: anchor "L": "5"; numerator digits (4001,4001 reject; 4000,4000 accept); denominator 1 or none',
       [x[1] for x in Ls] == ['"L": "5"'] * 4 and [(x[2], x[3]) for x in Ls] == [(4001, 1), (4001, 0), (4000, 1), (4000, 0)], Ls)
    b7, b11 = fn(T1, 'section7').body, fn(T11, 'section7').body
    ok('section7: v1 body is an exact prefix of the v1.1 body (only appended statements)',
       [ast.dump(s) for s in b7] == [ast.dump(s) for s in b11[:len(b7)]], (len(b7), len(b11)))
    src7 = ast.unparse(ast.Module(body=b11[len(b7):], type_ignores=[]))
    ok('section7 appendix: runs admit_indep_R2.py from the release dir with -I -B; 4 help + 4 abbrev + 1 "--" control',
       "'-h', '--help', '--he', '--h'" in src7 and "'--require', '--witn', '--allow', '--qu'" in src7
       and "['--witnesses', '--', '-h']" in src7 and "'-I', '-B'" in src7)

    # --- docs / sums / manifest
    c1, c11 = (V1/'CHANGELOG.md').read_text(), (V11/'CHANGELOG.md').read_text()
    head = '# Changelog: Team A exact admission release\n\n'
    ok('CHANGELOG: v1.1 section inserted after the title; the v1 text follows unchanged',
       c1.startswith(head) and c11.startswith(head) and c11.endswith(c1[len(head):]))
    sums = {}
    for line in (V11/'SHA256SUMS').read_text().splitlines():
        h, n = line.split('  ', 1)
        sums[n] = h
    ok('SHA256SUMS lists the 15 other files with correct hashes',
       sorted(sums) == sorted(n for n in names if n != 'SHA256SUMS') and all(sha(V11/n) == h for n, h in sums.items()))
    man = json.loads((V11/'MANIFEST.json').read_text())
    man1 = json.loads((V1/'MANIFEST.json').read_text())
    files = man.get('files', [])
    okf = all(sha(V11/Path(e['path']).name) == e['sha256'] and e['path'].startswith('research/master/admission-release-v1.1/')
              for e in files)
    ok('MANIFEST: every entry path under admission-release-v1.1/ with the actual hash; same file set as v1',
       okf and sorted(Path(e['path']).name for e in files) == sorted(Path(e['path']).name for e in man1['files']), len(files))
    sup = man.get('supersedes', {})
    ok('MANIFEST supersedes block names v1 and the actual v1 asset sha256',
       sup.get('release') == 'team-a-admission-v1' and sup.get('asset_sha256') == sha(V1_ASSET))
    other = {k: v for k, v in man.items() if k not in ('files', 'supersedes', 'v1_1_changes', 'release', 'source')}
    other1 = {k: v for k, v in man1.items() if k not in ('files', 'release', 'source')}
    ok('MANIFEST: all other top-level members unchanged from v1', other == other1, sorted(set(other) ^ set(other1)))

    # --- -O invariance (static): no assert, no __debug__, marshal-identical code at optimize 0 and 1
    for n in names11:
        if n.endswith('.py'):
            src = (V11/n).read_text()
            tr = ast.parse(src)
            na = sum(isinstance(x, ast.Assert) for x in ast.walk(tr))
            nd = sum(isinstance(x, ast.Name) and x.id == '__debug__' for x in ast.walk(tr))
            same = marshal.dumps(compile(src, n, 'exec', optimize=0)) == marshal.dumps(compile(src, n, 'exec', optimize=1))
            ok('-O invariance %s (asserts %d, __debug__ %d, code identical at optimize 0/1)' % (n, na, nd),
               na == 0 and nd == 0 and same)
    print('STATIC11 %s (%d bad)' % ('OK' if not BAD else 'FAIL', len(BAD)))
    return 0 if not BAD else 1


if __name__ == '__main__':
    sys.exit(main())
