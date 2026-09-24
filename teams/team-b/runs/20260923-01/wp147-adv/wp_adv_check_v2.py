#!/usr/bin/env python3
"""wp_adv_check_v2.py -- independent exact continuum checker for weighted point certificates,
with explicit fresh/resumed acceptance semantics (repair of master objection WP-2).

Team B worker `wp147-adv`, queue task B-20260923-005 revision 1 (run 20260923-02).
Version 2 of wp_adv_check.py (v1 sha256 0759458b734b37614c759b45a91be683b3d9ce6c3c425d324e182c6ee5c5f3d2,
kept byte-identical).  Python 3.12 stdlib only; imports NO producer code; never run with
`python -O` (v2 contains no `assert`; every guard is an explicit test or raise).

WHAT CHANGED IN v2 (and only this).  Every top-level definition from `import argparse` up to
and including make_tasks() -- parsing, exact data checks, worker_init, beyond_sqrt2m1, r_floor,
box_test, run_task, the option parsers and the top grid -- is copied from v1 byte for byte
(AST identity is checked by tests_v2/ast_identity_v2.py).  Only main() is rewritten, and new
helpers (validate_cache_line, load_cache, require_fresh_provenance, ...) are added before it.

Objection WP-2 (master, research/master/wp-master-audit-20260923/REPORT.md): v1 with
`--progress FILE --resume` trusted DONE summary records read from FILE.  A single forged,
format-valid record (correct hashes, id, parameters, counters, volume balance) made v1 print
VERIFIED with exit 0 for the FALSE certificate "1 10 1 0" (L = 5, W0 = 1, no points), while
the fresh run rejects it.  Hashes, ids, counters and volume balances bind a record to a run
description; they do not prove that the geometric traversal took place.

ACCEPTANCE SEMANTICS OF v2 (option (b) of the repair prompt):
  fresh mode  (no --resume): the progress file, if given, is only APPENDED to, never read.
      VERIFIED (exit 0) is printed only if every one of the top tasks has a DONE, balanced
      record that was returned by run_task in THIS invocation (require_fresh_provenance;
      an explicit raise otherwise).  This is exactly the v1 fresh path plus that guard.
  resume mode (--resume): matching records of the progress file are read, validated for
      internal consistency (validate_cache_line) and used WITHOUT recomputation.  Such a run
      can NEVER print VERIFIED: if all accounting passes it prints
          CONDITIONAL-ON-CACHE: ...   (exit 4)
      which means only: IF the cached records are genuine outputs of this checker's
      run_task on this certificate, then the claim (C) below holds.  It is not a proof.
      This holds even when zero cached records were accepted (the rule is static).
  The consistency checks of cached records are necessary conditions of genuine records and
  are NOT evidence: the WP-2 forged record passes them, and therefore ends CONDITIONAL.

Exit codes: 0 VERIFIED (fresh mode only); 1 NOT VERIFIED (data check, task failure, exception,
volume imbalance); 2 malformed certificate / invalid option / unreadable progress file;
3 incomplete accounting, negative-control option, or provenance guard; 4 CONDITIONAL-ON-CACHE.

Certificate format: first line "K Lint W0 n", then exactly n lines "X Y w" (decimal
integers).  L' = Lint/2^K, p_i = (X_i, Y_i)/2^K, weights w_i.

Claim checked (printed VERIFIED only in fresh mode and only if everything below holds):
  (E) exact data checks: K >= 0, Lint >= 1, W0 >= 1, n >= 0, exactly n point lines,
      0 <= X_i, Y_i <= Lint, w_i >= 1, points pairwise distinct, weighted set invariant
      under (X,Y) -> (Lint-X, Y) and (X,Y) -> (Y,X), and sum w_i < 17*W0;
  (C) every closed unit square S(c, theta) contained in [0,L']^2 carries weight >= W0.
For (C) the audit (WP147_AUDIT.tex, Lemma 2) proves that it suffices to treat centres
c in [0,L'/2]^2 and theta = 2*atan(t), 0 <= t <= sqrt(2)-1.  The checker covers the
t-range [0, TMAX] with TMAX = 27146/2^16 >= sqrt(2)-1 (checked exactly).
The box test, the containment clip and the traversal are those of v1 (see the v1 docstring
and WP147_AUDIT.tex, Lemmas 4-5 and the traversal theorem); they are not modified here.

Usage:
  python wp_adv_check_v2.py CERT [--procs 8] [--grid 12] [--tgrid 6] [--maxdepth 200]
                                 [--progress FILE [--resume]] [--json OUT]
                                 [--max-tasks M] [--fault-task ID]
  --max-tasks and --fault-task exist ONLY for negative controls (truncated traversal,
  crashing task); any run using them can never print VERIFIED.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
from multiprocessing import Pool

NSQ = 17
EXX = 30                 # extra binary digits for centre coordinates: scale 2^(K+EXX)
TM_NUM, TM_LOG = 27146, 16   # TMAX = 27146/2^16 = 0.414215087890625 >= sqrt(2)-1
EXT = 28                 # t scale 2^(TM_LOG+EXT) = 2^44
MAXPROCS = 8

_INT = re.compile(r'^[0-9]+$')


class CertError(Exception):
    pass


# ----------------------------------------------------------------------------------------
# parsing and exact data checks
# ----------------------------------------------------------------------------------------
def parse_cert(raw):
    """Strict parser.  raw: bytes.  Returns (K, Lint, W0, pts) or raises CertError."""
    try:
        text = raw.decode('ascii')
    except UnicodeDecodeError:
        raise CertError('certificate is not ASCII')
    lines = text.replace('\r\n', '\n').split('\n')
    if lines and lines[-1] == '':
        lines.pop()                       # one trailing newline is allowed
    if not lines:
        raise CertError('empty certificate')

    def ints(line, k, where):
        toks = line.split()
        if len(toks) != k:
            raise CertError(f'{where}: expected {k} integers, got {len(toks)} tokens')
        for tok in toks:
            if not _INT.match(tok):
                raise CertError(f'{where}: token {tok!r} is not a nonnegative decimal integer')
        return [int(tok) for tok in toks]

    K, Lint, W0, n = ints(lines[0], 4, 'header')
    if Lint < 1 or W0 < 1:
        raise CertError('need Lint >= 1 and W0 >= 1')
    if K > 64:
        raise CertError('K > 64 not supported')
    if len(lines) != 1 + n:
        raise CertError(f'header says n = {n} but the file has {len(lines) - 1} point lines')
    pts = []
    for i in range(n):
        X, Y, w = ints(lines[1 + i], 3, f'line {i + 2}')
        if not (0 <= X <= Lint and 0 <= Y <= Lint):
            raise CertError(f'line {i + 2}: point outside [0, Lint]^2')
        if w < 1:
            raise CertError(f'line {i + 2}: weight must be >= 1')
        pts.append((X, Y, w))
    return K, Lint, W0, pts


def data_checks(K, Lint, W0, pts):
    """Exact checks (E).  Returns (ok, messages, total)."""
    msgs = []
    ok = True
    wmap = {}
    for (X, Y, w) in pts:
        if (X, Y) in wmap:
            ok = False
            msgs.append(f'duplicate point {(X, Y)}')
        wmap[(X, Y)] = w
    for (X, Y, w) in pts:
        if wmap.get((Lint - X, Y)) != w:
            ok = False
            msgs.append(f'not invariant under X -> Lint-X at {(X, Y)}')
            break
    for (X, Y, w) in pts:
        if wmap.get((Y, X)) != w:
            ok = False
            msgs.append(f'not invariant under (X,Y) -> (Y,X) at {(X, Y)}')
            break
    total = sum(w for (_, _, w) in pts)
    if not total < NSQ * W0:
        ok = False
        msgs.append(f'total weight {total} is not < {NSQ}*W0 = {NSQ * W0}')
    # TMAX >= sqrt(2)-1  <=>  (TM_NUM + 2^TM_LOG)^2 >= 2 * 4^TM_LOG   (both sides integers)
    if not (TM_NUM + (1 << TM_LOG)) ** 2 >= 2 * (1 << (2 * TM_LOG)):
        ok = False
        msgs.append('TMAX < sqrt(2)-1')
    return ok, msgs, total


# ----------------------------------------------------------------------------------------
# worker side
# ----------------------------------------------------------------------------------------
W = {}


def worker_init(pts, K, W0, fault_task):
    S = K + EXX
    T = TM_LOG + EXT
    W['S'] = S
    W['T'] = T
    W['h'] = 1 << (S - 1)                   # 1/2 at scale 2^S
    W['E'] = 1 << (2 * T)                   # t^2 scale factor 4^T
    W['FAR'] = 1 << (2 * S - 1)             # (sqrt(2)/2)^2 = 1/2 at scale 4^S
    W['DISC'] = 1 << (2 * S - 2)            # (1/2)^2 = 1/4 at scale 4^S
    W['PTS'] = tuple((X << EXX, Y << EXX, w) for (X, Y, w) in pts)
    W['W0'] = W0
    W['fault'] = fault_task


def beyond_sqrt2m1(tau, T):
    """Exact: tau/2^T > sqrt(2)-1  <=>  (tau + 2^T)^2 > 2*4^T."""
    return (tau + (1 << T)) ** 2 > 2 * (1 << (2 * T))


def r_floor(tau, S, T):
    """floor(2^S * r(t)), r(t) = (1 - t^2 + 2t) / (2 (1 + t^2)), t = tau/2^T, 0 <= t < 1."""
    E = 1 << (2 * T)
    num = (E - tau * tau + (tau << (T + 1))) << S
    den = 2 * (E + tau * tau)
    return num // den


def box_test(X0, X1, Y0, Y1, t0, t1, cand):
    """Return (sure_weight, undecided_list) for the box [X0,X1]x[Y0,Y1]x[t0,t1]."""
    T = W['T']; h = W['h']; E = W['E']; FAR = W['FAR']; DISC = W['DISC']
    a0 = t0 * t0; b0 = t0 << T
    a1 = t1 * t1; b1 = t1 << T
    sure = 0
    und = []
    for pt in cand:
        PX, PY, w = pt
        dx0 = X0 - PX; dx1 = X1 - PX
        dy0 = Y0 - PY; dy1 = Y1 - PY
        # nearest distance from p to the rectangle (per axis)
        ex = dx0 if dx0 > 0 else (-dx1 if dx1 < 0 else 0)
        ey = dy0 if dy0 > 0 else (-dy1 if dy1 < 0 else 0)
        if ex * ex + ey * ey > FAR:
            continue                                   # dropped (never counted)
        fx = max(abs(dx0), abs(dx1))                   # farthest corner distance per axis
        fy = max(abs(dy0), abs(dy1))
        if fx * fx + fy * fy <= DISC:
            sure += w
            continue
        good = True
        for DX in (dx0, dx1):
            for DY in (dy0, dy1):
                # the four quadratics (A, B, C) at scale 2^S for this corner
                for (A, B, C) in ((-DX - h, 2 * DY, DX - h),
                                  (DX - h, -2 * DY, -DX - h),
                                  (-DY - h, -2 * DX, DY - h),
                                  (DY - h, 2 * DX, -DY - h)):
                    if A * a0 + B * b0 + C * E > 0 or A * a1 + B * b1 + C * E > 0:
                        good = False
                        break
                    if A < 0:
                        m = -2 * A
                        Bs = B << T
                        if m * t0 < Bs < m * t1 and B * B > 4 * A * C:
                            good = False
                            break
                if not good:
                    break
            if not good:
                break
        if good:
            sure += w
        else:
            und.append(pt)
    return sure, und


def run_task(task):
    """Depth-first branch and bound over one top box.  Returns a record dict."""
    tid, X0, X1, Y0, Y1, t0, t1, maxdepth = task
    if W['fault'] is not None and tid == W['fault']:
        raise RuntimeError(f'injected fault in task {tid} (negative control)')
    S = W['S']; T = W['T']; W0 = W['W0']
    vol_top = (X1 - X0) * (Y1 - Y0) * (t1 - t0)
    v_closed = v_empty = v_irrel = v_clip = 0
    nodes = closed = empty = irrel = 0
    maxd = 0
    min_excess = None
    fail = None
    stack = [(X0, X1, Y0, Y1, t0, t1, W['PTS'], 0, 0)]
    while stack:
        x0, x1, y0, y1, s0, s1, cand, inh, depth = stack.pop()
        nodes += 1
        if depth > maxd:
            maxd = depth
        vol = (x1 - x0) * (y1 - y0) * (s1 - s0)
        if beyond_sqrt2m1(s0, T):
            irrel += 1
            v_irrel += vol
            continue
        R = r_floor(s0, S, T)
        cx0 = x0 if x0 >= R else R
        cy0 = y0 if y0 >= R else R
        if cx0 > x1 or cy0 > y1:
            empty += 1
            v_empty += vol
            continue
        vclipped = (x1 - cx0) * (y1 - cy0) * (s1 - s0)
        v_clip += vol - vclipped
        sure, und = box_test(cx0, x1, cy0, y1, s0, s1, cand)
        tot = inh + sure
        if tot >= W0:
            closed += 1
            v_closed += vclipped
            ex = tot - W0
            if min_excess is None or ex < min_excess:
                min_excess = ex
            continue
        if depth >= maxdepth:
            fail = ('maxdepth', cx0, x1, cy0, y1, s0, s1, tot)
            break
        wx = x1 - cx0
        wy = y1 - cy0
        wt = (7 * (s1 - s0) << S) // (5 << T)
        if wx >= wy and wx >= wt:
            if wx < 2:
                fail = ('too-thin-x', cx0, x1, cy0, y1, s0, s1, tot); break
            m = (cx0 + x1) >> 1
            kids = ((cx0, m, cy0, y1, s0, s1), (m, x1, cy0, y1, s0, s1))
        elif wy >= wt:
            if wy < 2:
                fail = ('too-thin-y', cx0, x1, cy0, y1, s0, s1, tot); break
            m = (cy0 + y1) >> 1
            kids = ((cx0, x1, cy0, m, s0, s1), (cx0, x1, m, y1, s0, s1))
        else:
            if s1 - s0 < 2:
                fail = ('too-thin-t', cx0, x1, cy0, y1, s0, s1, tot); break
            m = (s0 + s1) >> 1
            kids = ((cx0, x1, cy0, y1, s0, m), (cx0, x1, cy0, y1, m, s1))
        vk = 0
        for (a, b, c, d, e, f) in kids:
            vk += (b - a) * (d - c) * (f - e)
            stack.append((a, b, c, d, e, f, und, tot, depth + 1))
        if vk != vclipped:
            fail = ('children-volume-mismatch', cx0, x1, cy0, y1, s0, s1, tot); break
    balanced = (v_closed + v_empty + v_irrel + v_clip == vol_top)
    if fail is None and stack:
        fail = ('stack-not-empty',)
    if fail is None and not balanced:
        fail = ('volume-imbalance',)
    status = 'DONE' if fail is None else 'FAIL'
    rec = {'id': tid, 'status': status, 'nodes': nodes, 'closed': closed, 'empty': empty,
           'irrelevant': irrel, 'maxdepth': maxd, 'vol_top': str(vol_top),
           'vol_closed': str(v_closed), 'vol_empty': str(v_empty), 'vol_irrel': str(v_irrel),
           'vol_clipped': str(v_clip), 'balanced': balanced,
           'min_excess': None if min_excess is None else int(min_excess)}
    if fail is not None:
        rec['fail'] = [str(v) for v in fail]
    return rec


# ----------------------------------------------------------------------------------------
# driver
# ----------------------------------------------------------------------------------------
def pos_int(lo, hi=None):
    def f(s):
        if not re.match(r'^[0-9]+$', s):
            raise argparse.ArgumentTypeError(f'{s!r} is not a positive decimal integer')
        v = int(s)
        if v < lo or (hi is not None and v > hi):
            raise argparse.ArgumentTypeError(f'{v} not in [{lo}, {hi if hi is not None else "inf"}]')
        return v
    return f


def nonneg_int(s):
    if not re.match(r'^[0-9]+$', s):
        raise argparse.ArgumentTypeError(f'{s!r} is not a nonnegative decimal integer')
    return int(s)


def make_tasks(K, Lint, grid, tgrid, maxdepth):
    S = K + EXX
    T = TM_LOG + EXT
    H = Lint << (S - K - 1)                  # L'/2 at scale 2^S (exact: S-K-1 >= 0)
    TMS = TM_NUM << (T - TM_LOG)             # TMAX at scale 2^T
    bx = [H * i // grid for i in range(grid + 1)]
    bt = [TMS * i // tgrid for i in range(tgrid + 1)]
    # the breakpoints are nondecreasing and run from 0 to the full length
    ok = (bx[0] == 0 and bx[-1] == H and all(bx[i] <= bx[i + 1] for i in range(grid))
          and bt[0] == 0 and bt[-1] == TMS and all(bt[i] <= bt[i + 1] for i in range(tgrid)))
    tasks = []
    tid = 0
    for i in range(grid):
        for j in range(grid):
            for k in range(tgrid):
                tasks.append((tid, bx[i], bx[i + 1], bx[j], bx[j + 1], bt[k], bt[k + 1], maxdepth))
                tid += 1
    return tasks, H, TMS, ok


# ----------------------------------------------------------------------------------------
# WP-2 repair (new in v2): provenance of task records.  Everything above is v1 verbatim.
# ----------------------------------------------------------------------------------------
CHECKER_NAME = 'wp_adv_check_v2.py'
PROGRESS_FORMAT = 'wp_adv_check_v2/progress-record/1'
EXIT_VERIFIED = 0          # fresh mode only: every task computed by run_task in this invocation
EXIT_NOT_VERIFIED = 1
EXIT_BAD_INPUT = 2         # malformed certificate, unreadable progress file (argparse also uses 2)
EXIT_INCOMPLETE = 3        # incomplete accounting, negative-control option, provenance guard
EXIT_CONDITIONAL = 4       # CONDITIONAL-ON-CACHE (resume mode); never a proof
REC_KEYS = frozenset(('id', 'status', 'nodes', 'closed', 'empty', 'irrelevant', 'maxdepth',
                      'vol_top', 'vol_closed', 'vol_empty', 'vol_irrel', 'vol_clipped',
                      'balanced', 'min_excess'))
_DEC = re.compile(r'^(0|[1-9][0-9]*)$')
MAX_DEC_DIGITS = 400       # genuine volumes have < 60 digits; bounds int() conversion work


class CacheRecordError(Exception):
    """A progress-file line that is not accepted as a cached task record."""


class ProvenanceError(Exception):
    """An unconditional verdict would rest on a record not computed in this invocation."""


def canonical(obj):
    """Canonical JSON text; distinguishes true from 1 (a plain == would not)."""
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def _nat(rec, key):
    v = rec[key]
    if type(v) is not int or v < 0:
        raise CacheRecordError(f'rec.{key} is not a nonnegative integer')
    return v


def _dec(rec, key):
    v = rec[key]
    if type(v) is not str or len(v) > MAX_DEC_DIGITS or not _DEC.match(v):
        raise CacheRecordError(f'rec.{key} is not a canonical nonnegative decimal string')
    return int(v)


def validate_cache_line(raw_line, sig, task_vol, maxdepth):
    """Return the DONE record of one progress-file line (bytes), or raise CacheRecordError.

    The tests below are NECESSARY conditions satisfied by every genuine DONE record of this
    checker for this certificate and these parameters.  They are NOT evidence that the
    traversal was performed: a record forged to satisfy them (such as the WP-2 record)
    passes.  Accepted records are therefore used only for the CONDITIONAL-ON-CACHE verdict."""
    try:
        text = raw_line.decode('utf-8')
    except UnicodeDecodeError:
        raise CacheRecordError('line is not UTF-8')
    try:
        obj = json.loads(text)
    except (ValueError, RecursionError):
        raise CacheRecordError('unparseable JSON')
    if type(obj) is not dict or set(obj) != {'sig', 'rec'}:
        raise CacheRecordError('line is not an object with exactly the keys sig, rec')
    if canonical(obj['sig']) != canonical(sig):
        raise CacheRecordError('signature mismatch (format, certificate hash, checker hash, '
                               'grid, tgrid or maxdepth)')
    rec = obj['rec']
    if type(rec) is not dict or set(rec) != REC_KEYS:
        raise CacheRecordError('rec does not have exactly the keys of a DONE record')
    if rec['status'] != 'DONE':
        raise CacheRecordError('status is not DONE')
    tid = rec['id']
    if type(tid) is not int or tid not in task_vol:
        raise CacheRecordError('rec.id is not an integer task id of this task grid')
    nodes = _nat(rec, 'nodes')
    closed = _nat(rec, 'closed')
    empty = _nat(rec, 'empty')
    irrel = _nat(rec, 'irrelevant')
    md = _nat(rec, 'maxdepth')
    if md > maxdepth:
        raise CacheRecordError('rec.maxdepth exceeds --maxdepth')
    leaves = closed + empty + irrel
    if leaves < 1 or nodes != 2 * leaves - 1:
        raise CacheRecordError('node count is not that of a full binary tree with the stated leaves')
    vt = _dec(rec, 'vol_top')
    vc = _dec(rec, 'vol_closed')
    ve = _dec(rec, 'vol_empty')
    vi = _dec(rec, 'vol_irrel')
    vk = _dec(rec, 'vol_clipped')
    if vt != task_vol[tid]:
        raise CacheRecordError('rec.vol_top differs from the volume of this task\'s top box')
    if vc + ve + vi + vk != vt:
        raise CacheRecordError('volume balance fails')
    if (vc > 0 and closed == 0) or (ve > 0 and empty == 0) or (vi > 0 and irrel == 0):
        raise CacheRecordError('positive volume in a leaf class with zero leaves')
    if rec['balanced'] is not True:
        raise CacheRecordError('rec.balanced is not true')
    me = rec['min_excess']
    if closed == 0:
        if me is not None:
            raise CacheRecordError('rec.min_excess must be null when no leaf is closed')
    elif type(me) is not int or me < 0:
        raise CacheRecordError('rec.min_excess is not a nonnegative integer')
    return rec


def load_cache(path, sig, tasks, maxdepth):
    """Resume mode only.  Returns (accepted: {id: rec}, rejected: {reason: count}).
    A task id occurring in more than one accepted line is discarded entirely (recomputed)."""
    task_vol = {t[0]: (t[2] - t[1]) * (t[4] - t[3]) * (t[6] - t[5]) for t in tasks}
    accepted = {}
    dup_ids = set()
    rejected = {}

    def reject(reason, count=1):
        rejected[reason] = rejected.get(reason, 0) + count

    with open(path, 'rb') as f:
        for raw_line in f:
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                rec = validate_cache_line(raw_line, sig, task_vol, maxdepth)
            except CacheRecordError as e:
                reject(str(e))
                continue
            tid = rec['id']
            if tid in dup_ids:
                reject('duplicate task id (all copies discarded)')
            elif tid in accepted:
                del accepted[tid]
                dup_ids.add(tid)
                reject('duplicate task id (all copies discarded)', 2)
            else:
                accepted[tid] = rec
    return accepted, rejected


def require_fresh_provenance(fresh, cached, ntask):
    """Guard for the unconditional verdict: raises ProvenanceError unless every task id
    0..ntask-1 has a DONE, balanced record returned by run_task in THIS invocation and no
    cached record is present."""
    if cached:
        raise ProvenanceError(f'{len(cached)} cached task record(s) present')
    if sorted(fresh) != list(range(ntask)):
        raise ProvenanceError('records computed in this invocation do not cover every task id exactly once')
    bad = sorted(i for i, r in fresh.items() if r['status'] != 'DONE' or r['balanced'] is not True)
    if bad:
        raise ProvenanceError(f'records computed in this invocation are not DONE/balanced: {bad[:5]}')


def main(argv=None):
    ap = argparse.ArgumentParser(description='independent exact continuum checker (wp147-adv), v2')
    ap.add_argument('cert')
    ap.add_argument('--procs', type=pos_int(1, MAXPROCS), default=8)
    ap.add_argument('--grid', type=pos_int(1, 4096), default=12)
    ap.add_argument('--tgrid', type=pos_int(1, 4096), default=6)
    ap.add_argument('--maxdepth', type=pos_int(1, 10000), default=200)
    ap.add_argument('--progress', default=None,
                    help='JSONL file to which completed task records are appended (read only with --resume)')
    ap.add_argument('--resume', action='store_true',
                    help='reuse matching DONE records from --progress WITHOUT recomputation; the run can then '
                         'end at best CONDITIONAL-ON-CACHE (exit 4), never VERIFIED')
    ap.add_argument('--json', default=None, help='write a summary JSON here')
    ap.add_argument('--max-tasks', type=nonneg_int, default=None,
                    help='NEGATIVE CONTROL ONLY: process only the first M tasks (never VERIFIED)')
    ap.add_argument('--fault-task', type=nonneg_int, default=None,
                    help='NEGATIVE CONTROL ONLY: task with this id raises an exception')
    a = ap.parse_args(argv)
    if a.resume and not a.progress:
        ap.error('--resume requires --progress')
    mode = 'resume' if a.resume else 'fresh'

    t_start = time.time()
    raw = open(a.cert, 'rb').read()
    cert_sha = hashlib.sha256(raw).hexdigest()
    src_sha = hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()
    summary = {'checker': CHECKER_NAME, 'checker_sha256': src_sha, 'cert': a.cert,
               'cert_sha256': cert_sha, 'grid': a.grid, 'tgrid': a.tgrid, 'maxdepth': a.maxdepth,
               'procs': a.procs, 'mode': mode, 'verdict': None, 'unconditional': False}

    def finish(verdict, code, **extra):
        summary['verdict'] = verdict
        summary['exit_code'] = code
        summary['elapsed_seconds'] = round(time.time() - t_start, 1)
        summary.update(extra)
        print(f'{verdict} (exit {code}, {summary["elapsed_seconds"]} s)')
        if a.json:
            with open(a.json, 'w', encoding='utf-8', newline='\n') as f:
                f.write(json.dumps(summary, indent=2) + '\n')
        return code

    try:
        K, Lint, W0, pts = parse_cert(raw)
    except CertError as e:
        print('MALFORMED CERTIFICATE:', e)
        return finish('NOT VERIFIED (malformed certificate)', EXIT_BAD_INPUT, reason=str(e))
    ok, msgs, total = data_checks(K, Lint, W0, pts)
    summary.update({'K': K, 'Lint': Lint, 'W0': W0, 'n': len(pts), 'total_weight': total,
                    'side': f'{Lint}/2^{K}'})
    print(f'cert sha256 {cert_sha}\nL\' = {Lint}/2^{K} (~{Lint / (1 << K):.8f}), n = {len(pts)}, '
          f'W0 = {W0}, total = {total}, 17*W0 = {NSQ * W0}')
    for m in msgs:
        print('DATA CHECK FAILED:', m)
    if not ok:
        return finish('NOT VERIFIED (exact data checks)', EXIT_NOT_VERIFIED, reason=msgs)
    print('exact data checks: PASS (distinct, inside, w>=1, D4-invariant, total < 17 W0, TMAX >= sqrt2-1)')

    tasks, H, TMS, grid_ok = make_tasks(K, Lint, a.grid, a.tgrid, a.maxdepth)
    if not grid_ok or not tasks:
        return finish('NOT VERIFIED (empty or invalid grid)', EXIT_NOT_VERIFIED)
    vol_all = H * H * TMS
    if sum((t[2] - t[1]) * (t[4] - t[3]) * (t[6] - t[5]) for t in tasks) != vol_all:
        return finish('NOT VERIFIED (top grid volume mismatch)', EXIT_NOT_VERIFIED)
    ntask = len(tasks)
    sig = {'format': PROGRESS_FORMAT, 'cert_sha256': cert_sha, 'checker_sha256': src_sha,
           'grid': a.grid, 'tgrid': a.tgrid, 'maxdepth': a.maxdepth}
    fresh = {}       # id -> record returned by run_task in THIS invocation
    cached = {}      # id -> record read from the progress file (resume mode only)
    rejected = {}
    if a.resume:
        if os.path.exists(a.progress):
            try:
                cached, rejected = load_cache(a.progress, sig, tasks, a.maxdepth)
            except OSError as e:
                print('UNREADABLE PROGRESS FILE:', e)
                return finish('NOT VERIFIED (unreadable progress file)', EXIT_BAD_INPUT, reason=str(e))
        print(f'resume mode: accepted {len(cached)} cached task record(s) from {a.progress}, '
              f'rejected {sum(rejected.values())} line(s)')
        for reason in sorted(rejected):
            print(f'  rejected {rejected[reason]} line(s): {reason}')
        print('resume mode: cached records are NOT recomputed; this run ends at best '
              'CONDITIONAL-ON-CACHE (exit 4), never VERIFIED')
    todo = [t for t in tasks if t[0] not in cached]
    if a.max_tasks is not None:
        todo = todo[:a.max_tasks]
    print(f'top tasks {ntask} ({a.grid}x{a.grid}x{a.tgrid}), to run {len(todo)}, procs {a.procs}, mode {mode}')
    pf = None
    if a.progress:
        try:
            pf = open(a.progress, 'a', encoding='utf-8', newline='\n')
        except OSError as e:
            print('UNWRITABLE PROGRESS FILE:', e)
            return finish('NOT VERIFIED (unwritable progress file)', EXIT_BAD_INPUT, reason=str(e))
    failed = []
    crashed = None
    dup = 0
    try:
        with Pool(a.procs, initializer=worker_init, initargs=(pts, K, W0, a.fault_task)) as pool:
            done_here = 0
            for rec in pool.imap_unordered(run_task, todo, chunksize=1):
                if rec['id'] in fresh or rec['id'] in cached:
                    dup += 1
                fresh[rec['id']] = rec
                done_here += 1
                if pf:
                    pf.write(json.dumps({'sig': sig, 'rec': rec}) + '\n')
                    pf.flush()
                if rec['status'] != 'DONE':
                    failed.append(rec)
                    print('TASK FAILED:', rec['id'], rec.get('fail'))
                    pool.terminate()
                    break
                if done_here % 50 == 0:
                    print(f'  {done_here}/{len(todo)} tasks done, {time.time() - t_start:.0f} s', flush=True)
    except Exception as e:                      # any worker exception => not verified
        crashed = f'{type(e).__name__}: {e}'
        print('EXCEPTION DURING TRAVERSAL:', crashed)
    finally:
        if pf:
            pf.close()

    results = dict(cached)
    results.update(fresh)
    ids_done = sorted(i for i, r in results.items() if r['status'] == 'DONE')
    agg = {k: sum(r[k] for r in results.values()) for k in ('nodes', 'closed', 'empty', 'irrelevant')}
    agg['max_depth_reached'] = max((r['maxdepth'] for r in results.values()), default=0)
    ex = [r['min_excess'] for r in results.values() if r['min_excess'] is not None]
    agg['min_excess_over_W0_at_closed_leaf'] = min(ex) if ex else None
    vol_done = sum(int(r['vol_top']) for r in results.values() if r['status'] == 'DONE')
    summary.update({'top_tasks': ntask, 'tasks_done': len(ids_done), 'resumed': len(cached),
                    'fresh_tasks': len(fresh), 'cache_rejected': rejected,
                    'duplicates': dup, **agg, 'volume_done_equals_domain': vol_done == vol_all})
    print(f"tasks DONE {len(ids_done)}/{ntask} (fresh {len(fresh)}, cached {len(cached)}), nodes {agg['nodes']}, "
          f"closed {agg['closed']}, empty {agg['empty']}, irrelevant {agg['irrelevant']}, "
          f"max depth {agg['max_depth_reached']}")
    if crashed:
        return finish('NOT VERIFIED (exception during traversal)', EXIT_NOT_VERIFIED, reason=crashed)
    if failed:
        return finish('NOT VERIFIED (a task failed / gave up)', EXIT_NOT_VERIFIED, failed_tasks=failed[:5])
    if a.max_tasks is not None or a.fault_task is not None:
        return finish('NOT VERIFIED (negative-control option used; traversal deliberately incomplete)',
                      EXIT_INCOMPLETE)
    if ids_done != list(range(ntask)) or dup or vol_done != vol_all:
        return finish('NOT VERIFIED (incomplete traversal accounting)', EXIT_INCOMPLETE)
    if not all(r['balanced'] for r in results.values()):
        return finish('NOT VERIFIED (volume imbalance)', EXIT_NOT_VERIFIED)
    if a.resume:
        # WP-2 guard 1 (static): resume mode never yields the unconditional verdict.
        print(f'CONDITIONAL-ON-CACHE: {len(cached)} of {ntask} task records were read from the progress file '
              f'and NOT recomputed; {len(fresh)} were computed in this run.  IF every cached record is a '
              f'genuine output of run_task of this checker (sha256 {src_sha}) on this certificate, then every '
              f'closed unit square contained in [0,{Lint}/2^{K}]^2 carries weight >= W0.  This is NOT a proof; '
              f'rerun without --resume for an unconditional result.')
        return finish('CONDITIONAL-ON-CACHE (not a proof; rerun without --resume)', EXIT_CONDITIONAL)
    try:
        # WP-2 guard 2 (dynamic): every record behind VERIFIED was computed in this invocation.
        require_fresh_provenance(fresh, cached, ntask)
    except ProvenanceError as e:
        print('PROVENANCE GUARD FAILED:', e)
        return finish('NOT VERIFIED (provenance guard)', EXIT_INCOMPLETE, reason=str(e))
    print(f'VERIFIED: every closed unit square contained in [0,{Lint}/2^{K}]^2 carries weight >= W0 '
          f'and the total weight is < 17 W0; by the weight theorem s_17 >= {Lint}/2^{K}.  '
          f'All {ntask} top tasks were computed in this invocation (fresh mode; no cached record used).')
    return finish('VERIFIED', EXIT_VERIFIED, unconditional=True)


if __name__ == '__main__':
    sys.exit(main())
