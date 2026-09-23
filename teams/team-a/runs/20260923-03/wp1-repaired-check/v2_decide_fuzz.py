#!/usr/bin/env python3
"""Item 2 (wp1-repaired-check): fuzz of v2's acceptance path decide() and of traverse().

Own harness.  The v2 module is loaded from the sha256-checked copy in ./object_under_attack/
(the OBJECT UNDER ATTACK; information only, never evidence for 147/32).

Property P (what acceptance must imply):  decide(boxes, results, error) returns verdict True
  ==> error is None, N = len(boxes) >= 1, results contains exactly one dict per id 0..N-1 (and
      nothing else), each with its own box, status 'complete', nfails 0 (and no fails).
Part 1: 29 targeted mutations of a valid synthetic result list (must reject) + the valid list
        (must accept).  Part 2: 20000 random mutations; P is asserted for every accepted case.
Part 3: traverse() with a real process pool (<= 2 workers) and hostile solve functions from
        ./fuzz_helpers.py: exception in one task, a worker that dies (os._exit), a wrong id,
        a duplicate id, a None result, a slow task + test interrupt hook, and an interrupt hook
        after ALL tasks returned (information: sound, all tasks complete).
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/wp1-repaired-check/v2_decide_fuzz.py
Expected final line: DECIDE FUZZ: ... violations 0
"""
import hashlib, importlib.util, os, random, sys, copy

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.join(HERE, 'object_under_attack', 'wp_verify_v2.py')
V2_SHA = '67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068'


def load():
    global V2
    if os.environ.get('WP1_MUTANT') == 'no_sigterm_ignore':   # causal control for the hang
        V2 = os.path.join(HERE, 'mutant_no_sigterm_ignore', 'wp_verify_v2.py')
        print('MUTANT', hashlib.sha256(open(V2, 'rb').read()).hexdigest()[:16], file=sys.stderr)
    else:
        with open(V2, 'rb') as f:
            if hashlib.sha256(f.read()).hexdigest() != V2_SHA:
                raise SystemExit('object copy hash mismatch')
    sys.path.insert(0, os.path.dirname(V2))
    sys.path.insert(0, HERE)
    import wp_verify_v2 as m          # plain import so that spawned pool workers can import it
    if os.path.abspath(m.__file__) != os.path.abspath(V2):
        raise SystemExit('imported a different wp_verify_v2')
    return m


def valid_result(tid, box, nodes_split=3):
    s = nodes_split
    return {'id': tid, 'box': box, 'status': 'complete', 'nodes': 2 * s + 1, 'closed': s,
            'empty': 1, 'split': s, 'fails': [], 'nfails': 0, 'left_on_stack': 0}


def prop_ok(boxes, results, error):
    N = len(boxes)
    if error is not None or N < 1:
        return False
    ids = [r.get('id') if isinstance(r, dict) else None for r in results]
    if sorted(i for i in ids if isinstance(i, int)) != list(range(N)) or len(ids) != N:
        return False
    for r in results:
        if tuple(r.get('box', ())) != tuple(boxes[r['id']]):
            return False
        if r.get('status') != 'complete' or r.get('nfails', 0) != 0 or r.get('fails'):
            return False
    return True


def safe_decide(m, boxes, results, error):
    try:
        v = m.decide(boxes, results, error)
        return v[0], v[1]
    except Exception as e:
        return False, 'exception ' + type(e).__name__


