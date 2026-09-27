"""O1 L3-valley: shared helpers (geometry of cells/parts, job naming, result classification, the resolution plan and
the certificate composer).  NEW code of the O1 package (not part of g4b); the engine in code/s42l3bf is g4b's, unchanged.

Grid (g4b far grid): cell (k, l) = t = phi6 in [10+k, 11+k], g = phi5 in [10+l, 11+l] degrees, 0 <= k, l < 70.
Parts of a cell:
  L1  the cell itself                       -> far root, far_l3bf.py  T_LO=G_LO=10, SLAB=1   (grid index k, l)
  L2  half cell (k2, l2) = (2k+a, 2l+b)     -> far root, far_l3bf.py  T_LO=G_LO=10, SLAB=1/2 (grid index k2, l2)
  L3  quarter cell (kq, lq) = (2k2+a2, 2l2+b2) -> 32 local roots (frame orthants), bb_l3bf.py t0 = 10+kq/4, g0 = 10+lq/4, SLAB=1/4
A part is refined only if its root did not certify for a budget reason (cap / depth / lperror / nobasis); status 'below'
(float LP value under the target at a box centre) cannot be repaired by refinement and makes the cell OPEN at once.

Composer: the certificate of a cell refined to level 2/3 is ONE far-format line (slab 1, orth -1) whose tree starts with
empty split entries (split t, split g at the midpoints; for quarters split t, g again; then split the five frame tilts
d8, d11, d13, d14, d16 at 0 = the local orthant boxes), followed by the part trees in pre-order (lower half first).
The unchanged far checker check_l3_bf_far re-derives every box by exact midpoint splits (t, g: multiples of 1/4 are exact
doubles; frame: 0.5*(-0.1+0.1) = 0), so it re-verifies every node test of every part on exactly the part's own boxes.
"""
import json, os, hashlib
from fractions import Fraction as F

T_LO = G_LO = 10
NCELL = 70
TARGET = '4675550093604551/1000000000000000'     # U_HI + MU_P of g4b (bb_s42_orig.py); the checkers require this string
WIN = '1/10'
REFINE = ('cap', 'depth', 'lperror', 'nobasis')   # budget / numerical statuses: refinement may help
LEVEL_NAMES = {1: 'L1', 2: 'L2', 3: 'L3'}


# ------------------------------------------------------------------------------------------------------------ naming
def job_id(level, a, b):
    return {1: 'c_%02d_%02d', 2: 'h_%03d_%03d', 3: 'q_%03d_%03d'}[level] % (a, b)


def parse_job_id(jid):
    p, a, b = jid.split('_')
    return {'c': 1, 'h': 2, 'q': 3}[p], int(a), int(b)


def cell_of(level, a, b):
    s = {1: 1, 2: 2, 3: 4}[level]
    return a // s, b // s


def box(level, a, b):
    """(t0, g0, slab) as Fractions (degrees)."""
    s = {1: F(1), 2: F(1, 2), 3: F(1, 4)}[level]
    return T_LO + a * s, G_LO + b * s, s


def halves(k, l):
    return [(2 * k + a, 2 * l + b) for a in (0, 1) for b in (0, 1)]          # order = composer order


def quarters(k2, l2):
    return [(2 * k2 + a, 2 * l2 + b) for a in (0, 1) for b in (0, 1)]


def read_cells(fn):
    out = []
    for line in open(fn):
        line = line.split('#')[0].strip()
        if not line:
            continue
        for tok in line.replace(',', ' ').split():
            k, l = (int(x) for x in tok.split(':'))
            assert 0 <= k < NCELL and 0 <= l < NCELL, tok
            out.append((k, l))
    assert len(out) == len(set(out)), 'duplicate cells'
    return out


