#!/usr/bin/env python3
"""thr_verify.py -- EXACT-INTEGER verifier for mixed point / k-out-of-m threshold charges on
strict cores of freely rotated unit squares (box tree over all centres and all angles).

Team B worker `thresh`, run 20260924-02, queue task B-20260924-007 (threshold-feature pilot).
Python 3.12 standard library only.  Every mathematical decision is an exact comparison of
Python integers.  Floats appear only in printed summaries.  Never run with `python -O`
(no assert is load-bearing, but keep the convention).

DERIVATION.  The geometric kernel (clip, surely-in test, traversal, complete-task accounting)
is the kernel of Team B's wp_verify_v2.py (teams/team-b/runs/20260922-01/wpoint/, sha256
67d20201...f068, proof WP147_PROOF_v2.tex) with exactly two generalisations:
  (1) the charged set is the CORE  Q(c,theta) = c + R_theta [-h,h]^2  (0 < h <= 1/2) of the
      parent unit square P(c,theta) = c + R_theta [-1/2,1/2]^2; the parent domain (clip,
      containment in [0,L]^2) is unchanged.  With h = 1/2 the traversal is identical to
      wp_verify_v2.py (regression control: same node counts on WP_L1176_256.txt).
  (2) the charge is  C(Q) = sum_i w_i 1{p_i in Q} + sum_f W_f 1{|H_f cap Q| >= k_f}
      (features f with member sites H_f, threshold k_f, weight W_f).  A node carries the
      sure-in counts of the features touched on its root path; a feature's weight is added
      exactly once, when its sure count reaches k_f.
The mathematics is in THRESHOLD_LEMMA.tex (Theorem 1 counting lemma, Lemma 5 kernel,
Proposition 7 soundness).

Certificate format (ASCII, whitespace separated):
    THR1
    K Lint Hint W0 n nf
    X Y w                 (n lines: site (X,Y)/2^K, point weight w >= 0)
    k W m i_1 ... i_m     (nf lines: feature with threshold k, weight W >= 1, m distinct
                           member site indices 0 <= i < n, 1 <= k <= m)
L = Lint/2^K, h = Hint/2^K (core half side), budget = sum w + sum W*floor(m/k).

Acceptance (VERIFIED, exit 0) requires: strict parse; exact checks (sites distinct and in
[0,L]^2, weights >= 0, feature well-formedness, D4 invariance of sites, weights and of the
feature multiset, budget < nsq*W0, 0 < 2 Hint <= 2^K, L >= 3/2, sqrt2-1 < TM < 1); and every
top-level task complete (tree identities, no failure, no interrupt, no worker failure).
Conclusion: every parent pose in [0,L]^2 has core charge >= W0.  If 2 Hint < 2^K (strict
cores) no admissible packing of nsq unit squares in [0,L]^2 exists (hence s_nsq > L with
attainment); if 2 Hint = 2^K (whole squares) s_nsq >= L (dilation lemma).

Usage: python thr_verify.py CERT [--nsq 17] [--procs 3] [--grid 16] [--tgrid 8]
       [--minw 1e-7] [--maxfail 1] [--node-budget N] [--log out.json] [--failout f.json]
"""
import sys, os, time, argparse, hashlib, json, re, signal
from fractions import Fraction
import concurrent.futures as cf
from concurrent.futures.process import BrokenProcessPool

VERSION = "thr_verify v1 (2026-09-24, thresh pilot)"
TMN, TMD_LOG = 1697, 12          # TM = 1697 / 2^12
EXTRA = 34                       # extra binary digits for box coordinates
MAX_PROCS = 61

G = {}                           # per-process globals

EXIT_OK, EXIT_MATH, EXIT_INPUT, EXIT_INCOMPLETE = 0, 1, 2, 3


