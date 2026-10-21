#!/usr/bin/env python3
"""wp_verify_v2_1.py -- wp_verify_v2.py plus the liveness fix L1 (EXACT-INTEGER verifier for
weighted unavoidable point sets).

*** NOT PART OF THE PINNED WP147 EVIDENCE unless separately reviewed. ***
The WP147 proof (WP147_PROOF.tex / WP147_PROOF_v2.tex) uses ONLY the pinned wp_verify_v2.py
(sha256 67d20201...f068, commit 65d74da, MANIFEST_WP147.json), which stays byte-identical.

Team B worker `wpoint`, 2026-09-23 (assignment prompts/wpoint-wp147-wording.md, run 20260923-01).
Python 3.12 standard library only.

WHAT CHANGED RELATIVE TO wp_verify_v2.py (liveness only; objection L1 of Team A's resolution
resolve/wp1-repaired-check-f0):
 * worker_init: workers ignore only the console interrupts SIGINT and SIGBREAK.  SIGTERM is
   explicitly reset to its default action (under the POSIX 'fork' start method a worker would
   otherwise inherit the parent's recording handler).  In v2 the workers ignored SIGTERM, so on
   POSIX the pool's forced shutdown (Process.terminate() = SIGTERM) could not stop a surviving
   worker after another worker died, and shutdown(wait=True) blocked forever.
 * traverse: the pool is shut down by bounded_shutdown() instead of shutdown(wait=True).  On
   the way to a rejection (error, interrupt, failing box) the workers are killed at once
   (Process.kill(): SIGKILL on POSIX, TerminateProcess on Windows); after a complete traversal
   they get SHUTDOWN_GRACE seconds to exit and are then killed.  Every wait is bounded.  The
   guard NEVER changes the verdict: the acceptance rule decide() and the collected results are
   exactly those of v2.  The shutdown outcome is recorded in the --log record
   ('pool_shutdown').  If the pool's manager thread still does not stop, the program exits
   with os._exit(<the exit code already decided>) after flushing its output.
 * VERSION string, this docstring.
UNCHANGED (verified by tests/test_v2_1_liveness.py, AST and source text): the kernel
init_globals, rlow, process_box and solve_task; parse_cert_bytes, exact_checks, build_tasks,
breakpoints, decide, option guards; every printed verdict line and reason code.

Text of the v2 docstring follows (it applies to this file except for the points above).

wp_verify_v2.py -- repaired EXACT-INTEGER verifier for weighted unavoidable point sets.

Team B worker `wpoint`; run 20260923-01, queue task B-20260923-003 (repair of objection WP-1).
Python 3.12 standard library only.  Every decision is an exact comparison of Python integers.
Floats appear only in printed summaries.  The frozen v1 program wp_verify.py (sha256
30cd14c9...b3f6836) is kept unchanged as provenance; this file is its repaired successor.

MATHEMATICS: identical to wp_verify.py v1 (process_box is copied verbatim; the traversal
visits exactly the same boxes).  See WP147_PROOF.tex for the complete proof.

WHAT CHANGED (WP-1 repair):
 * Option guards: --nsq, --procs, --grid, --tgrid, --maxfail, --node-budget must be positive
   integers, --minw a positive finite decimal (parsed exactly with Fraction).  Violations
   print "NOT VERIFIED: invalid-option" and exit 2 before anything else happens.
 * Strict certificate parsing: ASCII, whitespace-separated tokens matching -?[0-9]+ only,
   exactly 4 + 3n tokens, K >= 0, Lint >= 1, W0 >= 1, n >= 0 (n = 0 is well formed and must
   then FAIL mathematically).  Violations: "NOT VERIFIED: malformed-certificate", exit 2.
 * Exact checks (before any traversal): weights >= 1, points inside [0,L]^2, distinct,
   invariant under all 7 non-identity elements of D4, total < nsq*W0, TM > sqrt2-1, TM < 1,
   L/2 >= 3/4.  Violation: "NOT VERIFIED: exact-check-failed", exit 1.
 * Complete-task accounting: the top-level tasks carry ids 0..N-1 (N = grid^2 * tgrid >= 1);
   the breakpoints are checked to tile [0,L/2]^2 x [0,TM]; every task must return exactly
   once with status 'complete', its own box echoed back, and the full-binary-tree identities
   nodes = closed + empty + split and closed + empty = split + 1 (which hold iff the
   depth-first stack was emptied).  VERIFIED is printed only if all N tasks are complete, no
   failing box exists, no exception/worker failure/interrupt occurred.  Otherwise:
     failing box                       -> "NOT VERIFIED: failing-box", exit 1
     node budget exhausted (early stop) -> "NOT VERIFIED: incomplete-traversal", exit 3
     interrupt (SIGINT/SIGBREAK/SIGTERM or test hook) -> "NOT VERIFIED: interrupted", exit 3
     worker exception / dead worker     -> "NOT VERIFIED: worker-failure", exit 3
     missing/duplicate/unknown task, box mismatch, broken tree identity
                                        -> "NOT VERIFIED: accounting-mismatch", exit 3
   Early stopping of the traversal is only ever used on the way to a rejection.
 * --log PATH writes a JSON record (options, certificate and verifier sha256, all counts,
   verdict).  The file is overwritten with status RUNNING at start and replaced atomically
   by the final record, so an interrupted run never leaves a VERIFIED log behind.

Certificate format (unchanged): first line "K Lint W0 n", then n lines "X Y w":
L = Lint/2^K, points (X,Y)/2^K, integer weights w.

Usage: python wp_verify_v2_1.py CERT [--nsq 17] [--procs 10] [--grid 16] [--tgrid 8]
       [--minw 1e-7] [--maxfail 1] [--node-budget N] [--log out.json]
"""
import sys, os, time, argparse, hashlib, json, re, signal
from fractions import Fraction
import concurrent.futures as cf
from concurrent.futures.process import BrokenProcessPool
import multiprocessing
import multiprocessing.connection as mp_connection