def main():
    m = load()
    violations = []
    boxes, half, TMs = m.build_tasks(2, 6, 2, 2)     # N = 8 synthetic boxes
    N = len(boxes)
    base = [valid_result(i, boxes[i]) for i in range(N)]
    random.seed(20260923)
    # ---- Part 1
    v, code = safe_decide(m, boxes, copy.deepcopy(base), None)
    print('P1 valid complete list:', v, code)
    if not v:
        violations.append('valid list rejected (sanity)')
    muts = []
    def mut(name, f, err=None):
        r = copy.deepcopy(base)
        r = f(r)
        muts.append((name, r, err))
    mut('drop one', lambda r: r[1:])
    mut('drop all', lambda r: [])
    mut('duplicate one', lambda r: r + [copy.deepcopy(r[0])])
    mut('replace by duplicate', lambda r: r[:-1] + [copy.deepcopy(r[0])])
    mut('extra id N', lambda r: r + [valid_result(N, boxes[0])])
    mut('id -1', lambda r: r[:-1] + [dict(r[-1], id=-1)])
    mut('id str', lambda r: r[:-1] + [dict(r[-1], id=str(N - 1))])
    mut('id float', lambda r: r[:-1] + [dict(r[-1], id=float(N - 1))])
    mut('id None', lambda r: r[:-1] + [dict(r[-1], id=None)])
    mut('wrong box', lambda r: r[:-1] + [dict(r[-1], box=boxes[0])])
    mut('box missing', lambda r: r[:-1] + [{k: v for k, v in r[-1].items() if k != 'box'}])
    for st in ('failed', 'budget-exhausted', 'stack-not-empty', None, 'COMPLETE', 'complete '):
        mut(f'status {st!r}', lambda r, st=st: r[:-1] + [dict(r[-1], status=st)])
    mut('status missing', lambda r: r[:-1] + [{k: v for k, v in r[-1].items() if k != 'status'}])
    mut('complete but nfails 1', lambda r: r[:-1] + [dict(r[-1], nfails=1)])
    mut('complete but nfails -1', lambda r: r[:-1] + [dict(r[-1], nfails=-1)])
    mut('nodes off by one', lambda r: r[:-1] + [dict(r[-1], nodes=r[-1]['nodes'] + 1)])
    mut('leaves != split+1', lambda r: r[:-1] + [dict(r[-1], closed=r[-1]['closed'] + 1, nodes=r[-1]['nodes'] + 1)])
    mut('left_on_stack 1', lambda r: r[:-1] + [dict(r[-1], left_on_stack=1)])
    mut('counts missing', lambda r: r[:-1] + [{k: v for k, v in r[-1].items() if k not in ('closed',)}])
    mut('non-dict result', lambda r: r[:-1] + [('x',)])
    mut('None result', lambda r: r[:-1] + [None])
    mut('error with complete list', lambda r: r, ('interrupted', 'x'))
    mut('worker-failure with complete list', lambda r: r, ('worker-failure', 'x'))
    for name, r, err in muts:
        v, code = safe_decide(m, boxes, r, err)
        bad = v   # every mutation must be rejected
        print(f"  {name:36s} -> {'ACCEPT' if v else 'reject'} ({code})")
        if bad:
            violations.append('mutation accepted: ' + name)
    v, code = safe_decide(m, [], [], None)
    print(f"  {'N = 0, no results':36s} -> {'ACCEPT' if v else 'reject'} ({code})")
    if v:
        violations.append('N=0 accepted')
    # information: bool id True is an int in Python (== 1); identities with negative counts
    r = copy.deepcopy(base); r[1] = dict(r[1], id=True)
    v, code = safe_decide(m, boxes, r, None)
    print(f"  info: id True in place of 1 -> {'ACCEPT' if v else 'reject'} (True == 1; same task index)")
    r = copy.deepcopy(base); r[0] = dict(r[0], nodes=-1, closed=0, empty=0, split=-1)
    v, code = safe_decide(m, boxes, r, None)
    print(f"  info: negative counters satisfying identities -> {'ACCEPT' if v else 'reject'} "
          f"(identities are consistency checks only; solve_task never yields negative counts)")
    # ---- Part 2 random
    acc = 0
    ops = ['drop', 'dup', 'swapbox', 'status', 'nfails', 'id', 'counts', 'err', 'extra', 'shuffle']
    for k in range(20000):
        r = copy.deepcopy(base)
        err = None
        for _ in range(random.randint(0, 3)):
            op = random.choice(ops)
            if op == 'drop' and r:
                r.pop(random.randrange(len(r)))
            elif op == 'dup' and r:
                r.append(copy.deepcopy(random.choice(r)))
            elif op == 'swapbox' and r:
                i = random.randrange(len(r)); r[i] = dict(r[i], box=random.choice(boxes))
            elif op == 'status' and r:
                i = random.randrange(len(r)); r[i] = dict(r[i], status=random.choice(['complete', 'failed', 'budget-exhausted', 'x']))
            elif op == 'nfails' and r:
                i = random.randrange(len(r)); r[i] = dict(r[i], nfails=random.choice([0, 1, 2, -1]))
            elif op == 'id' and r:
                i = random.randrange(len(r)); r[i] = dict(r[i], id=random.randrange(-1, N + 1))
            elif op == 'counts' and r:
                i = random.randrange(len(r)); key = random.choice(['nodes', 'closed', 'empty', 'split', 'left_on_stack'])
                r[i] = dict(r[i], **{key: r[i][key] + random.choice([-1, 1])})
            elif op == 'err':
                err = random.choice([None, ('interrupted', 'x'), ('worker-failure', 'y')])
            elif op == 'extra':
                r.append(valid_result(random.randrange(N), random.choice(boxes)))
            elif op == 'shuffle':
                random.shuffle(r)
        v, code = safe_decide(m, boxes, r, err)
        if v:
            acc += 1
            if not prop_ok(boxes, r, err):
                violations.append(f'random case {k} accepted but violates P')
    print(f"Part 2: 20000 random mutations, {acc} accepted, all accepted satisfy P: "
          f"{not any(x.startswith('random') for x in violations)}")
    # ---- Part 3 traverse with hostile solve functions (real pool, 2 workers)
    sys.path.insert(0, HERE)
    import fuzz_helpers as fh
    pts = [(3, 3, 1)]
    init = (pts, 2, 6, 1)
    boxes8, _, _ = m.build_tasks(2, 6, 2, 2)
    cases = [('exception in task 3', fh.solve_raise, None),
             ('task 3 returns id 2', fh.solve_wrong_id, None),
             ('task 3 returns None', fh.solve_none, None),
             ('task 3 returns status budget', fh.solve_budget, None),
             ('slow tasks + interrupt hook after 2', fh.solve_slow, 2)]
    for name, solve, hook in cases:
        del m.INTERRUPTED[:]
        res, err = m.traverse(boxes8, init, 2, 2, 2, 1, None, test_interrupt_after=hook,
                              solve=solve, progress=False)
        v, code = safe_decide(m, boxes8, res, err)
        print(f"  traverse: {name:36s} -> {'ACCEPT' if v else 'reject'} ({code}); returned {len(res)}")
        if v:
            violations.append('traverse accepted: ' + name)
    del m.INTERRUPTED[:]
    res, err = m.traverse(boxes8, init, 2, 2, 2, 1, None, test_interrupt_after=None,
                          solve=m.solve_task, progress=False)
    v, code = safe_decide(m, boxes8, res, err)
    print(f"  traverse: real solve_task tiny_true (sanity)      -> {'ACCEPT' if v else 'reject'} ({code})")
    if not v:
        violations.append('sanity traverse rejected')
    del m.INTERRUPTED[:]
    res, err = m.traverse(boxes8, init, 2, 2, 2, 1, None, test_interrupt_after=len(boxes8),
                          solve=m.solve_task, progress=False)
    v, code = safe_decide(m, boxes8, res, err)
    print(f"  info: interrupt hook after ALL {len(boxes8)} tasks returned -> {'ACCEPT' if v else 'reject'} ({code}); "
          f"all tasks complete: {len(res) == len(boxes8)}")
    del m.INTERRUPTED[:]
    # worker death: run in its own session with a watchdog. On CPython 3.14/macOS the pool's
    # broken-pool cleanup sends SIGTERM (Process.terminate) to surviving workers, which v2's
    # worker_init ignores -> shutdown(wait=True) can hang (LIVENESS, never an acceptance).
    import subprocess, signal as sg
    pr = subprocess.Popen([sys.executable, os.path.abspath(__file__), '--die-case'],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                          start_new_session=True)
    try:
        so, se = pr.communicate(timeout=120)
        hang = False
    except subprocess.TimeoutExpired:
        # show the survivor state before killing (information)
        os.killpg(pr.pid, sg.SIGKILL)
        so, se = pr.communicate()
        hang = True
    acc_die = 'ACCEPT' in so
    print(f"  traverse: worker dies in task 3 (subprocess) -> "
          f"{'HANG >120 s, killed by watchdog (liveness only)' if hang else so.strip()[:90]}")
    if acc_die:
        violations.append('traverse accepted: worker dies')
    print(f"DECIDE FUZZ: {len(muts) + 1} targeted, 20000 random, {len(cases)} hostile pools; violations {len(violations)}")
    for x in violations[:10]:
        print('  VIOLATION', x)
    return 1 if violations else 0


def die_case():
    m = load()
    sys.path.insert(0, HERE)
    import fuzz_helpers as fh
    boxes8, _, _ = m.build_tasks(2, 6, 2, 2)
    res, err = m.traverse(boxes8, ([(3, 3, 1)], 2, 6, 1), 2, 2, 2, 1, None, solve=fh.solve_die,
                          progress=False)
    v, code = safe_decide(m, boxes8, res, err)
    print(f"{'ACCEPT' if v else 'reject'} ({code}); returned {len(res)}", flush=True)


if __name__ == '__main__':
    if '--die-case' in sys.argv:
        die_case()
        sys.exit(0)
    sys.exit(main())