# ----------------------------------------------------------------------------------------
# geometry kernel (wp_verify_v2.py kernel; half side 1/2 of the charged set replaced by h)
# ----------------------------------------------------------------------------------------
def init_globals(sites, feats, K, Lint, Hint, W0):
    S = K + EXTRA
    T = TMD_LOG + EXTRA
    G['S'], G['T'] = S, T
    G['HC'] = Hint << (S - K)                   # core half side h at scale 2^S
    # sites that can matter: positive weight or member of a feature
    memb = [[] for _ in sites]
    for fi, (k, W, mem) in enumerate(feats):
        for i in mem:
            memb[i].append(fi)
    G['PTS'] = [(x << (S - K), y << (S - K), w, tuple(memb[i]))
                for i, (x, y, w) in enumerate(sites) if w > 0 or memb[i]]
    G['FK'] = [k for (k, W, mem) in feats]
    G['FW'] = [W for (k, W, mem) in feats]
    G['W0'] = W0
    G['E0'] = 1 << (2 * T)                      # constant term scale
    G['CIRC2'] = 2 * G['HC'] * G['HC']          # (h sqrt2)^2 at scale 2^(2S): circumscribed disc
    G['INSC2'] = G['HC'] * G['HC']              # h^2 at scale 2^(2S): inscribed disc


def rlow(t0):
    """Integer R at scale 2^S with R/2^S <= r(t0) = (1-t0^2+2 t0)/(2(1+t0^2)) (PARENT
    containment radius), t0 an integer at scale 2^T.  Exact floor."""
    S, T = G['S'], G['T']
    one = 1 << (2 * T)
    num = (one - t0 * t0 + 2 * t0 * (1 << T)) << S
    den = 2 * (one + t0 * t0)
    return num // den            # floor: num,den > 0


def process_box(x0, x1, y0, y1, t0, t1, cand):
    """Returns (status, sure_point_weight, sure_feature_lists, undecided_list, x0, y0).
    status -1: no admissible parent placement in the box (after the parent clip)."""
    S, T, H, E0 = G['S'], G['T'], G['HC'], G['E0']
    r = rlow(t0)
    if x0 < r:
        x0 = r
    if y0 < r:
        y0 = r
    if x0 > x1 or y0 > y1:
        return -1, 0, None, None, x0, y0
    a0, b0 = t0 * t0, t0 << T
    a1, b1 = t1 * t1, t1 << T
    TT = 1 << T
    CIRC2 = G['CIRC2']
    INSC2 = G['INSC2']
    sure = 0
    suref = []
    und = []
    for pt in cand:
        px, py, w, fids = pt
        # --- cheap exact filters -------------------------------------------
        ex = x0 - px if px < x0 else (px - x1 if px > x1 else 0)
        ey = y0 - py if py < y0 else (py - y1 if py > y1 else 0)
        if ex * ex + ey * ey > CIRC2:        # |p-c| > h sqrt2 for all c: surely out
            continue
        fx = px - x0 if px - x0 > x1 - px else x1 - px
        fy = py - y0 if py - y0 > y1 - py else y1 - py
        if fx * fx + fy * fy <= INSC2:       # p in the inscribed disc of every core: surely in
            sure += w
            if fids:
                suref.append(fids)
            continue
        # --- exact quadratic tests ------------------------------------------
        ok = True
        # F1 at (x0,y0)
        DX = px - x0; DY = py - y0
        A = -(DX + H); B = 2 * DY; C = DX - H
        if A * a0 + B * b0 + C * E0 > 0 or A * a1 + B * b1 + C * E0 > 0:
            ok = False
        elif A < 0 and B * B > 4 * A * C and 2 * (-A) * t0 < B * TT < 2 * (-A) * t1:
            ok = False
        if ok:
            # F2 at (x1,y1)
            DX = px - x1; DY = py - y1
            A = DX - H; B = -2 * DY; C = -DX - H
            if A * a0 + B * b0 + C * E0 > 0 or A * a1 + B * b1 + C * E0 > 0:
                ok = False
            elif A < 0 and B * B > 4 * A * C and 2 * (-A) * t0 < B * TT < 2 * (-A) * t1:
                ok = False
        if ok:
            # F3 at (x1,y0)
            DX = px - x1; DY = py - y0
            A = -(DY + H); B = -2 * DX; C = DY - H
            if A * a0 + B * b0 + C * E0 > 0 or A * a1 + B * b1 + C * E0 > 0:
                ok = False
            elif A < 0 and B * B > 4 * A * C and 2 * (-A) * t0 < B * TT < 2 * (-A) * t1:
                ok = False
        if ok:
            # F4 at (x0,y1)
            DX = px - x0; DY = py - y1
            A = DY - H; B = 2 * DX; C = -DY - H
            if A * a0 + B * b0 + C * E0 > 0 or A * a1 + B * b1 + C * E0 > 0:
                ok = False
            elif A < 0 and B * B > 4 * A * C and 2 * (-A) * t0 < B * TT < 2 * (-A) * t1:
                ok = False
        if ok:
            sure += w
            if fids:
                suref.append(fids)
        else:
            und.append(pt)
    return 0, sure, suref, und, x0, y0


