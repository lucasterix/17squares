"""Joker-Replay Seite -> Ecke (fa-family RESULT section 6): scaffold of the target family (f, c+1) from the tree
of the base family (f, c).

Usage (KLEDDAMAG_SRC set, nice -n 15):
  python3 joker_replay.py BASE_RUNDIR TARGET_RUNDIR [--dry] [--report OUT.json]
TARGET_RUNDIR/root.json must be the output of `make_tied_roots.py f c+1` (checked here: case list = the corner-zone
rule of tbnb_certify, profile = base profile with one side square turned into a corner square); TARGET_RUNDIR must
not contain events.jsonl yet.

Heuristic (the validity of the result rests ONLY on the unchanged tbnb_certify.py: root cases from the rule, every
split = split_children_tied, every leaf an exact certificate):
a packing P of the target has c+1 corner squares; one of them, the joker J, takes the place of a side square of the
base profile (the phantom).  Target node T <-> (base node B, phantom piece p, joker piece j) with
counts(T) = counts(B) - e_p + e_j.  Splits of B are mirrored on T:
  (a) split of another piece: the same split, target child k <-> base child k;
  (b) split of the phantom piece (target count n-1): target child k <-> base child k+1 (phantom in the lower half)
      or k (phantom in the upper half), chosen by the DP; if the target count is 0 there is no target split and
      T <-> base child 1 or 0 (chosen);
  (c) split of the joker piece (target count n+1): target child k <-> base child k-1 (J in the lower half) or k.
Leaves: base leaf with weights w (excluded_lp / excluded_lib) -> float check tbnb.lib_eval(classes(T), w) with the
production SAFETY; pass -> 'excluded_lib' leaf with library id 'J.<basetag>.<lid>' (w copied into target lib/);
'empty' -> 'empty' leaf if T is empty (same test as tbnb.evaluate; tbnb_certify re-checks exactly); theorem leaf ->
theorem_leaf(T); otherwise T stays open (no result line: tbnb.py continues there with its own LP).  The DP minimises the base CPU seconds of the
parts that stay open (proxy for the remaining tbnb work).
Output: TARGET_RUNDIR/events.jsonl in tbnb format; every result carries 'joker' = [base node, phantom, joker piece].
"""
import os, sys, json, time, shutil, collections
from fractions import Fraction as F
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tbnb
import tbnb_certify as tc
from tbnb_names import fname

T = tc.T
D = F(4, 5)


def pk(c):
    """piece key of a class: exact box, chain range"""
    return (tuple(str(F(v)) for v in c['box']), c['k0'], c['k1'])


def counts(classes):
    d = collections.Counter()
    for c in classes:
        if c['n'] > 0:
            d[pk(c)] += c['n']
    return d


def is_side_piece(key):
    x0, x1, y0, y1 = (F(v) for v in key[0])
    return y0 >= 0 and y1 <= D and x0 >= D and x1 <= T - D


def is_corner_piece(key):
    x0, x1, y0, y1 = (F(v) for v in key[0])
    return x0 >= 0 and y0 >= 0 and x1 <= D and y1 <= D


def piece_class(key, n, name):
    return dict(name=name, n=n, box=list(key[0]), k0=key[1], k1=key[2], signs=[1])


def halves(c, dim, cut):
    """piece keys (A, B) of the two halves of a split (x/y/t); A = lower half = the class counted by the child index"""
    kids = tc.split_children_tied([dict(c, n=1)], (0, dim, cut))
    # child 1 = the square in A, child 0 = the square in B
    return pk(kids[1][0]), pk(kids[0][0])