VERSION = "wp_verify_v2_1 (2026-09-23, WP-1 repair + L1 liveness fix; not pinned WP147 evidence)"
SHUTDOWN_GRACE = 30.0            # seconds (liveness only; never affects the verdict)
SHUTDOWN_INFO = {}               # outcome of the last bounded_shutdown()
TMN, TMD_LOG = 1697, 12          # TM = 1697 / 2^12
EXTRA = 34                       # extra binary digits for box coordinates
MAX_PROCS = 61                   # Windows limit of ProcessPoolExecutor

G = {}                           # per-process globals

EXIT_OK, EXIT_MATH, EXIT_INPUT, EXIT_INCOMPLETE = 0, 1, 2, 3


# ----------------------------------------------------------------------------------------
# geometry kernel (verbatim from wp_verify.py v1)
# ----------------------------------------------------------------------------------------
def init_globals(pts, K, Lint, W0):
    S = K + EXTRA
    T = TMD_LOG + EXTRA
    G['S'], G['T'] = S, T
    G['H'] = 1 << (S - 1)                       # 1/2 at scale 2^S
    G['PTS'] = [(x << (S - K), y << (S - K), w) for (x, y, w) in pts]
    G['W0'] = W0
    G['E0'] = 1 << (2 * T)                      # constant term scale
    G['HALF2'] = (1 << (2 * S)) // 2           # (1/2) at scale 2^(2S): radius^2 bound


def rlow(t0):
    """Return an integer R at scale 2^S with R/2^S <= r(t0) = (1-t0^2+2 t0)/(2(1+t0^2)),
    t0 given as integer at scale 2^T.  Exact floor."""
    S, T = G['S'], G['T']
    one = 1 << (2 * T)
    num = (one - t0 * t0 + 2 * t0 * (1 << T)) << S
    den = 2 * (one + t0 * t0)
    return num // den            # floor: num,den > 0


