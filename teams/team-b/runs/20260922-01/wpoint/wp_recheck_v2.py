#!/usr/bin/env python3
"""wp_recheck_v2.py -- repaired second exact checker (successor of the frozen wp_recheck.py).

Team B worker `wpoint`; run 20260923-01, queue task B-20260923-003.  Python 3.12 stdlib only;
integers only.  Same author as wp_verify_v2.py, so this is NOT an independent audit; it is a
second implementation of the decision (all 4 corners x 4 inequalities, no corner selection,
own scales and own top grid).  The kernel functions qmax_le0, surely_in, rfloor are verbatim
from wp_recheck.py; the box sequence of check_top is unchanged (a split counter is added).

WP-1 also affected wp_recheck.py (--grid 0 or negative gave zero tasks and VERIFIED).  Repairs:
positive --grid/--procs guards, strict certificate parsing (plain decimal integers, K >= 0,
Lint >= 1, W0 >= 1, n >= 0, exactly 4 + 3n tokens), all exact checks before traversal, task
ids with echo of the box, per-task status and tree identities (nodes = leaves + splits,
leaves = splits + 1), interrupt / worker-failure handling; VERIFIED only if all g^3 tasks
complete.  Final line "VERIFIED ..." (exit 0) or "NOT VERIFIED: <reason>: ..." (exit 1/2/3).
Usage: python wp_recheck_v2.py CERT [--procs 10] [--grid 8] [--log out.json]
"""
import sys, os, time, argparse, hashlib, json, re, signal
import concurrent.futures as cf
from concurrent.futures.process import BrokenProcessPool

VERSION = "wp_recheck_v2 (2026-09-23, WP-1 repair)"
TM_NUM, TM_LOG = 1697, 12
EXTRA_S, EXTRA_T = 30, 40
W = {}


def qmax_le0(a, b, c, t0, t1, TT):
    """exact: max over t in [t0/TT, t1/TT] of a t^2 + b t + c <= 0 ?  (a,b,c integers)"""
    # values at endpoints, scaled by TT^2 > 0
    if a * t0 * t0 + b * t0 * TT + c * TT * TT > 0:
        return False
    if a * t1 * t1 + b * t1 * TT + c * TT * TT > 0:
        return False
    if a < 0:
        # vertex t* = -b/(2a) = b/(2|a|); interior iff t0/TT < t* < t1/TT
        if 2 * (-a) * t0 < b * TT < 2 * (-a) * t1:
            if b * b > 4 * a * c:        # vertex value c - b^2/(4a) > 0  (a < 0)
                return False
    return True


def surely_in(px, py, xs, ys, t0, t1):
    """p in S(c, 2 atan t) for all c in [xs[0],xs[1]] x [ys[0],ys[1]], t in [t0,t1]?
    coordinates at scale 2^S (integers), t at scale 2^T.  All 16 tests."""
    S2 = W['ONE']            # 1 at scale 2^S  (so 1/2 = S2 >> 1)
    TT = W['TT']
    for kx in xs:
        for ky in ys:
            dx, dy = kx - px, ky - py
            # g1 = dx(1-t^2) + 2 dy t  = -dx t^2 + 2dy t + dx
            # g2 = -2dx t + dy(1-t^2)  = -dy t^2 - 2dx t + dy
            # constraint: +-2 g - (1+t^2) S2 <= 0  (S2 carries the scale of dx, dy)
            for (a, b, c) in ((-dx, 2 * dy, dx), (-dy, -2 * dx, dy)):
                for sg in (1, -1):
                    if not qmax_le0(2 * sg * a - S2, 2 * sg * b, 2 * sg * c - S2, t0, t1, TT):
                        return False
    return True


def rfloor(t0):
    """floor of r(t0) * 2^S, r(t) = (1 - t^2 + 2t) / (2(1+t^2)), t0 at scale 2^T."""
    TT, ONE = W['TT'], W['ONE']
    num = (TT * TT - t0 * t0 + 2 * t0 * TT) * ONE
    den = 2 * (TT * TT + t0 * t0)
    return num // den


