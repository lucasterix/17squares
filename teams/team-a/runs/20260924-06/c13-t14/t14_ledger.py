"""t14_ledger.py -- combined ledger checker for T(theta*)-RC (bookkeeping only; own code of c13-t14).

usage: /opt/homebrew/bin/python3 t14_ledger.py LEDGER.json
LEDGER: {"theta": "13",
         "t12": {"base": "<repo-relative base dir>", "ledger": "pf/ledger_T12.json", "shards": "pf/shards",
                 "box": "9/10:12,9/10:12,9/10:12,9/10:12"},
         "ck": {"shards": "cert/pf/shards_ck", "boxes": [...], "minexp": 9, "tmin": "1/16000", "adaptive": true}}

Checks (prints LEDGER PASS only if all hold; it never re-runs a search -- every shard is deterministic and
can be re-run with cert/pf_run_ck.py):
 (0) CODE PINS: every certifier file in cert/ has the sha256 recorded in cert/pf/FROZEN_SHA256_T12.txt or
     cert/pf/FROZEN_SHA256_T14.txt, and these two files are byte-identical to the committed base copies.
 (1) T12 COMPONENT (reuse, not recomputation): the base's T12 ledger is re-checked by the hash-identical copy
     cert/pf_ledger.py, reading the base shard files read-only (PF_SHARDS = absolute base shard dir); it must
     print LEDGER PASS (8 roots of the symmetric box [9/10,12]^4 closed, code hashes = frozen T12 hashes).
 (2) NEW COMPONENT: for every box of "ck" and every root (8 for a symmetric box, 48 for a rank-labelled
     box), the root is CLOSED in the sense of pf_ledger_ck.py (same rule, re-implemented here): the shard
     file records the box, [root], the path, the ledger's parameters, 0 leaves and the sha256 of the
     current cert/p3fold_ck.py, pf_fast.py, p3cert2.py, c13r2_kernel.py; and it has status PASS, or status
     CHECKPOINT with every listed path a strict extension of its own path and CLOSED recursively.
 (2') OPTIONAL REUSE ("reuse" key; Lemma ROOT-REUSE of T14RC.txt): a root ri of a rank-labelled "ck" box B
     that is not closed by its own shards counts as closed if (i) every tilt interval of B lies in [a,b], the
     side of the symmetric reuse box [a,b]^4, (ii) the corner-sign pattern of ri (signs of the squares at the
     corners (d,s),(s,d),(s,s)) is the sign pattern of symmetric root r, and (iii) root r of [a,b]^4 is CLOSED
     in one of the listed reuse shard directories (the base's, read-only, and/or this worker's own) under the
     same rule as (2) (parameters and code hashes must
     match, i.e. the committed base shards were produced by the same frozen p3fold_ck.py).  For a SYMMETRIC
     "ck" box inside [a,b]^4, root r itself is reused (same sign pattern, same fixed bijection).
 (3) COVERAGE: the T12 box together with the "ck" boxes covers the rank-labelled region
     S(theta) = {theta >= t1 >= t2 >= t3 >= t4 >= 9/10} (cert/pf_cover.py, exact rational bisection).
"""
import itertools
import json, sys, os, hashlib, subprocess
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, 'cert')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, CERT)
from pf_cover import covers, parse_box          # noqa: E402  (hash-pinned copy)
PY = '/opt/homebrew/bin/python3'