def add_features(cnt, suref):
    """Feature bookkeeping.  cnt maps feature id -> number of its sites surely in along the
    root path (only touched features are stored).  Returns (new_cnt, added_weight); the
    weight W_f is added exactly when the count of f becomes equal to k_f.  cnt is never
    mutated (children of one node share it read-only)."""
    if not suref:
        return cnt, 0
    FK, FW = G['FK'], G['FW']
    new = dict(cnt)
    add = 0
    for fids in suref:
        for f in fids:
            c = new.get(f, 0) + 1
            new[f] = c
            if c == FK[f]:
                add += FW[f]
    return new, add


# ----------------------------------------------------------------------------------------
# traversal of one top-level task
# ----------------------------------------------------------------------------------------
def solve_task(task):
    """Depth-first bisection of one top-level box.
    task = (tid, (x0,x1,y0,y1,t0,t1), minw_s, minw_t, maxfail, node_budget or None).
    Status 'complete' only if the stack was emptied without any failure."""
    tid, box, minw_s, minw_t, maxfail, budget = task
    W0 = G['W0']
    S, T = G['S'], G['T']
    stack = [box + (G['PTS'], 0, {})]
    nodes = closed = empty = split = 0
    fails = []
    status = 'complete'
    while stack:
        if budget is not None and nodes >= budget:
            status = 'budget-exhausted'
            break
        x0, x1, y0, y1, t0, t1, cand, inh, cnt = stack.pop()
        nodes += 1
        st, sure, suref, und, x0, y0 = process_box(x0, x1, y0, y1, t0, t1, cand)
        if st == -1:
            empty += 1
            continue
        cnt, fadd = add_features(cnt, suref)
        tot = inh + sure + fadd
        if tot >= W0:
            closed += 1
            continue
        wx, wy = x1 - x0, y1 - y0
        wt = (3 * (t1 - t0) << S) >> (T + 1)
        if max(wx, wy) < minw_s and (t1 - t0) < minw_t:
            fails.append((x0, x1, y0, y1, t0, t1, tot))
            if len(fails) >= maxfail:
                break
            continue
        if wx >= wy and wx >= wt:
            if wx < 2:
                fails.append((x0, x1, y0, y1, t0, t1, tot)); break
            m = (x0 + x1) >> 1
            stack.append((x0, m, y0, y1, t0, t1, und, tot, cnt))
            stack.append((m, x1, y0, y1, t0, t1, und, tot, cnt))
        elif wy >= wt:
            if wy < 2:
                fails.append((x0, x1, y0, y1, t0, t1, tot)); break
            m = (y0 + y1) >> 1
            stack.append((x0, x1, y0, m, t0, t1, und, tot, cnt))
            stack.append((x0, x1, m, y1, t0, t1, und, tot, cnt))
        else:
            if t1 - t0 < 2:
                fails.append((x0, x1, y0, y1, t0, t1, tot)); break
            m = (t0 + t1) >> 1
            stack.append((x0, x1, y0, y1, t0, m, und, tot, cnt))
            stack.append((x0, x1, y0, y1, m, t1, und, tot, cnt))
        split += 1
    if fails:
        status = 'failed'
    elif status == 'complete' and stack:
        status = 'stack-not-empty'
    return {'id': tid, 'box': box, 'status': status, 'nodes': nodes, 'closed': closed,
            'empty': empty, 'split': split, 'fails': fails[:G.get('KEEPF', 5)],
            'nfails': len(fails), 'left_on_stack': len(stack)}


def worker_init(sites, feats, K, Lint, Hint, W0, keepf):
    for name in ('SIGINT', 'SIGBREAK', 'SIGTERM'):
        sig = getattr(signal, name, None)
        if sig is not None:
            try:
                signal.signal(sig, signal.SIG_IGN)
            except (OSError, ValueError):
                pass
    init_globals(sites, feats, K, Lint, Hint, W0)
    G['KEEPF'] = keepf