def check_top(task):
    tid, box = task
    x0, x1, y0, y1, t0, t1 = box
    pts = W['P']; W0 = W['W0']; ONE = W['ONE']
    half2 = ONE * ONE            # (sqrt2/2)^2 = 1/2 at scale 2^(2S) is ONE^2 / 2 -> compare 2*dist^2 > ONE^2
    stack = [(x0, x1, y0, y1, t0, t1, None, 0)]
    nodes = closed = empty = split = 0
    fail = None
    while stack:
        x0, x1, y0, y1, t0, t1, cand, got = stack.pop()
        nodes += 1
        r = rfloor(t0)
        if x0 < r:
            x0 = r
        if y0 < r:
            y0 = r
        if x0 > x1 or y0 > y1:
            empty += 1
            continue
        if cand is None:
            cand = pts
        keep = []
        add = 0
        for p in cand:
            px, py, w = p
            ex = x0 - px if px < x0 else (px - x1 if px > x1 else 0)
            ey = y0 - py if py < y0 else (py - y1 if py > y1 else 0)
            if 2 * (ex * ex + ey * ey) > half2:
                continue
            if surely_in(px, py, (x0, x1), (y0, y1), t0, t1):
                add += w
            else:
                keep.append(p)
        got += add
        if got >= W0:
            closed += 1
            continue
        wx, wy, wt = x1 - x0, y1 - y0, ((t1 - t0) << W['S']) >> W['T']
        if max(wx, wy) < 4 and t1 - t0 < 4:
            fail = (x0, x1, y0, y1, t0, t1, got)
            break
        if wx >= wy and wx >= wt and wx >= 2:
            m = (x0 + x1) // 2
            stack.append((x0, m, y0, y1, t0, t1, keep, got)); stack.append((m, x1, y0, y1, t0, t1, keep, got))
        elif wy >= wt and wy >= 2:
            m = (y0 + y1) // 2
            stack.append((x0, x1, y0, m, t0, t1, keep, got)); stack.append((x0, x1, m, y1, t0, t1, keep, got))
        else:
            m = (t0 + t1) // 2
            stack.append((x0, x1, y0, y1, t0, m, keep, got)); stack.append((x0, x1, y0, y1, m, t1, keep, got))
        split += 1
    status = 'failed' if fail is not None else ('complete' if not stack else 'stack-not-empty')
    return {'id': tid, 'box': box, 'status': status, 'nodes': nodes, 'closed': closed,
            'empty': empty, 'split': split, 'fail': fail, 'left_on_stack': len(stack)}


def init(payload):
    for name in ('SIGINT', 'SIGBREAK', 'SIGTERM'):
        sig = getattr(signal, name, None)
        if sig is not None:
            try:
                signal.signal(sig, signal.SIG_IGN)
            except (OSError, ValueError):
                pass
    W.update(payload)


INT = re.compile(r'-?[0-9]+\Z')
FLAG = []