def process_box(x0, x1, y0, y1, t0, t1, cand):
    """Returns (status, sure_weight, undecided_list).
    status: -1 no admissible placement; else weight of surely-in points."""
    S, T, H, E0 = G['S'], G['T'], G['H'], G['E0']
    r = rlow(t0)
    if x0 < r:
        x0 = r
    if y0 < r:
        y0 = r
    if x0 > x1 or y0 > y1:
        return -1, 0, None, x0, y0
    a0, b0 = t0 * t0, t0 << T
    a1, b1 = t1 * t1, t1 << T
    TT = 1 << T
    HALF2 = G['HALF2']
    Hq = H * H   # (1/2)^2 at scale 2^(2S)
    sure = 0
    und = []
    for pt in cand:
        px, py, w = pt
        # --- cheap exact filters -------------------------------------------
        # distance from p to the centre box
        ex = x0 - px if px < x0 else (px - x1 if px > x1 else 0)
        ey = y0 - py if py < y0 else (py - y1 if py > y1 else 0)
        if ex * ex + ey * ey > HALF2:        # |p-c| > sqrt(2)/2 for all c: surely out
            continue
        # farthest corner distance <= 1/2  => p in the inscribed disc: surely in
        fx = px - x0 if px - x0 > x1 - px else x1 - px
        fy = py - y0 if py - y0 > y1 - py else y1 - py
        if fx * fx + fy * fy <= Hq:
            sure += w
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
        else:
            und.append(pt)
    return 0, sure, und, x0, y0


# ----------------------------------------------------------------------------------------
# traversal of one top-level task (same box sequence as v1; explicit completion status)
# ----------------------------------------------------------------------------------------
def solve_task(task):
    """Depth-first bisection of one top-level box.
    task = (tid, (x0,x1,y0,y1,t0,t1), minw_s, minw_t, maxfail, node_budget or None).
    Returns a dict; status 'complete' only if the stack was emptied without any failure."""
    tid, box, minw_s, minw_t, maxfail, budget = task
    W0 = G['W0']
    S, T = G['S'], G['T']
    stack = [box + (G['PTS'], 0)]
    nodes = closed = empty = split = 0
    fails = []
    status = 'complete'
    while stack:
        if budget is not None and nodes >= budget:
            status = 'budget-exhausted'          # early stop: task NOT complete
            break
        x0, x1, y0, y1, t0, t1, cand, inh = stack.pop()
        nodes += 1
        st, sure, und, x0, y0 = process_box(x0, x1, y0, y1, t0, t1, cand)
        if st == -1:
            empty += 1
            continue
        tot = inh + sure
        if tot >= W0:
            closed += 1
            continue
        wx, wy = x1 - x0, y1 - y0
        # angle width weighted 1.5 (tau-width -> displacement), compared at common scale
        wt = (3 * (t1 - t0) << S) >> (T + 1)
        if max(wx, wy) < minw_s and (t1 - t0) < minw_t:
            fails.append((x0, x1, y0, y1, t0, t1, tot))      # give-up = failure
            if len(fails) >= maxfail:
                break
            continue
        if wx >= wy and wx >= wt:
            if wx < 2:
                fails.append((x0, x1, y0, y1, t0, t1, tot)); break
            m = (x0 + x1) >> 1
            stack.append((x0, m, y0, y1, t0, t1, und, tot))
            stack.append((m, x1, y0, y1, t0, t1, und, tot))
        elif wy >= wt:
            if wy < 2:
                fails.append((x0, x1, y0, y1, t0, t1, tot)); break
            m = (y0 + y1) >> 1
            stack.append((x0, x1, y0, m, t0, t1, und, tot))
            stack.append((x0, x1, m, y1, t0, t1, und, tot))
        else:
            if t1 - t0 < 2:
                fails.append((x0, x1, y0, y1, t0, t1, tot)); break
            m = (t0 + t1) >> 1
            stack.append((x0, x1, y0, y1, t0, m, und, tot))
            stack.append((x0, x1, y0, y1, m, t1, und, tot))
        split += 1
    if fails:
        status = 'failed'
    elif status == 'complete' and stack:
        status = 'stack-not-empty'               # cannot happen; defensive
    return {'id': tid, 'box': box, 'status': status, 'nodes': nodes, 'closed': closed,
            'empty': empty, 'split': split, 'fails': fails[:5], 'nfails': len(fails),
            'left_on_stack': len(stack)}


