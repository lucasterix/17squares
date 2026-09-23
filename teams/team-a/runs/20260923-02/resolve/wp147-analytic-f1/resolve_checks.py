#!/usr/bin/env python3
"""resolve_checks.py -- resolver wp147-analytic-f1 (Item 5b: frozen implementation and WP-1).

Independent checks written by the resolver (Team A, non-author of WP147 and of the
wp147-analytic audit).  Exact arithmetic only (int / fractions.Fraction) in every
decision.  Sections:

  A. Pin the frozen producer (git show 04b96a7:...), sha256 must equal PROVENANCE.
  B. Code facts by AST inspection of the frozen source (the facts used in the proof
     of the restricted proposition): every break in solve_task follows fails.append;
     main breaks only under len(fails) >= a.maxfail; VERIFIED is printed at exactly
     one place, only when `fails` is empty; the only `return 0`; one assert; task
     grid = range(g) x range(g) x range(tg); argparse defaults.
  C. Exact arithmetic: counter identity for the recorded default run
     (R - Rem = 2(C+E+F) - N), top-grid tiling at the certificate's scales, exact
     witnesses that the accepted certificates are false or the conclusion meaningless.
  D. Exhaustive abstract models (SANITY, finite): main result loop over all arrival
     orders; a hand transcription of solve_task's control skeleton.
  E. CLI runs (INFORMATION ONLY; producer = object under attack) of the frozen copy,
     of a guarded demonstration copy derived from it by the resolver (NOT Team B's
     repair), and of two mutants (truncated stack, skipped tasks).  --no-runs skips E.

Replay (worktree root; at most 2 processes: one pool worker plus the parent):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/resolve/wp147-analytic-f1/resolve_checks.py
Expected final line: ALL RESOLVER CHECKS PASSED
"""
import ast
import hashlib
import itertools
import json
import os
import subprocess
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
PY = '/opt/homebrew/bin/python3'
FROZEN_REF = '04b96a7:research/master/wp-review-20260923/inputs/wp_verify.py'
PRODUCER_REF = '58f2fd1:teams/team-b/runs/20260922-01/wpoint/wp_verify.py'
FROZEN_SHA = '30cd14c96c2ead20792467c635f6ed8ef86f6ecc28cc791c9f848c432b3f6836'

OUT = {}
FAILS = []


def check(name, cond, detail=None):
    OUT.setdefault('checks', {})[name] = {'ok': bool(cond), **({'detail': detail} if detail is not None else {})}
    if not cond:
        FAILS.append(name)
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else '  [' + str(detail)[:110] + ']'))


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- A. pin inputs
def section_a():
    raw = subprocess.run([GIT, '-C', ROOT, 'show', FROZEN_REF], check=True, capture_output=True).stdout
    raw_p = subprocess.run([GIT, '-C', ROOT, 'show', PRODUCER_REF], check=True, capture_output=True).stdout
    check('A1 frozen sha256 = PROVENANCE', sha(raw) == FROZEN_SHA, sha(raw)[:16])
    check('A2 frozen blob = producer 58f2fd1 blob', raw == raw_p)
    d = os.path.join(HERE, 'derived')
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 'wp_verify_frozen.py')
    with open(p, 'wb') as f:
        f.write(raw)
    return raw.decode('utf-8'), p


# ---------------------------------------------------------------- B. code facts
def _is_fails_append(st):
    return (isinstance(st, ast.Expr) and isinstance(st.value, ast.Call)
            and isinstance(st.value.func, ast.Attribute) and st.value.func.attr == 'append'
            and isinstance(st.value.func.value, ast.Name) and st.value.func.value.id == 'fails')


def _is_len_fails_ge(test, rhs_src):
    return (isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.GtE)
            and ast.unparse(test.left) == 'len(fails)' and ast.unparse(test.comparators[0]) == rhs_src)


def _stmt_lists(node):
    """Yield (owner, list) for every statement list below node (inclusive)."""
    for n in ast.walk(node):
        for field in ('body', 'orelse', 'finalbody'):
            L = getattr(n, field, None)
            if isinstance(L, list) and L and isinstance(L[0], ast.stmt):
                yield n, L