# ----------------------------------------------------------------------------------------
# input validation
# ----------------------------------------------------------------------------------------
class Reject(Exception):
    def __init__(self, code, detail, exit_code):
        super().__init__(detail)
        self.code, self.detail, self.exit_code = code, detail, exit_code


INT_RE = re.compile(r'-?[0-9]+\Z')
MAGIC = 'THR1'


def parse_cert_bytes(raw):
    """Strict parse.  Returns K, Lint, Hint, W0, sites, feats."""
    def bad(msg):
        raise Reject('malformed-certificate', msg, EXIT_INPUT)
    try:
        text = raw.decode('ascii')
    except UnicodeDecodeError:
        bad('certificate is not ASCII')
    toks = text.split()
    if not toks or toks[0] != MAGIC:
        bad(f'first token must be {MAGIC}')
    toks = toks[1:]
    if len(toks) < 6:
        bad('fewer than 6 header integers')
    for i, tk in enumerate(toks):
        if not INT_RE.match(tk):
            bad(f'token {i + 1} {tk[:20]!r} is not a plain decimal integer')
    K, Lint, Hint, W0, n, nf = (int(v) for v in toks[:6])
    if K < 0 or K > 1024:
        bad(f'K = {K} outside 0..1024')
    if Lint < 1:
        bad(f'Lint = {Lint} < 1')
    if Hint < 1:
        bad(f'Hint = {Hint} < 1')
    if W0 < 1:
        bad(f'W0 = {W0} < 1')
    if n < 0 or nf < 0:
        bad(f'n = {n}, nf = {nf}: negative count')
    pos = 6
    if len(toks) < pos + 3 * n:
        bad('truncated site list')
    sites = []
    for i in range(n):
        sites.append((int(toks[pos]), int(toks[pos + 1]), int(toks[pos + 2])))
        pos += 3
    feats = []
    for j in range(nf):
        if len(toks) < pos + 3:
            bad(f'truncated feature {j}')
        k, W, m = int(toks[pos]), int(toks[pos + 1]), int(toks[pos + 2])
        pos += 3
        if m < 1 or m > n:
            bad(f'feature {j}: m = {m} outside 1..n')
        if len(toks) < pos + m:
            bad(f'truncated feature {j} members')
        mem = tuple(int(toks[pos + t]) for t in range(m))
        pos += m
        feats.append((k, W, mem))
    if pos != len(toks):
        bad(f'{len(toks) - pos} trailing tokens')
    return K, Lint, Hint, W0, sites, feats


def d4_images(Lint, x, y):
    """The seven non-identity symmetries of [0,L]^2 applied to (x,y) (integer scale)."""
    return ((Lint - x, y), (x, Lint - y), (Lint - x, Lint - y), (y, x),
            (Lint - y, x), (y, Lint - x), (Lint - y, Lint - x))