def worker_init(pts, K, Lint, W0):
    # v2.1 (L1): workers ignore only the console interrupts SIGINT/SIGBREAK (the parent decides
    # and rejects on an interrupt it finds).  SIGTERM gets its DEFAULT action, so that the
    # pool's forced shutdown (Process.terminate) stops a worker; under the POSIX 'fork' start
    # method the parent's recording handler would otherwise be inherited.
    for name in ('SIGINT', 'SIGBREAK'):
        sig = getattr(signal, name, None)
        if sig is not None:
            try:
                signal.signal(sig, signal.SIG_IGN)
            except (OSError, ValueError):
                pass
    sig = getattr(signal, 'SIGTERM', None)
    if sig is not None:
        try:
            signal.signal(sig, signal.SIG_DFL)
        except (OSError, ValueError):
            pass
    init_globals(pts, K, Lint, W0)


# ----------------------------------------------------------------------------------------
# input validation
# ----------------------------------------------------------------------------------------
class Reject(Exception):
    def __init__(self, code, detail, exit_code):
        super().__init__(detail)
        self.code, self.detail, self.exit_code = code, detail, exit_code


INT_RE = re.compile(r'-?[0-9]+\Z')


def parse_cert_bytes(raw):
    """Strict parse.  Returns K, Lint, W0, pts.  Raises Reject(malformed-certificate)."""
    def bad(msg):
        raise Reject('malformed-certificate', msg, EXIT_INPUT)
    try:
        text = raw.decode('ascii')
    except UnicodeDecodeError:
        bad('certificate is not ASCII')
    toks = text.split()
    if len(toks) < 4:
        bad('fewer than 4 header integers')
    for i, tk in enumerate(toks):
        if not INT_RE.match(tk):
            bad(f'token {i} {tk[:20]!r} is not a plain decimal integer')
    K, Lint, W0, n = (int(v) for v in toks[:4])
    if K < 0 or K > 1024:
        bad(f'K = {K} outside 0..1024')
    if Lint < 1:
        bad(f'Lint = {Lint} < 1')
    if W0 < 1:
        bad(f'W0 = {W0} < 1')
    if n < 0:
        bad(f'n = {n} < 0')
    if len(toks) != 4 + 3 * n:
        bad(f'{len(toks)} tokens, expected 4 + 3n = {4 + 3 * n}')
    pts = [(int(toks[4 + 3 * i]), int(toks[5 + 3 * i]), int(toks[6 + 3 * i])) for i in range(n)]
    return K, Lint, W0, pts