def sha_file(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def tag(box, r):
    return box.replace('/', 'o').replace(':', '-').replace(',', '_') + '__r%02d' % r


def nroots(box):
    return 8 if len(set(box.split(','))) == 1 else 48


def load(f):
    try:
        return json.load(open(f))
    except Exception:
        return None


def main():
    L = json.load(open(sys.argv[1])); bad = []
    # (0) code pins
    pins = {}
    for fz in ('FROZEN_SHA256_T12.txt', 'FROZEN_SHA256_T14.txt'):
        mine = os.path.join(CERT, 'pf', fz)
        base = os.path.join(ROOT, L['t12']['base'], 'pf', fz)
        if sha_file(mine) != sha_file(base):
            bad.append(('frozen list differs from base', fz))
        for line in open(mine):
            hx, name = line.split()
            if sha_file(os.path.join(CERT, name)) != hx:
                bad.append(('code hash', name))
            pins[name] = hx
    print('code pins checked:', len(pins), 'files')
    # (1) T12 component
    t12 = L['t12']
    env = dict(os.environ); env['PF_SHARDS'] = os.path.join(ROOT, t12['base'], t12['shards'])
    pr = subprocess.run([PY, 'pf_ledger.py', os.path.join(ROOT, t12['base'], t12['ledger'])], cwd=CERT,
                        env=env, capture_output=True, text=True)
    out = pr.stdout.strip().splitlines()
    print('T12 component (base shards, read-only):', ' | '.join(out[-2:]))
    if not out or out[-1] != 'LEDGER PASS':
        bad.append(('T12 component', out[-1:] if out else pr.stderr[-200:]))
    tl = json.load(open(os.path.join(ROOT, t12['base'], t12['ledger'])))
    if tl['p3fold']['boxes'] != [t12['box']]:
        bad.append(('T12 box mismatch', tl['p3fold']['boxes']))
    # (2) new component
    P = L['ck']; SH = os.path.join(HERE, P['shards'])
    cur = {f: pins[f] for f in ('p3fold_ck.py', 'p3cert2.py', 'c13r2_kernel.py', 'pf_fast.py')}
    stats = {'files': 0, 'checkpoints': 0, 'nodes': 0}
    sys.setrecursionlimit(100000)

    def closed(box, r, p, SH=SH, st_=stats):
        f = os.path.join(SH, tag(box, r) + ('__p' + '.'.join(map(str, p)) if p else '') + '.json')
        J = load(f)
        if not (J is not None and J.get('box') == box and J.get('roots') == [r] and J.get('sha256') == cur
                and J.get('minexp') == P['minexp'] and J.get('tmin') == P['tmin']
                and J.get('adaptive') == P['adaptive'] and J.get('n_leaves') == 0
                and J.get('path', []) == list(p)):
            return False
        st_['files'] += 1; st_['nodes'] += J['nodes']
        st = str(J.get('status', ''))
        if st.startswith('PASS'):
            return True
        if st.startswith('CHECKPOINT'):
            st_['checkpoints'] += 1
            return all(len(q) > len(p) and tuple(q[:len(p)]) == tuple(p) and closed(box, r, tuple(q), SH, st_)
                       for q in J['checkpoint'])
        return False
    # optional reuse of closed symmetric roots of the base (Lemma ROOT-REUSE)
    RU = L.get('reuse'); reuse_ok = {}; rstats = {'files': 0, 'checkpoints': 0, 'nodes': 0}
    if RU:
        if not (RU['minexp'] == P['minexp'] and RU['tmin'] == P['tmin'] and RU['adaptive'] == P['adaptive']):
            bad.append(('reuse parameters differ',))
        rbox = RU['box']; assert len(set(rbox.split(','))) == 1
        srcs = RU['shards'] if isinstance(RU['shards'], list) else [RU['shards']]
        for src in srcs:
            RSH = os.path.join(ROOT, src); st1 = {'files': 0, 'checkpoints': 0, 'nodes': 0}
            got = []
            for r in range(8):
                if not reuse_ok.get(r) and closed(rbox, r, (), RSH, st1):
                    reuse_ok[r] = True; got.append(r)
            for k in rstats:
                rstats[k] += st1[k]
            print('reuse: symmetric box', rbox, 'closed roots in', src, ':', got, st1)
        ra, rb = parse_box(rbox)[0]
    perms = list(itertools.permutations([1, 2, 3])); sgs = list(itertools.product((1, -1), repeat=3))

    def pattern(ri):                     # ranked root index -> symmetric root index (corner-sign pattern)
        pm, sg = perms[ri // 8], sgs[ri % 8]
        pat = [0, 0, 0]
        for j in range(3):
            pat[pm[j] - 1] = sg[j]
        return sgs.index(tuple(pat))
    boxes = [parse_box(t12['box'])]; nreused = 0
    for box in P['boxes']:
        n0 = stats['nodes']; nopen = 0; nre = 0
        pb = parse_box(box)
        for r in range(nroots(box)):
            if closed(box, r, ()):
                continue
            if (RU and all(ra <= lo and hi <= rb for lo, hi in pb)
                    and reuse_ok.get(pattern(r) if nroots(box) == 48 else r)):
                nre += 1; continue
            bad.append(('root not closed', box, r)); nopen += 1
        nreused += nre
        print('box', box, 'roots', nroots(box), 'closed by own shards', nroots(box) - nopen - nre,
              'closed by reuse', nre, 'open', nopen, 'own nodes', stats['nodes'] - n0)
        boxes.append(pb)
    # (3) coverage
    ok, n, cell = covers(boxes, Fr(L['theta']))
    if not ok:
        bad.append(('cover', [(str(a), str(b)) for a, b in cell] if cell else None))
    print('new component', stats, '; ranked roots closed by reuse:', nreused,
          '; cover of S(%s): cells %d, ok %s' % (L['theta'], n, ok))
    if bad:
        print('LEDGER FAIL', bad[:12]); sys.exit(1)
    print('LEDGER PASS')


if __name__ == '__main__':
    main()