def sha256_file(fn):
    h = hashlib.sha256()
    with open(fn, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def cell_margin(k, l):
    """FLOAT selection margin of g4b (make_far_lists.py / far_post.py): min of H_L3 on the 9x9 sub-grid of the cell - U."""
    from closed import H_L3
    sub = [i / 8 for i in range(9)]
    return min(H_L3(T_LO + k + x, G_LO + l + y) for x in sub for y in sub) - 4.675530093604551


# ------------------------------------------------------------------------------------------------------------ job files
def job_paths(work, jid):
    lev = LEVEL_NAMES[parse_job_id(jid)[0]]
    d = os.path.join(work, 'jobs', lev)
    return dict(dir=d, cert=os.path.join(d, jid + '.jsonl'), log=os.path.join(d, jid + '.log'),
                done=os.path.join(d, jid + '.done.json'), attempts=os.path.join(d, jid + '.attempts'))


def expected_keys(jid):
    """identity of the certificate lines a job must produce."""
    level, a, b = parse_job_id(jid)
    if level in (1, 2):
        return [('far', a, b)]
    t0, g0, _ = box(3, a, b)
    return [('loc', str(t0), str(g0), o) for o in range(32)]


def line_key(level, d):
    if level in (1, 2):
        return ('far', d.get('k'), d.get('l'))
    return ('loc', d.get('t0'), d.get('g0'), d.get('orth'))


def read_job_lines(jid, fn):
    """complete, parseable lines of this job (dict key -> (raw line, parsed)); first occurrence wins."""
    level = parse_job_id(jid)[0]
    want = set(expected_keys(jid))
    out = {}
    if not os.path.exists(fn):
        return out
    with open(fn, 'rb') as f:
        data = f.read()
    pieces = data.split(b'\n')
    if not data.endswith(b'\n'):
        pieces = pieces[:-1]          # truncated last line (process killed while writing): ignored
    for raw in pieces:
        if not raw.strip():
            continue
        try:
            d = json.loads(raw)
        except Exception:
            continue
        key = line_key(level, d)
        if key in want and key not in out:
            out[key] = (raw.decode() + '\n', d)
    return out


def sanitize_job_file(jid, fn):
    """drop a truncated last line / foreign / duplicate lines before a (re)start, so the engine's resume logic works."""
    if not os.path.exists(fn):
        return 0
    lines = read_job_lines(jid, fn)
    order = [k for k in expected_keys(jid) if k in lines]
    tmp = fn + '.tmp'
    with open(tmp, 'w') as f:
        f.write(''.join(lines[k][0] for k in order))
    os.replace(tmp, fn)
    return len(order)


def classify(jid, fn):
    """-> dict(status, statuses, nodes, leaves, tests, lps, cpu_engine, max_root_nodes, max_depth, lines).
    status: ok (every root 'ok') | refine (some root cap/depth/lperror/nobasis, none worse) | below (some root 'below')
            | fail (unknown root status) | incomplete (lines missing or foreign)."""
    level = parse_job_id(jid)[0]
    lines = read_job_lines(jid, fn)
    keys = expected_keys(jid)
    st = dict(nodes=0, leaves=0, tests=0, lps=0, cpu_engine=0.0, max_root_nodes=0, max_depth=0, statuses={})
    for k in keys:
        if k not in lines:
            continue
        d = lines[k][1]
        s = d.get('stats', {})
        for f in ('nodes', 'leaves', 'tests', 'lps'):
            st[f] += int(s.get(f, 0))
        st['cpu_engine'] += float(s.get('cpu_s', 0.0))
        st['max_root_nodes'] = max(st['max_root_nodes'], int(s.get('nodes', 0)))
        st['max_depth'] = max(st['max_depth'], int(s.get('max_depth', 0)))
        st['statuses'][d.get('status')] = st['statuses'].get(d.get('status'), 0) + 1
        bad = (d.get('sub') != 'l3h' or d.get('variant') != 'bisector' or d.get('w') != WIN or d.get('target') != TARGET)
        if bad:
            st['status'] = 'incomplete'
            st['why'] = 'foreign line (sub/variant/w/target differ)'
            return st
    st['lines'] = sum(1 for k in keys if k in lines)
    if st['lines'] < len(keys):
        st['status'] = 'incomplete'
    elif st['statuses'].get('below'):
        st['status'] = 'below'
    elif any(s not in REFINE and s != 'ok' for s in st['statuses']):
        st['status'] = 'fail'
    elif any(s != 'ok' for s in st['statuses']):
        st['status'] = 'refine'
    else:
        st['status'] = 'ok'
    return st


def load_done(work):
    done = {}
    for lev in ('L1', 'L2', 'L3'):
        d = os.path.join(work, 'jobs', lev)
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            if fn.endswith('.done.json'):
                try:
                    r = json.load(open(os.path.join(d, fn)))
                except Exception:
                    continue
                done[r['job']] = r
    return done


# ------------------------------------------------------------------------------------------------------------ plan
def plan(cells, done, max_level=3, start_level=1):
    """declarative resolution: for every cell -> info(state, level, reasons, parts) and the list of jobs still needed.
    state: CLOSED | OPEN | PENDING.  Job results: ok | refine (budget: cap/depth/lperror/nobasis) | below | fail | error
    (error = the process failed 3 times).  Only 'refine' is refined (if max_level allows); everything else is terminal."""
    need, cellinfo = [], {}

    def res(jid):
        r = done.get(jid)
        return None if r is None else r['status']

    def why(jid, lev, r):
        return '%s@L%d:%s' % (jid, lev, 'cap' if r == 'refine' else r)

    for (k, l) in cells:
        info = dict(state='PENDING', level=None, reasons=[], parts=[])
        if start_level <= 1:
            j1 = job_id(1, k, l)
            r1 = res(j1)
            if r1 is None:
                need.append(j1); cellinfo[(k, l)] = info; continue
            if r1 == 'ok':
                info.update(state='CLOSED', level=1, parts=[j1]); cellinfo[(k, l)] = info; continue
            if r1 != 'refine' or max_level < 2:
                info.update(state='OPEN', reasons=[why(j1, 1, r1)]); cellinfo[(k, l)] = info; continue
        lev_used, pending, parts = 1, False, []
        for (k2, l2) in halves(k, l):
            j2 = job_id(2, k2, l2)
            if start_level <= 2:
                r2 = res(j2)
                if r2 is None:
                    need.append(j2); pending = True; continue
                if r2 == 'ok':
                    parts.append(j2); lev_used = max(lev_used, 2); continue
                if r2 != 'refine' or max_level < 3:
                    info['reasons'].append(why(j2, 2, r2)); continue
            for (kq, lq) in quarters(k2, l2):
                j3 = job_id(3, kq, lq)
                r3 = res(j3)
                if r3 is None:
                    need.append(j3); pending = True; continue
                if r3 == 'ok':
                    parts.append(j3); lev_used = 3; continue
                info['reasons'].append(why(j3, 3, r3))
        if info['reasons']:
            info['state'] = 'OPEN'            # jobs of the cell still queued are run anyway (complete diagnostics)
        elif not pending:
            info.update(state='CLOSED', level=lev_used)
        info['parts'] = parts
        cellinfo[(k, l)] = info
    return cellinfo, need


# ------------------------------------------------------------------------------------------------------------ composer
def _one_line(work, jid, key):
    lines = read_job_lines(jid, job_paths(work, jid)['cert'])
    return lines[key][1]


def _check_part(d, level, a, b, orth=None):
    t0, g0, s = box(level, a, b)
    ok = (d['sub'] == 'l3h' and d.get('variant') == 'bisector' and d['w'] == WIN and d['target'] == TARGET
          and d['status'] == 'ok' and d['t0'] == str(t0) and d['g0'] == str(g0) and d['slab'] == str(s))
    if level in (1, 2):
        ok = ok and d['orth'] == -1 and (d['k'], d['l']) == (a, b)
    else:
        ok = ok and d['orth'] == orth
    if not ok:
        raise ValueError('part line inconsistent: level %d (%d,%d) orth %s' % (level, a, b, orth))


def orth_tree(trees, u=0, prefix=0):
    """split the frame tilts d8, d11, d13, d14, d16 (params 7..11) at 0, lower half first: leaves = orthants 0..31
    (bit 4-u of the orthant index = upper half of parameter 7+u, exactly bb_l3bf.root_box / check_l3_bf.root_box)."""
    if u == 5:
        return list(trees[prefix])
    return [[7 + u, []]] + orth_tree(trees, u + 1, 2 * prefix) + orth_tree(trees, u + 1, 2 * prefix + 1)


def compose_cell(work, k, l, info):
    """one far-format certificate line (dict) for a CLOSED cell."""
    comp, st = [], dict(nodes=0, leaves=0, part_roots=0, tests=0, lps=0, cpu_s=0.0)

    def use(jid, d):
        s = d['stats']
        for f in ('tests', 'lps'):
            st[f] += s.get(f, 0)
        st['cpu_s'] += s.get('cpu_s', 0.0)
        st['part_roots'] += 1

    if info['level'] == 1:
        j1 = job_id(1, k, l)
        d = _one_line(work, j1, ('far', k, l)); _check_part(d, 1, k, l); use(j1, d)
        tree = d['tree']
        comp.append(dict(level=1, job=j1, sha256=sha256_file(job_paths(work, j1)['cert'])))
    else:
        parts = set(info['parts'])
        tree = [[0, []]]
        for a in (0, 1):
            tree.append([1, []])
            for b in (0, 1):
                k2, l2 = 2 * k + a, 2 * l + b
                j2 = job_id(2, k2, l2)
                if j2 in parts:
                    d = _one_line(work, j2, ('far', k2, l2)); _check_part(d, 2, k2, l2); use(j2, d)
                    tree += d['tree']
                    comp.append(dict(level=2, job=j2, sha256=sha256_file(job_paths(work, j2)['cert'])))
                    continue
                tree.append([0, []])
                for a2 in (0, 1):
                    tree.append([1, []])
                    for b2 in (0, 1):
                        kq, lq = 2 * k2 + a2, 2 * l2 + b2
                        j3 = job_id(3, kq, lq)
                        if j3 not in parts:
                            raise ValueError('cell %d:%d: part %s missing' % (k, l, j3))
                        t0, g0, _ = box(3, kq, lq)
                        lines = read_job_lines(j3, job_paths(work, j3)['cert'])
                        trees = []
                        for o in range(32):
                            d = lines[('loc', str(t0), str(g0), o)][1]
                            _check_part(d, 3, kq, lq, o); use(j3, d)
                            trees.append(d['tree'])
                        tree += orth_tree(trees)
                        comp.append(dict(level=3, job=j3, sha256=sha256_file(job_paths(work, j3)['cert'])))
    st['nodes'] = len(tree)                          # = entries the checker walks (composite split entries included)
    st['leaves'] = sum(1 for e in tree if e[0] < 0)
    st['cpu_s'] = round(st['cpu_s'], 3)
    return dict(sub='l3h', variant='bisector', t0=str(T_LO + k), g0=str(G_LO + l), k=k, l=l, slab='1', orth=-1, w=WIN,
                target=TARGET, status='ok', stats=st, level=info['level'], composed_from=comp, tree=tree)