def exact_checks(K, Lint, W0, pts, nsq):
    """All integer checks.  Returns (list_of_failures, total)."""
    bad = []
    d = {}
    for (x, y, w) in pts:
        if w < 1:
            bad.append(f'nonpositive weight at ({x},{y})')
        if not (0 <= x <= Lint and 0 <= y <= Lint):
            bad.append(f'point ({x},{y}) outside container')
        if (x, y) in d:
            bad.append(f'duplicate point ({x},{y})')
        d[(x, y)] = w
    for (x, y, w) in pts:
        for (u, v) in ((Lint - x, y), (x, Lint - y), (Lint - x, Lint - y), (y, x),
                       (Lint - y, x), (y, Lint - x), (Lint - y, Lint - x)):
            if d.get((u, v)) != w:
                bad.append(f'not D4-invariant: image ({u},{v}) of ({x},{y})')
                break
        if len(bad) > 20:
            break
    tot = sum(w for (_, _, w) in pts)
    if not tot < nsq * W0:
        bad.append(f'total weight {tot} >= {nsq} * W0 = {nsq * W0}')
    # TM > tan(pi/8) = sqrt2 - 1  <=>  (TM+1)^2 > 2
    if not (TMN + (1 << TMD_LOG)) ** 2 > 2 * (1 << TMD_LOG) ** 2:
        bad.append('TM <= sqrt2 - 1')
    if not TMN < (1 << TMD_LOG):
        bad.append('TM >= 1')
    # L/2 >= 3/4 > sqrt2/2 so that the upper containment constraint is implied
    if not 2 * Lint >= 3 * (1 << K):
        bad.append('L < 3/2: upper containment not implied')
    return bad, tot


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
# tasks, traversal and the acceptance decision
# ----------------------------------------------------------------------------------------
def breakpoints(total, g):
    return [total * i // g for i in range(g + 1)]


def build_tasks(K, Lint, grid, tgrid):
    """Top-level boxes with ids.  Checks that breakpoints tile [0,L/2]^2 x [0,TM]."""
    if grid < 1 or tgrid < 1:
        raise Reject('invalid-option', f'grid={grid}, tgrid={tgrid} must be >= 1', EXIT_INPUT)
    S = K + EXTRA
    T = TMD_LOG + EXTRA
    half = Lint << (S - K - 1)          # L/2 at scale 2^S
    TMs = TMN << (T - TMD_LOG)          # TM at scale 2^T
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


def _exited(p):
    """True if process p has terminated (its sentinel is ready).  Does not reap p, so it
    cannot race with the pool's own join()."""
    try:
        return bool(mp_connection.wait([p.sentinel], timeout=0))
    except (ValueError, OSError):
        return True          # process object closed or handle invalid: nothing left to wait for


def bounded_shutdown(ex, immediate, grace=SHUTDOWN_GRACE):
    """v2.1 liveness guard (L1).  Shuts the pool down using bounded waits only.
    immediate=True  (a rejection is already certain): kill every worker at once.
    immediate=False (the loop has collected every result): the workers get `grace` seconds to
                    exit after the normal shutdown request; stragglers are then killed.
    Returns a dict describing the outcome.  It never changes results or the verdict."""
    info = {'immediate': bool(immediate), 'workers': 0, 'killed': 0, 'still_alive': 0,
            'manager_thread_stopped': True}
    try:
        procs = multiprocessing.active_children()      # the pool's workers (only children)
    except Exception as e:
        procs = []
        info['active_children_error'] = repr(e)
    info['workers'] = len(procs)
    thread = getattr(ex, '_executor_manager_thread', None)
    try:
        ex.shutdown(wait=False, cancel_futures=True)
    except Exception as e:
        info['shutdown_error'] = repr(e)
    deadline = time.monotonic() + (0.0 if immediate else grace)
    for p in procs:
        while not _exited(p) and time.monotonic() < deadline:
            try:
                mp_connection.wait([p.sentinel],
                                   timeout=min(0.5, max(0.0, deadline - time.monotonic())))
            except (ValueError, OSError):
                break
    for p in procs:
        if not _exited(p):
            try:
                p.kill()                                # SIGKILL / TerminateProcess
                info['killed'] += 1
            except Exception as e:
                info['kill_error'] = repr(e)
    deadline = time.monotonic() + grace
    for p in procs:
        try:
            mp_connection.wait([p.sentinel], timeout=max(0.0, deadline - time.monotonic()))
        except (ValueError, OSError):
            pass
    info['still_alive'] = sum(1 for p in procs if not _exited(p))
    if thread is not None:
        thread.join(max(0.1, deadline - time.monotonic()))
        info['manager_thread_stopped'] = not thread.is_alive()
    return info


def traverse(boxes, init_args, procs, minw_s, minw_t, maxfail, budget,
             test_interrupt_after=None, solve=solve_task, progress=True):
    """Runs all tasks.  Returns (results, error) where error is None or (code, detail).
    Stops early ONLY on the way to a rejection (failure count reached, interrupt, error).
    v2.1: the pool is closed by bounded_shutdown() (outcome in SHUTDOWN_INFO)."""
    results = []
    error = None
    nfail = 0
    pending = set()
    SHUTDOWN_INFO.clear()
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
                except Exception as e:                       # exception inside a worker
                    error = ('worker-failure', f'exception in task: {e!r}'); break
                results.append(res)
                nfail += res.get('nfails', 0) if isinstance(res, dict) else 0
            if error:
                break
            if nfail >= maxfail:
                break                                        # rejection is certain
            if test_interrupt_after is not None and len(results) >= test_interrupt_after:
                INTERRUPTED.append('test-hook')
            if progress and time.time() - last > 30:
                print(f"  progress: {len(results)}/{len(boxes)} tasks complete", flush=True)
                last = time.time()
        if not error and INTERRUPTED and pending:
            error = ('interrupted', f'signal {INTERRUPTED[0]} received after '
                     f'{len(results)} completed tasks')
    except KeyboardInterrupt:
        error = ('interrupted', f'KeyboardInterrupt after {len(results)} completed tasks')
    except Exception as e:
        error = ('worker-failure', f'{e!r}')
    finally:
        # v2.1 (L1): bounded shutdown instead of ex.shutdown(wait=True, cancel_futures=True);
        # kill at once when the loop stopped early (only ever on the way to a rejection)
        SHUTDOWN_INFO.update(bounded_shutdown(ex, immediate=(error is not None or bool(pending))))
    return results, error


def decide(boxes, results, error):
    """The acceptance rule.  Returns (verdict, code, detail, stats).
    verdict True only if every task id 0..N-1 returned exactly once, complete, consistent."""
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
            problems.append(('failing-box', f'task {tid} has a box with weight < W0'))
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
    # precedence: a certified failing box is the most informative mathematical reason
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


def write_log(path, rec):
    if not path:
        return
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=2)
        f.write('\n')
    os.replace(tmp, path)