def exact_checks(K, Lint, Hint, W0, sites, feats, nsq):
    """All integer checks.  Returns (list_of_failures, budget, parts)."""
    bad = []
    idx = {}
    for i, (x, y, w) in enumerate(sites):
        if w < 0:
            bad.append(f'negative weight at site {i}')
        if not (0 <= x <= Lint and 0 <= y <= Lint):
            bad.append(f'site {i} ({x},{y}) outside container')
        if (x, y) in idx:
            bad.append(f'duplicate site ({x},{y})')
        idx[(x, y)] = i
    # D4 invariance of sites and point weights; site permutation for each map
    perms = [[None] * len(sites) for _ in range(7)]
    for i, (x, y, w) in enumerate(sites):
        for g, (u, v) in enumerate(d4_images(Lint, x, y)):
            j = idx.get((u, v))
            if j is None or sites[j][2] != w:
                bad.append(f'sites/weights not D4-invariant: image ({u},{v}) of site {i}')
                break
            perms[g][i] = j
        if len(bad) > 20:
            break
    fcount = {}
    for j, (k, W, mem) in enumerate(feats):
        m = len(mem)
        if not (1 <= k <= m):
            bad.append(f'feature {j}: threshold k = {k} outside 1..m = {m}')
        if W < 1:
            bad.append(f'feature {j}: weight {W} < 1')
        if len(set(mem)) != m:
            bad.append(f'feature {j}: repeated member site')
        if any(not (0 <= i < len(sites)) for i in mem):
            bad.append(f'feature {j}: member index out of range')
        key = (k, W, frozenset(mem))
        fcount[key] = fcount.get(key, 0) + 1
        if len(bad) > 20:
            break
    if not bad:
        for g in range(7):
            img = {}
            for (k, W, S_), c in fcount.items():
                key = (k, W, frozenset(perms[g][i] for i in S_))
                img[key] = img.get(key, 0) + c
            if img != fcount:
                bad.append(f'feature multiset not invariant under D4 map {g + 1}')
                break
    ptot = sum(w for (_, _, w) in sites)
    ftot = sum(W * (len(mem) // k) for (k, W, mem) in feats if k >= 1)
    tot = ptot + ftot
    if not tot < nsq * W0:
        bad.append(f'budget {tot} >= {nsq} * W0 = {nsq * W0}')
    if not (0 < 2 * Hint <= (1 << K)):
        bad.append('core half side h must satisfy 0 < h <= 1/2')
    if not (TMN + (1 << TMD_LOG)) ** 2 > 2 * (1 << TMD_LOG) ** 2:
        bad.append('TM <= sqrt2 - 1')
    if not TMN < (1 << TMD_LOG):
        bad.append('TM >= 1')
    if not 2 * Lint >= 3 * (1 << K):
        bad.append('L < 3/2: upper containment not implied')
    return bad, tot, (ptot, ftot)


def positive_int(name):
    def conv(s):
        if not INT_RE.match(s.strip()):
            raise argparse.ArgumentTypeError(f'{name} must be an integer, got {s!r}')
        v = int(s)
        if v < 1:
            raise argparse.ArgumentTypeError(f'{name} must be >= 1, got {v}')
        return v
    return conv


def positive_decimal(s):
    try:
        v = Fraction(s.strip())
    except (ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError(f'minw must be a finite decimal, got {s!r}')
    if v <= 0:
        raise argparse.ArgumentTypeError(f'minw must be > 0, got {s!r}')
    return v


class GuardedParser(argparse.ArgumentParser):
    def error(self, message):
        print(f"NOT VERIFIED: invalid-option: {message}")
        sys.stdout.flush()
        sys.exit(EXIT_INPUT)


# ----------------------------------------------------------------------------------------
# tasks, traversal and the acceptance decision (as in wp_verify_v2.py)
# ----------------------------------------------------------------------------------------
def breakpoints(total, g):
    return [total * i // g for i in range(g + 1)]


def build_tasks(K, Lint, grid, tgrid):
    if grid < 1 or tgrid < 1:
        raise Reject('invalid-option', f'grid={grid}, tgrid={tgrid} must be >= 1', EXIT_INPUT)
    S = K + EXTRA
    T = TMD_LOG + EXTRA
    half = Lint << (S - K - 1)
    TMs = TMN << (T - TMD_LOG)
    bx, bt = breakpoints(half, grid), breakpoints(TMs, tgrid)
    for b, top in ((bx, half), (bt, TMs)):
        if b[0] != 0 or b[-1] != top or any(b[i] > b[i + 1] for i in range(len(b) - 1)):
            raise Reject('accounting-mismatch', 'breakpoints do not tile the domain', EXIT_INCOMPLETE)
    boxes = []
    for ix in range(grid):
        for iy in range(grid):
            for it in range(tgrid):
                boxes.append((bx[ix], bx[ix + 1], bx[iy], bx[iy + 1], bt[it], bt[it + 1]))
    if len(boxes) != grid * grid * tgrid or len(boxes) < 1:
        raise Reject('accounting-mismatch', 'wrong number of top-level boxes', EXIT_INCOMPLETE)
    return boxes, half, TMs


INTERRUPTED = []


def _on_signal(signum, frame):
    INTERRUPTED.append(signum)


def traverse(boxes, init_args, procs, minw_s, minw_t, maxfail, budget,
             test_interrupt_after=None, solve=solve_task, progress=True):
    results = []
    error = None
    nfail = 0
    ex = cf.ProcessPoolExecutor(max_workers=procs, initializer=worker_init, initargs=init_args)
    try:
        pending = set()
        for tid, box in enumerate(boxes):
            pending.add(ex.submit(solve, (tid, box, minw_s, minw_t, maxfail, budget)))
        if progress:
            print(f"traversal started: {len(boxes)} tasks submitted", flush=True)
        last = time.time()
        while pending:
            if INTERRUPTED:
                error = ('interrupted', f'signal {INTERRUPTED[0]} received after '
                         f'{len(results)} completed tasks'); break
            done, pending = cf.wait(pending, timeout=0.5, return_when=cf.FIRST_COMPLETED)
            for fut in done:
                try:
                    res = fut.result()
                except BrokenProcessPool as e:
                    error = ('worker-failure', f'process pool broken: {e!r}'); break
                except Exception as e:
                    error = ('worker-failure', f'exception in task: {e!r}'); break
                results.append(res)
                nfail += res.get('nfails', 0) if isinstance(res, dict) else 0
            if error:
                break
            if nfail >= maxfail:
                break
            if test_interrupt_after is not None and len(results) >= test_interrupt_after:
                INTERRUPTED.append('test-hook')
            if progress and time.time() - last > 60:
                print(f"  progress: {len(results)}/{len(boxes)} tasks returned", flush=True)
                last = time.time()
        if not error and INTERRUPTED and pending:
            error = ('interrupted', f'signal {INTERRUPTED[0]} received after '
                     f'{len(results)} completed tasks')
    except KeyboardInterrupt:
        error = ('interrupted', f'KeyboardInterrupt after {len(results)} completed tasks')
    except Exception as e:
        error = ('worker-failure', f'{e!r}')
    finally:
        ex.shutdown(wait=True, cancel_futures=True)
    return results, error


def decide(boxes, results, error):
    N = len(boxes)
    stats = {'top_level_tasks': N, 'tasks_returned': len(results), 'tasks_complete': 0,
             'nodes': 0, 'closed': 0, 'empty': 0, 'split': 0, 'failures': 0}
    fails = []
    seen = [False] * N
    problems = []
    for r in results:
        if not isinstance(r, dict):
            problems.append(('accounting-mismatch', 'malformed task result')); continue
        tid = r.get('id')
        if not isinstance(tid, int) or not 0 <= tid < N:
            problems.append(('accounting-mismatch', f'unknown task id {tid!r}')); continue
        if seen[tid]:
            problems.append(('accounting-mismatch', f'duplicate result for task {tid}')); continue
        seen[tid] = True
        if tuple(r.get('box', ())) != tuple(boxes[tid]):
            problems.append(('accounting-mismatch', f'task {tid} returned a different box'))
        for k in ('nodes', 'closed', 'empty', 'split'):
            stats[k] += r.get(k, 0)
        stats['failures'] += r.get('nfails', 0)
        fails.extend(r.get('fails', []))
        st = r.get('status')
        if st == 'failed' or r.get('nfails', 0) > 0:
            problems.append(('failing-box', f'task {tid} has a box with charge < W0'))
        elif st == 'budget-exhausted':
            problems.append(('incomplete-traversal', f'task {tid} stopped by node budget'))
        elif st != 'complete':
            problems.append(('incomplete-traversal', f'task {tid} status {st!r}'))
        else:
            leaves = r['closed'] + r['empty']
            if not (r['nodes'] == leaves + r['split'] and leaves == r['split'] + 1
                    and r.get('left_on_stack', 0) == 0):
                problems.append(('accounting-mismatch', f'task {tid} tree identity violated'))
            else:
                stats['tasks_complete'] += 1
    missing = seen.count(False)
    stats['tasks_missing'] = missing
    if error is not None:
        problems.insert(0, error)
    if N < 1:
        problems.append(('accounting-mismatch', 'no top-level tasks'))
    if missing:
        problems.append(('incomplete-traversal' if error is None else error[0],
                         f'{missing} of {N} top-level tasks did not return'))
    ok = (not problems and missing == 0 and stats['tasks_complete'] == N and N >= 1
          and stats['failures'] == 0 and error is None)
    if ok:
        return True, 'verified', 'all top-level tasks complete', stats, fails
    codes = [p[0] for p in problems] or ['accounting-mismatch']
    for pref in ('failing-box', 'interrupted', 'worker-failure', 'accounting-mismatch',
                 'incomplete-traversal'):
        if pref in codes:
            det = '; '.join(p[1] for p in problems if p[0] == pref)[:500]
            return False, pref, det, stats, fails
    return False, codes[0], problems[0][1] if problems else '', stats, fails


EXIT_FOR = {'failing-box': EXIT_MATH, 'exact-check-failed': EXIT_MATH,
            'invalid-option': EXIT_INPUT, 'malformed-certificate': EXIT_INPUT,
            'incomplete-traversal': EXIT_INCOMPLETE, 'interrupted': EXIT_INCOMPLETE,
            'worker-failure': EXIT_INCOMPLETE, 'accounting-mismatch': EXIT_INCOMPLETE}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, rec):
    if not path:
        return
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
        f.write('\n')
    os.replace(tmp, path)


def main(argv=None):
    ap = GuardedParser(description=VERSION)
    ap.add_argument('cert')
    ap.add_argument('--nsq', type=positive_int('nsq'), default=17)
    ap.add_argument('--procs', type=positive_int('procs'), default=3)
    ap.add_argument('--grid', type=positive_int('grid'), default=16)
    ap.add_argument('--tgrid', type=positive_int('tgrid'), default=8)
    ap.add_argument('--minw', type=positive_decimal, default=Fraction('1e-7'))
    ap.add_argument('--maxfail', type=positive_int('maxfail'), default=1)
    ap.add_argument('--keepfail', type=positive_int('keepfail'), default=5,
                    help='(discovery) failing boxes returned per task')
    ap.add_argument('--node-budget', type=positive_int('node-budget'), default=None)
    ap.add_argument('--test-interrupt-after', type=positive_int('test-interrupt-after'),
                    default=None)
    ap.add_argument('--log', default=None)
    ap.add_argument('--failout', default=None, help='(discovery) write failing boxes as JSON')
    a = ap.parse_args(argv)
    if a.procs > MAX_PROCS:
        ap.error(f'procs must be <= {MAX_PROCS}')
    t_start = time.time()
    rec = {'verifier': VERSION, 'verifier_sha256': sha256_file(os.path.abspath(__file__)),
           'certificate': a.cert, 'options': {'nsq': a.nsq, 'procs': a.procs, 'grid': a.grid,
           'tgrid': a.tgrid, 'minw': str(a.minw), 'maxfail': a.maxfail,
           'node_budget': a.node_budget, 'test_interrupt_after': a.test_interrupt_after},
           'status': 'RUNNING', 'python': sys.version.split()[0]}
    write_json(a.log, rec)

    def finish(verdict, code, detail, exit_code, stats=None):
        rec.update({'status': 'VERIFIED' if verdict else 'NOT VERIFIED', 'reason': code,
                    'detail': detail, 'exit_code': exit_code,
                    'elapsed_seconds': round(time.time() - t_start, 1)})
        if stats is not None:
            rec['stats'] = stats
        write_json(a.log, rec)
        return exit_code

    for name in ('SIGINT', 'SIGBREAK', 'SIGTERM'):
        sig = getattr(signal, name, None)
        if sig is not None:
            try:
                signal.signal(sig, _on_signal)
            except (OSError, ValueError):
                pass
    try:
        with open(a.cert, 'rb') as f:
            raw = f.read()
    except OSError as e:
        print(f"NOT VERIFIED: malformed-certificate: cannot read: {e}")
        return finish(False, 'malformed-certificate', str(e), EXIT_INPUT)
    rec['certificate_sha256'] = hashlib.sha256(raw).hexdigest()
    try:
        K, Lint, Hint, W0, sites, feats = parse_cert_bytes(raw)
    except Reject as r:
        print(f"NOT VERIFIED: {r.code}: {r.detail}")
        return finish(False, r.code, r.detail, r.exit_code)
    bad, tot, (ptot, ftot) = exact_checks(K, Lint, Hint, W0, sites, feats, a.nsq)
    strict = 2 * Hint < (1 << K)
    kinds = {}
    for (k, W, mem) in feats:
        kinds[f'{k}-of-{len(mem)}'] = kinds.get(f'{k}-of-{len(mem)}', 0) + 1
    rec['cert'] = {'K': K, 'Lint': Lint, 'Hint': Hint, 'W0': W0, 'n_sites': len(sites),
                   'n_weighted_sites': sum(1 for s in sites if s[2] > 0),
                   'n_features': len(feats), 'feature_kinds': kinds, 'budget': tot,
                   'point_budget': ptot, 'feature_budget': ftot,
                   'L': f'{Lint}/2^{K}', 'h': f'{Hint}/2^{K}', 'strict_cores': strict}
    print(f"{VERSION}; certificate sha256 {rec['certificate_sha256']}")
    print(f"cert: L = {Lint}/2^{K} = {Lint / (1 << K):.10f}, core side 2h = {2 * Hint}/2^{K} "
          f"= {2 * Hint / (1 << K):.10f} ({'strict cores' if strict else 'whole squares'}), "
          f"sites {len(sites)} ({rec['cert']['n_weighted_sites']} weighted), features "
          f"{len(feats)} {kinds}")
    print(f"budget = points {ptot} + features {ftot} = {tot} (= {tot / W0:.6f} W0, need < {a.nsq})")
    print("exact checks (parse, sites distinct/inside, w>=0, features well formed, D4 "
          "invariance of sites, weights and feature multiset, budget<nsq*W0, 0<h<=1/2, "
          "sqrt2-1<TM<1, L>=3/2):", "PASS" if not bad else "FAIL")
    if bad:
        for b in bad[:10]:
            print("  FAIL:", b)
        print(f"NOT VERIFIED: exact-check-failed: {bad[0]}")
        return finish(False, 'exact-check-failed', '; '.join(bad[:10]), EXIT_MATH)
    try:
        boxes, half, TMs = build_tasks(K, Lint, a.grid, a.tgrid)
    except Reject as r:
        print(f"NOT VERIFIED: {r.code}: {r.detail}")
        return finish(False, r.code, r.detail, r.exit_code)
    S = K + EXTRA
    T = TMD_LOG + EXTRA
    minw_s = max(2, (a.minw.numerator << S) // a.minw.denominator)
    minw_t = max(2, (a.minw.numerator << T) // a.minw.denominator)
    results, error = traverse(boxes, (sites, feats, K, Lint, Hint, W0, a.keepfail), a.procs,
                              minw_s, minw_t, a.maxfail, a.node_budget, a.test_interrupt_after)
    verdict, code, detail, stats, fails = decide(boxes, results, error)
    el = time.time() - t_start
    print(f"top-level tasks {stats['top_level_tasks']}, returned {stats['tasks_returned']}, "
          f"complete {stats['tasks_complete']}, missing {stats['tasks_missing']}; nodes "
          f"{stats['nodes']}, closed {stats['closed']}, empty(inadmissible) {stats['empty']}, "
          f"split {stats['split']}, failures {stats['failures']}, time {el:.1f}s")
    fails.sort(key=lambda fb: fb[6])
    for fb in fails[:5]:
        x0, x1, y0, y1, t0, t1, tw = fb
        print("  FAIL box x[%.9f,%.9f] y[%.9f,%.9f] tau[%.9f,%.9f] charge %d/%d" % (
            x0 / 2 ** S, x1 / 2 ** S, y0 / 2 ** S, y1 / 2 ** S, t0 / 2 ** T, t1 / 2 ** T, tw, W0))
    if fails:
        rec['first_failing_boxes'] = [[str(v) for v in fb] for fb in fails[:5]]
    if a.failout:
        write_json(a.failout, {'S': S, 'T': T, 'W0': W0, 'fails': [
            [(x0 + x1) / 2 ** (S + 1), (y0 + y1) / 2 ** (S + 1), (t0 + t1) / 2 ** (T + 1), tw / W0]
            for (x0, x1, y0, y1, t0, t1, tw) in fails]})
    if not verdict:
        print(f"NOT VERIFIED: {code}: {detail}")
        return finish(False, code, detail, EXIT_FOR.get(code, EXIT_INCOMPLETE), stats)
    print(f"all {stats['top_level_tasks']} top-level tasks complete; tree identities hold")
    Ls = f"{Lint}/2^{K}"
    if strict:
        print(f"VERIFIED: every unit-square parent pose in [0,{Ls}]^2 has core (side "
              f"{2 * Hint}/2^{K}) charge >= W0 and the budget is < {a.nsq} W0.  Hence no "
              f"admissible packing of {a.nsq} unit squares in [0,{Ls}]^2 exists, and "
              f"s_{a.nsq} > {Ls} (attainment).")
    else:
        print(f"VERIFIED: every closed unit square in [0,{Ls}]^2 has charge >= W0 and the "
              f"budget is < {a.nsq} W0.  Hence s_{a.nsq} >= {Ls}.")
    return finish(True, 'verified', detail, EXIT_OK, stats)


if __name__ == '__main__':
    sys.exit(main())