class Replay:
    def __init__(self, base, target):
        self.base = base; self.target = target
        self.broot, self.bnodes, self.bres = tc.load(base)
        self.troot = json.load(open(os.path.join(target, 'root.json')))
        self.tag = os.path.basename(os.path.normpath(base)).replace('tbnb_', '')
        self.kids = collections.defaultdict(list)
        for nid, nd in self.bnodes.items():
            if nd.get('parent'):
                self.kids[nd['parent']].append(nid)
        self._cpu = {}
        self.memo = {}
        self.nchecks = 0; self.tcheck = 0.0

    # ---------- base tree helpers
    def cpu(self, b):
        """CPU seconds of the base subtree under b (the proxy for the work of a target node that stays open)"""
        if b not in self._cpu:
            s = float(self.bres.get(b, {}).get('secs', 0) or 0)
            for k in self.kids[b]:
                s += self.cpu(k)
            if b not in self.bres:
                s += 600.0          # open base node: at least one LP
            self._cpu[b] = max(s, 60.0)
        return self._cpu[b]

    def jlid(self, lid):
        if lid in ('MT23', 'TT14'):
            return lid
        return 'J.%s.%s' % (self.tag, lid)

    def ensure_lib(self, lid):
        """copy the base vector of library id lid into the target lib/ (immutable ids, S1)"""
        j = self.jlid(lid)
        src = os.path.join(self.base, 'lib', '%s.npy' % fname(lid))
        dst = os.path.join(self.target, 'lib', '%s.npy' % fname(j))
        if not os.path.exists(src):
            return None
        if os.path.exists(dst):
            assert np.array_equal(np.load(dst), np.load(src)), 'library id %s exists with other weights' % j
        else:
            shutil.copy(src, dst)
        return j

    def tclasses(self, b, p, j):
        """canonical target class list of (base node b, phantom p, joker j)"""
        out = []; seen_j = False
        for c in self.bnodes[b]['classes']:
            k = pk(c); n = c['n'] - (k == p) + (k == j)
            seen_j |= k == j
            if n > 0:
                out.append(dict(c, n=n))
        if not seen_j:
            out.append(piece_class(j, 1, 'corner.J'))
        return out

    # ---------- DP
    def value(self, b, p, j):
        """(cost, plan) for target node <-> (b, p, j)"""
        key = (b, p, j)
        if key in self.memo:
            return self.memo[key]
        if b not in self.bnodes:
            self.memo[key] = (600.0, ('open', b, None))
            return self.memo[key]
        r = self.bres.get(b)
        st = r['status'] if r else None
        ncl = self.tclasses(b, p, j)
        assert sum(c['n'] for c in ncl) == 17
        if st == 'split':
            val = self.value_split(b, p, j, r)
        elif st in ('excluded_lp', 'excluded_lib'):
            lid = r['lib']; jl = self.ensure_lib(lid)
            ok = False; sp = None
            if jl is not None:
                t0 = time.time()
                saf = float(os.environ.get('THM_LIB_SAFETY', '5e-5')) if jl in ('MT23', 'TT14') else None
                ok, sp = tbnb.lib_eval(ncl, jl, saf)
                self.nchecks += 1; self.tcheck += time.time() - t0
            val = (0.0, ('lib', jl, sp)) if ok else (self.cpu(b), ('open', b, sp))
        elif st == 'empty':
            cls = self.empty_class(ncl)
            val = (0.0, ('empty', cls)) if cls else (self.cpu(b), ('open', b, None))
        elif st and st.startswith('thm_'):
            from tbnb_thm import theorem_leaf
            thm = theorem_leaf(ncl, lambda k1: min(k1 * tbnb.WIDTH, tbnb.THI))
            val = (0.0, ('thm', thm)) if thm else (self.cpu(b), ('open', b, None))
        else:
            val = (self.cpu(b), ('open', b, None))
        self.memo[key] = val
        return val

    def empty_class(self, classes):
        for c in classes:
            fb = tbnb.fbox(c); r = tbnb.G['full'][c['k0']]['rf']
            if c['n'] >= 1 and (max(r, fb[0]) > min(tbnb.LF - r, fb[1]) or max(r, fb[2]) > min(tbnb.LF - r, fb[3])):
                return c.get('name', 'c')
        return None

    def value_split(self, b, p, j, r):
        i, dim, cut = r['split']
        cb = self.bnodes[b]['classes']; c = cb[i]; P = pk(c); nb = c['n']
        kb = ['%s.%d' % (b, k) for k in range(1 if dim == 'q' else nb + 1)]
        if P != p and P != j:
            subs = [self.value(x, p, j) for x in kb]
            return (sum(s[0] for s in subs), ('split', P, dim, cut, [(x, p, j) for x in kb], subs))
        assert dim in ('x', 'y', 't'), 'phantom/joker piece split by %s' % dim
        A, B = halves(c, dim, cut)
        if P == p:
            nt = nb - 1
            if nt == 0:
                opts = [(kb[1], A, j), (kb[0], B, j)]
                best = min(opts, key=lambda o: self.value(*o)[0])
                v = self.value(*best)
                return (v[0], ('pass', best, v))
            ch = []
            for k in range(nt + 1):
                opts = [(kb[k + 1], A, j), (kb[k], B, j)]
                ch.append(min(opts, key=lambda o: self.value(*o)[0]))
        else:
            nt = nb + 1
            ch = []
            for k in range(nt + 1):
                opts = ([(kb[k - 1], p, A)] if k >= 1 else []) + ([(kb[k], p, B)] if k <= nb else [])
                ch.append(min(opts, key=lambda o: self.value(*o)[0]))
        subs = [self.value(*o) for o in ch]
        return (sum(s[0] for s in subs), ('split', P, dim, cut, ch, subs))

    # ---------- root
    def check_roots(self):
        rule = self.troot['case_rule']; brule = self.broot['case_rule']
        assert rule['type'] == brule['type'] == 'corner_zones' and rule['D'] == brule['D'] and rule['W'] == brule['W']
        tp, bp = rule['profile'], brule['profile']
        assert tp['interior'] == bp['interior'] and tp['corner'] == bp['corner'] + 1 and tp['side'] == bp['side'] - 1, \
            'target profile must be base profile with one side square -> corner'
        exp = tc.corner_zone_cases(rule)
        assert sorted(tc.norm(c) for c in exp) == sorted(tc.norm(c) for c in self.troot['cases']), 'target root is not the rule output'
        assert self.bres.get('r', {}).get('status') == 'cases'

    def root_options(self, tcase):
        """(base case id, phantom, joker) options of a target root case"""
        D_, W = F(self.troot['case_rule']['D']), F(self.troot['case_rule']['W'])
        corner = (tuple(str(v) for v in (F(0), D_, F(0), D_)), 0, tbnb.NFULL)
        sides = [(tuple(str(v) for v in (D_, D_ + W, F(0), D_)), 0, tbnb.NFULL),
                 (tuple(str(v) for v in (T - D_ - W, T - D_, F(0), D_)), 0, tbnb.NFULL),
                 (tuple(str(v) for v in (D_ + W, T - D_ - W, F(0), D_)), 0, tbnb.NFULL)]
        ct = counts(tcase); out = []
        for sp in sides:
            exp = ct.copy(); exp[corner] -= 1; exp[sp] += 1; exp = +exp
            for jb in range(len(self.broot['cases'])):
                bid = 'r.%d' % jb
                if counts(self.bnodes[bid]['classes']) == exp:
                    out.append((bid, sp, corner))
        return out

    # ---------- output
    def run(self, dry=False):
        tbnb.init_worker(self.target)
        os.makedirs(os.path.join(self.target, 'lib'), exist_ok=True)
        os.makedirs(os.path.join(self.target, 'rows'), exist_ok=True)
        evf = os.path.join(self.target, 'events.jsonl')
        assert not os.path.exists(evf), 'target events.jsonl exists'
        for name in ('MT23', 'TT14'):
            src = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'thm_certs', name + '.npy')
            dst = os.path.join(self.target, 'lib', name + '.npy')
            if not os.path.exists(dst):
                shutil.copy(src, dst)
            bsrc = os.path.join(self.base, 'lib', name + '.npy')
            if os.path.exists(bsrc):
                assert np.array_equal(np.load(bsrc), np.load(dst)), name + ' of the base differs from thm_certs'
        self.lines = []; self.stats = collections.Counter(); self.open_cpu = 0.0; self.leaf_sp = []
        plans = []
        if 'cases' in self.troot:
            self.check_roots()
            for jt, tcase in enumerate(self.troot['cases']):
                opts = self.root_options(tcase)
                assert opts, 'no base case for target case %d' % jt
                best = min(opts, key=lambda o: self.value(*o)[0])
                plans.append((best, self.value(*best)))
            self.log('node', node=dict(id='r', parent=None, depth=0, classes=None))
            for jt, tcase in enumerate(self.troot['cases']):
                self.log('node', node=dict(id='r.%d' % jt, parent='r', depth=1, classes=tcase, libs=[], warm=self.troot.get('warm_rows')))
            self.log('result', res=dict(id='r', status='cases', n=len(self.troot['cases']), rule=self.troot.get('case_rule')))
            for jt, tcase in enumerate(self.troot['cases']):
                (bid, p, j), v = plans[jt]
                self.walk('r.%d' % jt, tcase, 1, (bid, p, j), v, logged=True)
        else:
            # single-node roots (test mode, like lead/mini_q): target root = base root - e_p + e_j with a side piece p
            # and a corner piece j (the certifier only checks sum n = 17 for such roots)
            assert 'cases' not in self.broot
            d = counts(self.troot['classes']); d.subtract(counts(self.bnodes['r']['classes']))
            neg = [k for k, v in d.items() if v == -1]; pos = [k for k, v in d.items() if v == 1]
            assert len(neg) == 1 and len(pos) == 1 and all(v in (-1, 0, 1) for v in d.values()), 'target root != base root - e_p + e_j'
            p, j = neg[0], pos[0]
            assert is_side_piece(p) and is_corner_piece(j), 'phantom must be a side piece, joker a corner piece'
            v = self.value('r', p, j); plans.append((('r', p, j), v))
            self.walk('r', self.troot['classes'], 0, ('r', p, j), v, logged=False, parent=None)
        if not dry:
            with open(evf, 'w') as fh:
                for kind, kw in self.lines:
                    kw['kind'] = kind
                    fh.write(json.dumps(kw) + '\n')
        return dict(stats=dict(self.stats), open_base_cpu_h=self.open_cpu / 3600, base_cpu_h=self.cpu('r') / 3600,
                    float_checks=self.nchecks, float_check_secs=self.tcheck, leaf_surplus=self.leaf_sp,
                    roots=[[pl[0][0], pl[1][0] / 3600] for pl in plans])

    def log(self, kind, **kw):
        self.lines.append((kind, kw))

    def walk(self, tid, tcl, depth, state, v, logged=False, parent=None):
        b, p, j = state
        while v[1][0] == 'pass':
            state = v[1][1]; v = v[1][2]; b, p, j = state
        # the target list and the base state must agree (counts(T) = counts(B) - e_p + e_j)
        assert b not in self.bnodes or counts(tcl) == counts(self.tclasses(b, p, j)), 'mapping mismatch at %s <- %s' % (tid, b)
        if not logged:
            self.log('node', node=dict(id=tid, parent=parent, depth=depth, classes=tcl, libs=[], warm=None))
        kind = v[1][0]; jk = [b, list(p[0]) + [p[1], p[2]], list(j[0]) + [j[1], j[2]]]
        if kind == 'open':
            self.stats['open'] += 1; self.open_cpu += v[0]
            return
        if kind == 'lib':
            self.stats['excluded_lib'] += 1; self.leaf_sp.append([tid, v[1][1], v[1][2]])
            self.log('result', res=dict(id=tid, status='excluded_lib', lib=v[1][1], surplus=v[1][2], secs=0.0, joker=jk))
            return
        if kind == 'empty':
            self.stats['empty'] += 1
            self.log('result', res=dict(id=tid, status='empty', cls=v[1][1], secs=0.0, joker=jk))
            return
        if kind == 'thm':
            self.stats[v[1][1]] += 1
            self.log('result', res=dict(id=tid, status=v[1][1], secs=0.0, joker=jk))
            return
        assert kind == 'split'
        _, P, dim, cut, ch, subs = v[1]
        it = [q for q, c in enumerate(tcl) if pk(c) == P]
        assert len(it) == 1, 'split piece not unique in target node %s' % tid
        spl = (it[0], dim, cut)
        res = dict(id=tid, status='split', split=list(spl), secs=0.0, joker=jk)
        if dim == 'q':
            res['op'] = 'reduce'
        self.log('result', res=res)
        self.stats['split'] += 1
        kids = tbnb.split_children_tied(tcl, spl)
        ex = tc.split_children_tied(tcl, spl)
        assert len(kids) == len(ex) == len(ch)
        for k, (kc, st, sv) in enumerate(zip(kids, ch, subs)):
            assert tc.norm(kc) == tc.norm(ex[k])
            self.walk('%s.%d' % (tid, k), kc, depth + 1, st, sv, parent=tid)


def main():
    base, target = sys.argv[1], sys.argv[2]
    dry = '--dry' in sys.argv
    rep = Replay(base, target).run(dry)
    print(json.dumps({k: v for k, v in rep.items() if k != 'leaf_surplus'}, indent=1))
    if '--report' in sys.argv:
        json.dump(rep, open(sys.argv[sys.argv.index('--report') + 1], 'w'), indent=1)


if __name__ == '__main__':
    main()