def main(argv=None):
    ap = GuardedParser(description=VERSION)
    ap.add_argument('cert')
    ap.add_argument('--nsq', type=positive_int('nsq'), default=17)
    ap.add_argument('--procs', type=positive_int('procs'), default=10)
    ap.add_argument('--grid', type=positive_int('grid'), default=16)
    ap.add_argument('--tgrid', type=positive_int('tgrid'), default=8)
    ap.add_argument('--minw', type=positive_decimal, default=Fraction('1e-7'),
                    help='give-up width in real units (exact decimal); give-up = failure')
    ap.add_argument('--maxfail', type=positive_int('maxfail'), default=1,
                    help='stop after this many failing boxes (rejection is then certain)')
    ap.add_argument('--node-budget', type=positive_int('node-budget'), default=None,
                    help='(control) per-task node budget; exhausting it = incomplete = rejected')
    ap.add_argument('--test-interrupt-after', type=positive_int('test-interrupt-after'),
                    default=None, help='(regression-control hook) simulate an interrupt after '
                    'this many completed tasks; can only cause rejection')
    ap.add_argument('--log', default=None, help='write a JSON record of the run')
    a = ap.parse_args(argv)
    if a.procs > MAX_PROCS:
        ap.error(f'procs must be <= {MAX_PROCS}')
    t_start = time.time()
    rec = {'verifier': VERSION, 'verifier_sha256': sha256_file(os.path.abspath(__file__)),
           'certificate': a.cert, 'options': {'nsq': a.nsq, 'procs': a.procs, 'grid': a.grid,
           'tgrid': a.tgrid, 'minw': str(a.minw), 'maxfail': a.maxfail,
           'node_budget': a.node_budget, 'test_interrupt_after': a.test_interrupt_after},
           'status': 'RUNNING', 'python': sys.version.split()[0]}
    write_log(a.log, rec)

    def finish(verdict, code, detail, exit_code, stats=None):
        rec.update({'status': 'VERIFIED' if verdict else 'NOT VERIFIED', 'reason': code,
                    'detail': detail, 'exit_code': exit_code,
                    'elapsed_seconds': round(time.time() - t_start, 1)})
        if stats is not None:
            rec['stats'] = stats
        write_log(a.log, rec)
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
        K, Lint, W0, pts = parse_cert_bytes(raw)
    except Reject as r:
        print(f"NOT VERIFIED: {r.code}: {r.detail}")
        return finish(False, r.code, r.detail, r.exit_code)
    bad, tot = exact_checks(K, Lint, W0, pts, a.nsq)
    rec['cert'] = {'K': K, 'Lint': Lint, 'W0': W0, 'n': len(pts), 'total_weight': tot,
                   'L': f'{Lint}/2^{K}'}
    print(f"{VERSION}; certificate sha256 {rec['certificate_sha256']}")
    print(f"cert: L = {Lint}/2^{K} = {Lint / (1 << K):.10f}, n = {len(pts)}, W0 = {W0}, "
          f"total = {tot} (= {tot / W0:.6f} W0, need < {a.nsq})")
    print("exact checks (plain integers, K>=0, Lint>=1, W0>=1, w>=1, inside, distinct, "
          "8 D4 images, total<nsq*W0, sqrt2-1<TM<1, L>=3/2):", "PASS" if not bad else "FAIL")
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
    results, error = traverse(boxes, (pts, K, Lint, W0), a.procs, minw_s, minw_t, a.maxfail,
                              a.node_budget, a.test_interrupt_after)
    verdict, code, detail, stats, fails = decide(boxes, results, error)
    rec['pool_shutdown'] = dict(SHUTDOWN_INFO)       # v2.1: liveness record only
    if SHUTDOWN_INFO.get('killed') or SHUTDOWN_INFO.get('still_alive') \
            or not SHUTDOWN_INFO.get('manager_thread_stopped', True):
        print(f"pool shutdown (liveness guard; verdict unaffected): {SHUTDOWN_INFO}", flush=True)
    el = time.time() - t_start
    print(f"top-level tasks {stats['top_level_tasks']}, returned {stats['tasks_returned']}, "
          f"complete {stats['tasks_complete']}, missing {stats['tasks_missing']}; nodes "
          f"{stats['nodes']}, closed {stats['closed']}, empty(inadmissible) {stats['empty']}, "
          f"split {stats['split']}, failures {stats['failures']}, time {el:.1f}s")
    for fb in fails[:5]:
        x0, x1, y0, y1, t0, t1, tw = fb
        print("  FAIL box x[%.9f,%.9f] y[%.9f,%.9f] tau[%.9f,%.9f] weight %d/%d" % (
            x0 / 2 ** S, x1 / 2 ** S, y0 / 2 ** S, y1 / 2 ** S, t0 / 2 ** T, t1 / 2 ** T, tw, W0))
    if fails:
        rec['first_failing_boxes'] = [[str(v) for v in fb] for fb in fails[:5]]
    if not verdict:
        print(f"NOT VERIFIED: {code}: {detail}")
        return finish(False, code, detail, EXIT_FOR.get(code, EXIT_INCOMPLETE), stats)
    print(f"all {stats['top_level_tasks']} top-level tasks complete; tree identities hold")
    print(f"VERIFIED: every closed unit square inside [0,{Lint}/2^{K}]^2 carries weight >= W0 "
          f"and the total weight is < {a.nsq} W0.  Hence s_{a.nsq} >= {Lint}/2^{K}.")
    return finish(True, 'verified', detail, EXIT_OK, stats)


if __name__ == '__main__':
    _code = main()
    if SHUTDOWN_INFO and not SHUTDOWN_INFO.get('manager_thread_stopped', True):
        # v2.1 (L1): a pool thread that did not stop would block interpreter exit (it is
        # joined at exit); the verdict line and the log are already written.
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(_code)
    sys.exit(_code)