def main(argv=None):
    t_start = time.time()

    def reject(code, detail, rc, rec=None, path=None):
        print(f"NOT VERIFIED: {code}: {detail}")
        if path:
            rec = dict(rec or {}); rec.update({'status': 'NOT VERIFIED', 'reason': code,
                                               'detail': detail, 'exit_code': rc})
            _log(path, rec)
        return rc

    class P(argparse.ArgumentParser):
        def error(self, message):
            print(f"NOT VERIFIED: invalid-option: {message}"); sys.stdout.flush(); sys.exit(2)
    ap = P(description=VERSION)
    ap.add_argument('cert')
    ap.add_argument('--procs', type=int, default=10)
    ap.add_argument('--grid', type=int, default=8)
    ap.add_argument('--log', default=None)
    a = ap.parse_args(argv)
    if not 1 <= a.procs <= 61:
        return reject('invalid-option', f'procs = {a.procs} not in 1..61', 2)
    if a.grid < 1:
        return reject('invalid-option', f'grid = {a.grid} < 1', 2)
    rec = {'verifier': VERSION, 'verifier_sha256': _sha(os.path.abspath(__file__)),
           'certificate': a.cert, 'options': {'procs': a.procs, 'grid': a.grid},
           'status': 'RUNNING'}
    _log(a.log, rec)
    for name in ('SIGINT', 'SIGBREAK', 'SIGTERM'):
        sig = getattr(signal, name, None)
        if sig is not None:
            try:
                signal.signal(sig, lambda s, f: FLAG.append(s))
            except (OSError, ValueError):
                pass
    try:
        raw = open(a.cert, 'rb').read()
        toks = raw.decode('ascii').split()
    except (OSError, UnicodeDecodeError) as e:
        return reject('malformed-certificate', repr(e), 2, rec, a.log)
    rec['certificate_sha256'] = hashlib.sha256(raw).hexdigest()
    if len(toks) < 4 or not all(INT.match(tk) for tk in toks):
        return reject('malformed-certificate', 'tokens must be >= 4 plain decimal integers', 2, rec, a.log)
    K, Lint, W0, n = (int(v) for v in toks[:4])
    if not (0 <= K <= 1024 and Lint >= 1 and W0 >= 1 and n >= 0 and len(toks) == 4 + 3 * n):
        return reject('malformed-certificate', f'K={K} Lint={Lint} W0={W0} n={n} tokens={len(toks)}', 2, rec, a.log)
    P_ = [(int(toks[4 + 3 * i]), int(toks[5 + 3 * i]), int(toks[6 + 3 * i])) for i in range(n)]
    ok = True
    wt = {}
    for (x, y, w) in P_:
        ok &= w > 0 and 0 <= x <= Lint and 0 <= y <= Lint and (x, y) not in wt
        wt[(x, y)] = w
    for (x, y, w) in P_:           # full dihedral group of the square, all 8 images
        for (u, v) in ((Lint - x, y), (x, Lint - y), (Lint - x, Lint - y), (y, x), (Lint - y, x),
                       (y, Lint - x), (Lint - y, Lint - x)):
            ok &= wt.get((u, v)) == w
    total = sum(w for (_, _, w) in P_)
    ok &= total < 17 * W0
    ok &= (TM_NUM + (1 << TM_LOG)) ** 2 > 2 * (1 << TM_LOG) ** 2 and TM_NUM < (1 << TM_LOG)
    ok &= 2 * Lint >= 3 * (1 << K)          # L/2 >= 3/4 > sqrt2/2: upper containment implied
    print(f"{VERSION}; certificate sha256 {rec['certificate_sha256']}")
    print(f"L = {Lint}/2^{K}; {n} points; W0 = {W0}; total = {total} (17 W0 - total = {17 * W0 - total})")
    print("exact checks (8 D4 images, positivity, inside, distinct, total < 17 W0, TM, L >= 3/2):",
          "PASS" if ok else "FAIL")
    if not ok:
        return reject('exact-check-failed', 'see line above', 1, rec, a.log)
    S = K + EXTRA_S; T = TM_LOG + EXTRA_T
    ONE, TT = 1 << S, 1 << T
    pts = [(x << (S - K), y << (S - K), w) for (x, y, w) in P_]
    half = Lint << (S - K - 1)
    TMs = TM_NUM << (T - TM_LOG)
    g = a.grid
    bx = [half * i // g for i in range(g + 1)]
    bt = [TMs * i // g for i in range(g + 1)]
    assert bx[0] == 0 and bx[-1] == half and bt[0] == 0 and bt[-1] == TMs
    assert all(bx[i] <= bx[i + 1] and bt[i] <= bt[i + 1] for i in range(g))
    boxes = [(bx[i], bx[i + 1], bx[j], bx[j + 1], bt[k], bt[k + 1])
             for i in range(g) for j in range(g) for k in range(g)]
    N = len(boxes)
    results, error = [], None
    ex = cf.ProcessPoolExecutor(max_workers=a.procs, initializer=init,
                                initargs=({'P': pts, 'W0': W0, 'ONE': ONE, 'TT': TT, 'S': S, 'T': T},))
    try:
        pending = {ex.submit(check_top, (tid, b)) for tid, b in enumerate(boxes)}
        print(f"traversal started: {N} tasks submitted", flush=True)
        while pending and error is None:
            if FLAG:
                error = ('interrupted', f'signal {FLAG[0]}'); break
            done, pending = cf.wait(pending, timeout=0.5, return_when=cf.FIRST_COMPLETED)
            for fut in done:
                try:
                    res = fut.result()
                except BrokenProcessPool as e:
                    error = ('worker-failure', repr(e)); break
                except Exception as e:
                    error = ('worker-failure', repr(e)); break
                results.append(res)
                if res['fail'] is not None:
                    error = ('failing-box', f"task {res['id']}"); break
    except KeyboardInterrupt:
        error = ('interrupted', 'KeyboardInterrupt')
    finally:
        ex.shutdown(wait=True, cancel_futures=True)
    # ---- acceptance: every task id exactly once, complete, identities hold
    seen = [0] * N
    nodes = closed = empty = split = complete = 0
    bad = []
    fail = None
    for r in results:
        tid = r['id']
        if not (isinstance(tid, int) and 0 <= tid < N) or seen[tid]:
            bad.append(f'bad or duplicate task id {tid}'); continue
        seen[tid] = 1
        nodes += r['nodes']; closed += r['closed']; empty += r['empty']; split += r['split']
        if tuple(r['box']) != boxes[tid]:
            bad.append(f'task {tid} box mismatch')
        if r['fail'] is not None:
            fail = r['fail']
        elif r['status'] == 'complete' and r['left_on_stack'] == 0 and \
                r['nodes'] == r['closed'] + r['empty'] + r['split'] and \
                r['closed'] + r['empty'] == r['split'] + 1:
            complete += 1
        else:
            bad.append(f"task {tid} status {r['status']} or tree identity violated")
    missing = N - sum(seen)
    stats = {'top_level_tasks': N, 'tasks_returned': len(results), 'tasks_complete': complete,
             'tasks_missing': missing, 'nodes': nodes, 'closed': closed, 'empty': empty,
             'split': split}
    rec['stats'] = stats
    rec['elapsed_seconds'] = round(time.time() - t_start, 1)
    print(f"top boxes {N}, returned {len(results)}, complete {complete}, missing {missing}; nodes {nodes}, "
          f"closed {closed}, empty {empty}, split {split}, time {time.time() - t_start:.1f}s")
    if fail is not None:
        x0, x1, y0, y1, t0, t1, got = fail
        print(f"FAIL near x={x0 / ONE:.9f} y={y0 / ONE:.9f} tau={t0 / TT:.9f} weight {got}/{W0}")
        return reject('failing-box', f'weight {got} < W0 = {W0}', 1, rec, a.log)
    if error is not None:
        return reject(error[0], error[1], 3, rec, a.log)
    if bad or missing or complete != N or N < 1:
        return reject('accounting-mismatch' if bad else 'incomplete-traversal',
                      '; '.join(bad[:3]) or f'{missing} tasks missing', 3, rec, a.log)
    print(f"VERIFIED (independent recheck): every closed unit square in [0,{Lint}/2^{K}]^2 has weight >= W0; "
          f"total < 17 W0; hence s_17 >= {Lint}/2^{K}.  All {N} top-level tasks complete.")
    rec.update({'status': 'VERIFIED', 'reason': 'verified', 'exit_code': 0})
    _log(a.log, rec)
    return 0


def _sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def _log(path, rec):
    if path:
        with open(path + '.tmp', 'w', encoding='utf-8', newline='\n') as f:
            json.dump(rec, f, indent=2); f.write('\n')
        os.replace(path + '.tmp', path)


if __name__ == '__main__':
    sys.exit(main())