def section_b(src):
    tree = ast.parse(src)
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    st = funcs['solve_task']
    mn = funcs['main']
    # B1 every break in solve_task is immediately preceded by fails.append, either as
    #    the previous sibling, or as the previous sibling of an `if len(fails) >= maxfail`
    #    whose whole body is that break.
    parents = {}
    for owner, L in _stmt_lists(st):
        for i, s in enumerate(L):
            parents[id(s)] = (owner, L, i)
    for owner, L in _stmt_lists(st):
        for i, s in enumerate(L):
            if isinstance(s, ast.If):
                for c in s.body:
                    parents[id(c)] = (s, s.body, s.body.index(c))
    breaks = [n for n in ast.walk(st) if isinstance(n, ast.Break)]
    kinds = []
    for b in breaks:
        owner, L, i = parents[id(b)]
        if i > 0 and _is_fails_append(L[i - 1]):
            kinds.append(('append;break', b.lineno))
        elif (i == 0 and len(L) == 1 and isinstance(owner, ast.If) and _is_len_fails_ge(owner.test, 'maxfail')):
            o2, L2, j = parents[id(owner)]
            kinds.append(('append;if len(fails)>=maxfail: break' if j > 0 and _is_fails_append(L2[j - 1]) else 'BAD', b.lineno))
        else:
            kinds.append(('BAD', b.lineno))
    check('B1 solve_task: 4 breaks, each right after fails.append', len(breaks) == 4 and all(k != 'BAD' for k, _ in kinds), kinds)
    loops = [n for n in ast.walk(st) if isinstance(n, (ast.For, ast.While, ast.AsyncFor))]
    check('B2 solve_task: single loop `while stack:`', len(loops) == 1 and isinstance(loops[0], ast.While)
          and ast.unparse(loops[0].test) == 'stack')
    rets = [n for n in ast.walk(st) if isinstance(n, ast.Return)]
    check('B3 solve_task: one return (nodes, closed, empty, fails), last statement',
          len(rets) == 1 and st.body[-1] is rets[0] and ast.unparse(rets[0].value) == '(nodes, closed, empty, fails)')
    apps = [n for n in ast.walk(st) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
            and n.func.attr == 'append' and ast.unparse(n.func.value) == 'stack']
    check('B4 solve_task: 6 stack.append (3 split branches x 2 children)', len(apps) == 6)
    # pops: exactly one, first statement of the while body, followed by nodes += 1
    wb = loops[0].body
    check('B5 solve_task: pop then nodes += 1 at the top of the loop',
          ast.unparse(wb[0]).endswith('stack.pop()') and ast.unparse(wb[1]) == 'nodes += 1')
    # main
    mbreaks = [n for n in ast.walk(mn) if isinstance(n, ast.Break)]
    ok_mb = False
    if len(mbreaks) == 1:
        for owner, L in _stmt_lists(mn):
            if isinstance(owner, ast.If) and mbreaks[0] in owner.body and _is_len_fails_ge(owner.test, 'a.maxfail'):
                ok_mb = True
    check('B6 main: single break, under `if len(fails) >= a.maxfail`', ok_mb)
    fors = [n for n in ast.walk(mn) if isinstance(n, ast.For) and 'imap_unordered' in ast.unparse(n.iter)]
    check('B7 main: result loop over pool.imap_unordered(solve_task, tasks, chunksize=1)',
          len(fors) == 1 and ast.unparse(fors[0].iter) == 'pool.imap_unordered(solve_task, tasks, chunksize=1)')
    prints = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'print'
              and n.args and isinstance(n.args[0], ast.JoinedStr) and n.args[0].values
              and isinstance(n.args[0].values[0], ast.Constant) and str(n.args[0].values[0].value).startswith('VERIFIED')]
    body = mn.body
    idx = [i for i, s in enumerate(body) if isinstance(s, ast.Expr) and s.value in prints]
    ok_v = (len(prints) == 1 and len(idx) == 1 and idx[0] == len(body) - 2
            and isinstance(body[-1], ast.Return) and ast.unparse(body[-1].value) == '0'
            and isinstance(body[idx[0] - 1], ast.If) and ast.unparse(body[idx[0] - 1].test) == 'fails'
            and isinstance(body[idx[0] - 1].body[-1], ast.Return) and ast.unparse(body[idx[0] - 1].body[-1].value) == '1')
    rets_m = [ast.unparse(r.value) for r in ast.walk(mn) if isinstance(r, ast.Return)]
    check('B8 main: one VERIFIED print, reached only past `if fails: ... return 1`, then `return 0`', ok_v)
    check('B9 main: returns are {1 (checks), 1 (fails), 0 (VERIFIED)}', sorted(rets_m) == ['0', '1', '1'], rets_m)
    guard = [s for s in body if isinstance(s, ast.If) and ast.unparse(s.test) == 'not ok']
    check('B10 main: `if not ok: ... return 1` precedes the traversal', len(guard) == 1
          and body.index(guard[0]) < body.index([s for s in body if isinstance(s, ast.With)][0]))
    asserts = [n for n in ast.walk(tree) if isinstance(n, ast.Assert)]
    check('B11 exactly one assert in the file (read_cert trailing-data check)', len(asserts) == 1, [a.lineno for a in asserts])
    tf = [n for n in ast.walk(mn) if isinstance(n, ast.For) and ast.unparse(n.target) == 'ix']
    ok_t = False
    if len(tf) == 1:
        f1 = tf[0]; f2 = f1.body[0]; f3 = f2.body[0]
        ok_t = (ast.unparse(f1.iter) == 'range(g)' and isinstance(f2, ast.For) and ast.unparse(f2.iter) == 'range(g)'
                and isinstance(f3, ast.For) and ast.unparse(f3.iter) == 'range(tg)' and len(f3.body) == 1
                and ast.unparse(f3.body[0]).startswith('tasks.append((half * ix // g, half * (ix + 1) // g, half * iy // g, half * (iy + 1) // g, TMs * it // tg, TMs * (it + 1) // tg'))
    check('B12 tasks = range(g) x range(g) x range(tg), breakpoints floor(H*i/g)', ok_t)
    defaults = {}
    for n in ast.walk(mn):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'add_argument':
            name = n.args[0].value
            for kw in n.keywords:
                if kw.arg == 'default':
                    defaults[name] = ast.literal_eval(kw.value)
    want = {'--nsq': 17, '--procs': 10, '--grid': 16, '--tgrid': 8, '--minw': 1e-7, '--maxfail': 1, '--failout': None}
    check('B13 argparse defaults (nsq 17, grid 16, tgrid 8, maxfail 1, minw 1e-7)', defaults == want, defaults)
    # the only statement after the with-block that can print VERIFIED is B8's; exit code 0 only via return 0
    tail = ast.unparse(tree.body[-1])
    check('B14 entry point is sys.exit(main())', "sys.exit(main())" in tail)
    OUT['code_facts'] = {'break_kinds': kinds}


# ---------------------------------------------------------------- C. exact arithmetic
def section_c():
    # C1 recorded default run (premise: default_replay.json at 04b96a7, master's execution record)
    rec = json.loads(subprocess.run([GIT, '-C', ROOT, 'show',
                                     '04b96a7:research/master/wp-review-20260923/default_replay.json'],
                                    check=True, capture_output=True).stdout)
    N, C, E, F, top = rec['nodes'], rec['closed'], rec['empty'], rec['failures'], rec['top_level_boxes']
    check('C0 record: command has only --procs 4 (all other options default)',
          rec['command'] == 'python3 -u wp_verify.py WP_L1176_256.txt --procs 4' and rec['exit_code'] == 0, rec['command'])
    g, tg = 16, 8
    check('C1 top-level tasks = g*g*tg = 2048', g * g * tg == 2048 == top)
    RminusRem = 2 * (C + E + F) - N
    P = N - C - E - F
    check('C2 counter identity: R - Rem = 2(C+E+F) - N = 2048 => R = 2048, Rem = 0',
          RminusRem == 2048 and F == 0, {'R-Rem': RminusRem, 'splits P': P})
    check('C3 push/pop balance: 1 per task + 2 per split = pops + Rem', 2048 + 2 * P == N + 0)
    OUT['recorded_run'] = {'N': N, 'C': C, 'E': E, 'F': F, 'splits': P, 'R_minus_Rem': RminusRem}
    # C4 tiling at the certificate's scales (K = 14, Lint = 75264, EXTRA = 34)
    K, Lint, EXTRA = 14, 75264, 34
    S, T = K + EXTRA, 12 + EXTRA
    half = Lint << (S - K - 1)
    TMs = 1697 << (T - 12)
    ok = (Fr(half, 2 ** S) == Fr(147, 64) and Fr(Lint, 2 ** K) == Fr(147, 32) and Fr(TMs, 2 ** T) == Fr(1697, 4096))
    xb = [half * i // g for i in range(g + 1)]
    tb = [TMs * i // tg for i in range(tg + 1)]
    ok = ok and xb[0] == 0 and xb[-1] == half and all(xb[i] <= xb[i + 1] for i in range(g))
    ok = ok and tb[0] == 0 and tb[-1] == TMs and all(tb[i] <= tb[i + 1] for i in range(tg))
    check('C4 top grid tiles [0,L/2]^2 x [0,TM] exactly (147/64, 1697/4096)', ok)
    # C5 generic tiling lemma sanity (proof in report): g>=1 tiles, g<=0 gives no boxes
    okg = True
    for H in (0, 1, 7, 10 ** 12 + 3):
        for gg in range(1, 40):
            b = [H * i // gg for i in range(gg + 1)]
            okg = okg and b[0] == 0 and b[-1] == H and all(b[i] <= b[i + 1] for i in range(gg))
        for gg in (0, -1, -5):
            okg = okg and len(list(range(gg))) == 0
    check('C5 breakpoint lemma sanity: g>=1 tiles [0,H]; g<=0 yields no box', okg)
    # C6 exact falsity witnesses for accepted certificates.
    def in_axis_square(p, c):  # closed axis-parallel unit square, theta = 0
        return abs(p[0] - c[0]) <= Fr(1, 2) and abs(p[1] - c[1]) <= Fr(1, 2)
    wit = {}
    # empty5: "1 10 1 0": L' = 5, W0 = 1, no points; S = [0,1]^2 inside [0,5]^2, weight 0 < 1
    Lp = Fr(10, 2); c = (Fr(1, 2), Fr(1, 2))
    wit['empty5'] = (c[0] - Fr(1, 2) >= 0 and c[0] + Fr(1, 2) <= Lp and 0 < 1)
    # tiny_false: "2 12 1 1 / 6 6 1": L' = 3, point (3/2,3/2), W0 = 1; [0,1]^2 misses it
    Lp = Fr(12, 4); p = (Fr(6, 4), Fr(6, 4))
    wit['tiny_false'] = (Fr(1) <= Lp and not in_axis_square(p, c))
    # neg_W0 rows: Theorem weights needs W0 in Z_{>0} and sum w < 17 W0: both fail
    wit['neg_W0'] = (not (-1 > 0)) and (not (0 < 17 * -1))
    wit['neg_W0_pt'] = (not (-100 > 0)) and (not (1 < 17 * -100))
    # heavy17 with nsq 18: "2 6 1 1 / 3 3 17": L' = 3/2, point (3/4,3/4) weight 17, W0 = 1.
    #   (a) TRUE: a contained closed unit square contains its inscribed disc of radius 1/2,
    #   so its centre lies in [1/2,1]^2, at squared distance <= 2*(1/4)^2 = 1/8 < 1/4 from p.
    #   (b) of Theorem weights FALSE: 17 < 17*1 fails.  (b_18) TRUE: 17 < 18.
    #   Printed claim s_18 >= 3/2 TRUE: 18 unit squares with disjoint interiors have area 18 <= L^2.
    wit['heavy17_nsq18'] = (2 * Fr(1, 4) ** 2 == Fr(1, 8) < Fr(1, 4) and not (17 < 17) and 17 < 18
                            and Fr(3, 2) ** 2 < 18)
    # E1 negative control for empty5's printed conclusion s_17 >= 5: U < 4.6756 < 5
    wit['empty5_conclusion_false_via_E1'] = Fr(46756, 10000) < 5
    check('C6 exact witnesses: accepted certificates false / conclusion meaningless', all(wit.values()), wit)
    # C7 counters of the WP-1 rows (from their printed stats; information): R - Rem < #tasks
    rows = {'maxfail 0 (empty5)': (1, 0, 1, 0, 2048), 'grid 0': (0, 0, 0, 0, 0)}
    rr = {k: 2 * (c_ + e_ + f_) - n_ for k, (n_, c_, e_, f_, t_) in rows.items()}
    check('C7 identity exposes the maxfail-0 run (R - Rem = 1 < 2048)', rr['maxfail 0 (empty5)'] == 1, rr)


# ---------------------------------------------------------------- D. abstract models
def main_loop_frozen(results, order, maxfail):
    fails = 0; seen = []
    for i in order:
        fails += results[i]; seen.append(i)
        if fails >= maxfail:
            break
    return fails == 0, seen


def main_loop_guarded(results, order, maxfail, m):
    if maxfail < 1 or m < 1:
        return False, []
    fails = 0; seen = []
    for i in order:
        fails += results[i]; seen.append(i)
        if fails and fails >= maxfail:
            break
    return fails == 0 and sorted(seen) == list(range(m)), seen


def skel(oracle, maxfail):
    """Hand transcription of solve_task's control skeleton; categories come from the oracle:
    E empty, C closed, G give-up failure, R split-refusal failure, P split."""
    stack = [0]; nodes = C = E = F = 0; k = 0
    while stack:
        stack.pop(); nodes += 1
        if k >= len(oracle):
            return None
        o = oracle[k]; k += 1
        if o == 'E':
            E += 1; continue
        if o == 'C':
            C += 1; continue
        if o == 'G':
            F += 1
            if F >= maxfail:
                break
            continue
        if o == 'R':
            F += 1; break
        stack.append(1); stack.append(1)
    if k != len(oracle):
        return None
    return nodes, C, E, F, len(stack)


def section_d():
    p1 = p2 = p3 = pg = True
    n_cases = 0
    for m in range(0, 5):
        for res in itertools.product((0, 1, 2), repeat=m):
            for order in itertools.permutations(range(m)):
                for mf in (-2, -1, 0, 1, 2, 3):
                    n_cases += 1
                    acc, seen = main_loop_frozen(res, order, mf)
                    if mf >= 1 and acc:
                        p1 = p1 and sorted(seen) == list(range(m)) and all(r == 0 for r in res)
                    if m == 0:
                        p3 = p3 and acc
                    accg, seeng = main_loop_guarded(res, order, mf, m)
                    if accg:
                        pg = pg and sorted(seeng) == list(range(m)) and all(r == 0 for r in res)
        if m >= 1:
            # sharpness: maxfail <= 0 accepts although some task fails (first arrival clean)
            res = (0,) + (1,) * (m - 1)
            for mf in (-1, 0):
                p2 = p2 and (m == 1 or main_loop_frozen(res, tuple(range(m)), mf)[0])
    check('D1 model: frozen loop, maxfail>=1 & accept => all tasks received, none failed', p1, n_cases)
    check('D2 model: maxfail<=0 accepts with failing tasks (sharp)', p2)
    check('D3 model: zero tasks => accept (grid<=0 / tgrid<=0 mechanism)', p3)
    check('D4 model: guarded loop accept => all tasks received, none failed', pg)
    ok_id = ok_c = True
    cnt = 0
    for L in range(1, 9):
        for oracle in itertools.product('ECGRP', repeat=L):
            for mf in (0, 1, 2):
                r = skel(oracle, mf)
                if r is None:
                    continue
                cnt += 1
                nodes, C, E, F, rem = r
                ok_id = ok_id and nodes == 2 * (C + E + F) + rem - 1
                if F == 0:
                    ok_c = ok_c and rem == 0
    check('D5 skeleton: nodes = 2(C+E+F) + Rem - 1 on every terminating run', ok_id, cnt)
    check('D6 skeleton: F = 0 at return => Rem = 0 (stack emptied)', ok_c)


# ---------------------------------------------------------------- E. runs (information)
def replace_once(s, old, new):
    assert s.count(old) == 1, ('anchor not unique', old[:60])
    return s.replace(old, new)


def make_guarded(src):
    s = src
    s = replace_once(s, '''    K, Lint, W0, n = int(toks[0]), int(toks[1]), int(toks[2]), int(toks[3])
    pts = []
''', '''    if len(toks) < 4:
        raise SystemExit("REJECTED CERTIFICATE: fewer than 4 tokens")
    K, Lint, W0, n = int(toks[0]), int(toks[1]), int(toks[2]), int(toks[3])
    if K < 0 or n < 0 or len(toks) != 4 + 3 * n:
        raise SystemExit("REJECTED CERTIFICATE: grammar (K>=0, n>=0, exactly 4+3n tokens)")
    pts = []
''')
    s = replace_once(s, '''    assert len(toks) == 4 + 3 * n, "trailing data in certificate"
''', '')
    s = replace_once(s, '''    return nodes, closed, empty, fails
''', '''    return nodes, closed, empty, fails, len(stack)


def solve_task_indexed(item):
    i, task = item
    return i, solve_task(task)
''')
    s = replace_once(s, '''    a = ap.parse_args()
    K, Lint, W0, pts = read_cert(a.cert)
''', '''    a = ap.parse_args()
    _bad = [nm for nm, bad in (('grid<1', a.grid < 1), ('tgrid<1', a.tgrid < 1),
                              ('maxfail<1', a.maxfail < 1), ('nsq<1', a.nsq < 1),
                              ('procs<1', a.procs < 1),
                              ('minw not finite >0', not (0 < a.minw < float('inf')))) if bad]
    if _bad:
        print("REJECTED OPTIONS:", ", ".join(_bad)); print("NOT VERIFIED"); return 2
    K, Lint, W0, pts = read_cert(a.cert)
    if W0 < 1:
        print("REJECTED CERTIFICATE: W0 < 1"); print("NOT VERIFIED"); return 2
''')
    s = replace_once(s, '''    with Pool(a.procs, initializer=worker_init, initargs=(pts, K, Lint, W0)) as pool:
        for res in pool.imap_unordered(solve_task, tasks, chunksize=1):
            n_, c_, e_, f_ = res
            nodes += n_; closed += c_; empty += e_
            fails.extend(f_)
            if len(fails) >= a.maxfail:
''', '''    expected = a.grid * a.grid * a.tgrid
    seen = []
    incomplete = []
    with Pool(a.procs, initializer=worker_init, initargs=(pts, K, Lint, W0)) as pool:
        for idx, res in pool.imap_unordered(solve_task_indexed, list(enumerate(tasks)), chunksize=1):
            n_, c_, e_, f_, rem_ = res
            nodes += n_; closed += c_; empty += e_
            fails.extend(f_)
            seen.append(idx)
            if rem_ != 0 or n_ != 2 * (c_ + e_ + len(f_)) + rem_ - 1:
                incomplete.append(idx)
            if fails and len(fails) >= a.maxfail:
''')
    s = replace_once(s, '''    print(f"VERIFIED: every closed''', '''    if len(tasks) != expected or sorted(seen) != list(range(expected)) or incomplete:
        print(f"NOT VERIFIED: incomplete traversal (tasks {len(tasks)}/{expected}, "
              f"results {len(seen)}, incomplete {len(incomplete)})")
        return 1
    print(f"VERIFIED: every closed''')
    return s


def mut_trunc(s):
    return replace_once(s, '    while stack:\n', '    while stack and nodes < 1:\n')


def mut_skip(s):
    return replace_once(s, '    # coverage of the domain by the task boxes is by construction',
                        '    tasks = tasks[:1]\n    # coverage of the domain by the task boxes is by construction')


CERTS = {
    'tiny_true': '2 6 1 1\n3 3 1\n',        # TRUE (every contained square holds the centre point)
    'heavy17': '2 6 1 1\n3 3 17\n',         # (a) TRUE, total 17: (b) fails for 17, holds for 18
    'empty5': '1 10 1 0\n',                 # FALSE: [0,1]^2 has weight 0 < 1
    'tiny_false': '2 12 1 1\n6 6 1\n',      # FALSE: [0,1]^2 misses (3/2,3/2)
    'neg_W0': '1 10 -1 0\n',                # W0 < 1
    'neg_W0_pt': '2 12 -100 1\n6 6 1\n',    # W0 < 1
}
# (name, cert, options, semantic class) ; classes: sound = printed claim true (may accept);
# false = (a) false (must not accept); meaningless = conclusion invalid (must not accept);
# literal = printed claim true but Prop. prop:verifier's literal (b)-with-17 false.
ROWS = [
    ('tiny_true defaults', 'tiny_true', [], 'sound'),
    ('tiny_true grid 1 tgrid 1', 'tiny_true', ['--grid', '1', '--tgrid', '1'], 'sound'),
    ('heavy17 defaults (nsq 17)', 'heavy17', [], 'sound'),
    ('heavy17 nsq 18', 'heavy17', ['--nsq', '18'], 'literal'),
    ('empty5 defaults', 'empty5', [], 'false'),
    ('tiny_false defaults', 'tiny_false', [], 'false'),
    ('WP-1 empty5 grid 0', 'empty5', ['--grid', '0'], 'false'),
    ('WP-1 empty5 grid -1', 'empty5', ['--grid', '-1'], 'false'),
    ('WP-1 empty5 tgrid 0', 'empty5', ['--tgrid', '0'], 'false'),
    ('WP-1 empty5 maxfail 0', 'empty5', ['--maxfail', '0'], 'false'),
    ('empty5 tgrid -1', 'empty5', ['--tgrid', '-1'], 'false'),
    ('empty5 maxfail -1', 'empty5', ['--maxfail', '-1'], 'false'),
    ('tiny_false maxfail 0', 'tiny_false', ['--maxfail', '0'], 'false'),
    ('tiny_false grid 0', 'tiny_false', ['--grid', '0'], 'false'),
    ('neg_W0 nsq -1', 'neg_W0', ['--nsq', '-1'], 'meaningless'),
    ('neg_W0_pt nsq -1', 'neg_W0_pt', ['--nsq', '-1'], 'meaningless'),
    ('empty5 nsq 0', 'empty5', ['--nsq', '0'], 'false'),
    ('tiny_false maxfail 2', 'tiny_false', ['--maxfail', '2'], 'false'),
    ('tiny_false grid 1 tgrid 1', 'tiny_false', ['--grid', '1', '--tgrid', '1'], 'false'),
    ('empty5 procs 0', 'empty5', ['--procs', '0'], 'false'),
    ('empty5 minw nan', 'empty5', ['--minw', 'nan'], 'false'),
]
MUT_ROWS = [('tiny_false defaults', 'tiny_false', [], 'false'), ('tiny_true defaults', 'tiny_true', [], 'sound')]


def run_one(ver, cert, opts):
    cmd = [PY, ver, os.path.join(HERE, 'controls', cert + '.txt')]
    if '--procs' not in opts:
        cmd += ['--procs', '1']
    cmd += opts
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        return 'TIMEOUT', None
    acc = r.returncode == 0 and any(l.startswith('VERIFIED') for l in r.stdout.splitlines())
    if acc:
        kind = 'ACCEPT'
    elif 'Traceback' in r.stderr:
        kind = 'CRASH'
    else:
        kind = 'REJECT'
    stat = [l.split(', time')[0] for l in r.stdout.splitlines() if l.startswith('top-level')]
    return kind, (stat[0] if stat else (r.stdout.strip().splitlines() or [''])[0][:80])


def section_e(src, frozen_path):
    d = os.path.join(HERE, 'derived')
    cdir = os.path.join(HERE, 'controls')
    os.makedirs(cdir, exist_ok=True)
    for k, v in CERTS.items():
        with open(os.path.join(cdir, k + '.txt'), 'w') as f:
            f.write(v)
    g = make_guarded(src)
    vers = {'frozen': (frozen_path, src)}
    for name, text in (('guarded', g), ('frozen_mut_trunc', mut_trunc(src)), ('guarded_mut_trunc', mut_trunc(g)),
                       ('frozen_mut_skip', mut_skip(src)), ('guarded_mut_skip', mut_skip(g))):
        p = os.path.join(d, 'wp_verify_' + name + '.py')
        with open(p, 'w') as f:
            f.write(text)
        vers[name] = (p, text)
    OUT['derived_sha256'] = {k: sha(v[1].encode()) for k, v in vers.items()}
    table = {}
    for vname in ('frozen', 'guarded'):
        for name, cert, opts, cls in ROWS:
            kind, stat = run_one(vers[vname][0], cert, opts)
            table[vname + ' | ' + name] = {'class': cls, 'outcome': kind, 'stats': stat}
            print(f"  {vname:8s} {name:32s} {cls:11s} {kind:7s} {stat or ''}"[:150])
    for vname in ('frozen_mut_trunc', 'guarded_mut_trunc', 'frozen_mut_skip', 'guarded_mut_skip'):
        for name, cert, opts, cls in MUT_ROWS:
            kind, stat = run_one(vers[vname][0], cert, opts)
            table[vname + ' | ' + name] = {'class': cls, 'outcome': kind, 'stats': stat}
            print(f"  {vname:17s} {name:22s} {cls:6s} {kind:7s} {stat or ''}"[:150])
    OUT['runs_information_only'] = table
    fz = {k.split(' | ')[1]: v for k, v in table.items() if k.startswith('frozen | ')}
    gd = {k.split(' | ')[1]: v for k, v in table.items() if k.startswith('guarded | ')}
    bad_frozen = sorted(k for k, v in fz.items() if v['outcome'] == 'ACCEPT' and v['class'] in ('false', 'meaningless'))
    lit_frozen = sorted(k for k, v in fz.items() if v['outcome'] == 'ACCEPT' and v['class'] == 'literal')
    OUT['frozen_nonconforming'] = bad_frozen
    OUT['frozen_literal_only'] = lit_frozen
    check('E1 frozen: false/meaningless acceptances = 9 (7 WP-1-type rows + 2 nsq -1 rows) + tiny_false grid 0',
          len(bad_frozen) == 10, bad_frozen)
    check('E2 frozen: nsq 18 accepts heavy17 (sound s_18 claim; literal (b) with 17 false)', lit_frozen == ['heavy17 nsq 18'])
    check('E3 frozen: every acceptance has grid<1, tgrid<1, maxfail<1 or nsq<1, or a TRUE printed claim',
          all((v['class'] in ('sound', 'literal')) or any(t in k for t in ('grid 0', 'grid -1', 'maxfail 0', 'maxfail -1', 'nsq -1'))
              for k, v in fz.items() if v['outcome'] == 'ACCEPT'))
    check('E4 guarded: no false or meaningless acceptance',
          not any(v['outcome'] == 'ACCEPT' and v['class'] in ('false', 'meaningless') for v in gd.values()))
    check('E5 guarded: positive controls accept (tiny_true x2, heavy17 nsq 18)',
          all(gd[k]['outcome'] == 'ACCEPT' for k in ('tiny_true defaults', 'tiny_true grid 1 tgrid 1', 'heavy17 nsq 18'))
          and gd['heavy17 defaults (nsq 17)']['outcome'] != 'ACCEPT')
    check('E6 mutants: frozen main accepts truncated/skipped traversals of tiny_false; guarded rejects them',
          table['frozen_mut_trunc | tiny_false defaults']['outcome'] == 'ACCEPT'
          and table['frozen_mut_skip | tiny_false defaults']['outcome'] == 'ACCEPT'
          and table['guarded_mut_trunc | tiny_false defaults']['outcome'] != 'ACCEPT'
          and table['guarded_mut_skip | tiny_false defaults']['outcome'] != 'ACCEPT')
    check('E7 mutants: guarded still accepts tiny_true under the truncation mutant (complete one-node tasks) and rejects skip',
          table['guarded_mut_trunc | tiny_true defaults']['outcome'] == 'ACCEPT'
          and table['guarded_mut_skip | tiny_true defaults']['outcome'] != 'ACCEPT')


def main():
    src, frozen_path = section_a()
    section_b(src)
    section_c()
    section_d()
    if '--no-runs' not in sys.argv:
        section_e(src, frozen_path)
    OUT['failed'] = FAILS
    OUT['label'] = ('B, C: exact / structural; D: finite SANITY models; E: INFORMATION ONLY '
                    '(frozen producer executed as object under attack; guarded copy is the resolver\'s '
                    'demonstration, not Team B\'s pinned repair)')
    with open(os.path.join(HERE, 'resolve_checks_out.json'), 'w') as f:
        json.dump(OUT, f, indent=1, sort_keys=True)
        f.write('\n')
    print('ALL RESOLVER CHECKS PASSED' if not FAILS else 'FAILED: ' + ', '.join(FAILS))
    return 0 if not FAILS else 1


if __name__ == '__main__':
    sys.exit(main())
