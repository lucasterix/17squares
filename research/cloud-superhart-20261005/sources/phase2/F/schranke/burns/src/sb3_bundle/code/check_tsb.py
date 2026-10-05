"""Independent EXACT checker for tied g10 leaf certificates ('excluded_g10_tied/1', d1-tied-g10).

Separate code path from the producer tg10.py (no import of it, of guide.py or of the n2 search code cegar.py):
  * the tied node is re-read from NODE.json (the REPLAYED node of the certifier) and must equal the certificate's
    class list exactly; binding_sha256 = sha256 of the canonical class list must match;
  * the 8 D4 images of every piece are re-derived here in rational arithmetic (own D4 code, convention of
    check_geo2.py: r quarter turns (x,y) -> (T-y, x), then the diagonal reflection if g >= 4; t-interval [a,b] ->
    [a,b] or [-b,-a]); the certificate's image list of every kept class must COVER them (box and t-interval
    containment, exact) and its image 0 must contain the identity image (WLOG of the anchor);
  * kept counts 0 <= keep_k <= n_k (sub-packing lemma for the dropped squares); classes in g10_skip enter the
    image enumeration and the nogoods but not the chains (sub-packing lemma per survivor);
  * every nogood's refutation is verified by n2's independent exact checker check_proof.py (via check_geo2.verify_tree);
  * coverage: this file's own DFS over all image assignments of the kept slots with the WLOG (anchor slot = first
    slot of its class has image 0; indices non-decreasing inside each class); every assignment that contains no
    nogood must be a listed survivor;
  * every reached survivor: its untied node is re-derived here from the image list and must equal the stored one;
    the g10 chain certificate file must have the recorded SHA-256; g10_contain_exact.py NODE CHAIN L_min must exit 0
    with pathA = pathB = True, and check_chain.py CHAIN U_hi must exit 0 with ok, nfail = 0 (target U_hi = upper end
    of U's isolating interval, pinned via e1_exact.json; L_min <= 466001/100000 = Kleddamag bound, EXTERN).
Claim (if exit 0): no packing of 17 unit squares in [0,L]^2 with L <= U_hi, scaled to side T, satisfies the tied
node claim.  Usage: check_tg10.py CERT.json NODE.json [--chains-root DIR]   (exit 0 PASS, 1 FAIL).
e3-burns-rim extension (v1.1): survivor piece trees may also split an untied class's angle chain (dim 't', integer
cut k0 < cut < k1 -> [k0, cut], [cut, k1]); x/y splits unchanged; every piece still needs contain + chain exit 0.
sb3-handover extension (check_tsb.py, format 'excluded_semiburns_tied/1'): a survivor may instead carry a SEMI-Burns
handover witness 'semi' for its re-derived untied node (all 17 squares kept, no g10_skip); it is verified by the
independent path B sbh_check.py (exact positions, mpmath.iv angles, pinned F2 reference and layer specs; L-pieces must
tile [L_min, T]).  SEMI-Burns (sb2-cert Theorem 2) then excludes every packing of the survivor with L in [L_min, T].
Claim (if exit 0): no packing with L_min <= L <= U_hi (< T) satisfies the tied node claim; L < L_min by Kleddamag."""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib, subprocess
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'vendor', 'b1'))
import check_geo2 as cg          # verify_tree + checker (n2 check_proof.py), no search code
T = F(4675530093604551, 10 ** 15); THI = F(20711, 50000); NFULL = 2486
L_KLED = F(466001, 100000)
U_HI = F(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
FMT = 'excluded_semiburns_tied/1'
sys.path.insert(0, HERE)
import sbh_check as SBC       # path B (independent of the producer sbh_core.py)
VEND = os.path.join(ROOT, 'vendor', 'c3')
CHAIN_CHECKER = os.path.join(VEND, 'g10check', 'check_chain.py')
CONTAIN_CHECKER = os.path.join(VEND, 'g10contain', 'g10_contain_exact.py')
E1_JSON = os.path.join(VEND, 'data', 'e1_exact.json')
E1_SHA = 'c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b'
PY = os.environ.get('TG10_CHECK_PY', sys.executable)


class Fail(Exception):
    pass


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(classes):
    # M4 (rv-semiburns, angepasst): gebundene Klassen tragen in tbnb nur die wirkungslose Marke signs = [1]
    # (make_tied_roots; tbnb/tied_lp/tbnb_certify lesen 'signs' nicht).  Jede andere Vorzeichenangabe wäre ein
    # Vorzeichenstück, das das gebundene Modell nicht als Obermenge abbildet -> ablehnen.
    for c in classes:
        if c.get('signs', [1]) != [1]:
            raise Fail('tied class with sign restriction %r' % (c.get('signs'),))
    return [dict(name=str(c.get('name', 'c')), n=int(c['n']), box=[str(F(str(v))) for v in c['box']],
                 k0=int(c['k0']), k1=int(c['k1'])) for c in classes]


def pin():
    raw = open(E1_JSON, 'rb').read()
    if sha(raw) != E1_SHA:
        raise Fail('e1_exact.json hash')
    d = json.loads(raw)
    lo, hi = (F(v) for v in d['U_isolating_interval'])
    P = [F(int(c)) for c in d['P_L_desc']]

    def ev(x):
        acc = F(0)
        for c in P:
            acc = acc * x + c
        return acc
    if not (hi == U_HI and lo < hi and ev(lo) * ev(hi) < 0 and L_KLED < lo and hi < T):
        raise Fail('U isolating interval')


def raw_images(c):
    x0, x1, y0, y1 = (F(str(v)) for v in c['box'])
    k0, k1 = int(c['k0']), int(c['k1'])
    if not (0 <= k0 < k1 <= NFULL and x0 <= x1 and y0 <= y1):
        raise Fail('bad class')
    a, b = F(k0, 6000), min(F(k1, 6000), THI)
    out = []
    for g in range(8):
        pts = []
        for (x, y) in ((x0, y0), (x1, y1)):
            for _ in range(g % 4):
                x, y = T - y, x
            if g >= 4:
                x, y = y, x
            pts.append((x, y))
        box = (min(pts[0][0], pts[1][0]), max(pts[0][0], pts[1][0]), min(pts[0][1], pts[1][1]), max(pts[0][1], pts[1][1]))
        out.append((box, (a, b) if g < 4 else (-b, -a)))
    return out


def inside(im, big):
    (b, iv), (B, IV) = im, big
    return B[0] <= b[0] and b[1] <= B[1] and B[2] <= b[2] and b[3] <= B[3] and IV[0] <= iv[0] and iv[1] <= IV[1]


def parse_images(lst, c):
    """certificate image list -> [(box, iv, signs)]; signs must describe iv (for the untied node)"""
    a, b = F(int(c['k0']), 6000), min(F(int(c['k1']), 6000), THI)
    out = []
    for box, iv, sg in lst:
        box = tuple(F(v) for v in box); iv = (F(iv[0]), F(iv[1])); sg = tuple(sorted(int(s) for s in sg))
        if not (box[0] <= box[1] and box[2] <= box[3] and iv[0] <= iv[1]):
            raise Fail('degenerate image')
        # the untied class (k0, k1, signs) must describe exactly this t-set: {+[a,b]}, {-[a,b]} or [-b,b] (k0 = 0)
        if sg == (1,):
            ok = iv == (a, b)
        elif sg == (-1,):
            ok = iv == (-b, -a)
        elif sg == (-1, 1):
            ok = iv == (-b, b) and a == 0
        else:
            ok = False
        if not ok:
            raise Fail('image t-interval / sign set mismatch')
        out.append((box, iv, sg))
    return out


def run(cmd):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=int(os.environ.get('TG10_TIMEOUT', '900')))
        return p.returncode, p.stdout
    except subprocess.TimeoutExpired:
        return -9, ''


def last_json(txt):
    for line in reversed(txt.strip().splitlines()):
        line = line.strip()
        if line.startswith('{'):
            try:
                return json.loads(line)
            except ValueError:
                pass
    return {}


def check(cert, node_classes, chains_root, workdir):
    st = dict(nogoods=0, proof_leaves=0, dfs_nodes=0, complete=0, survivors_listed=0, survivors_reached=0,
              chains=0, contain_calls=0)
    if cert.get('d1_leaf') != FMT:
        raise Fail('format')
    cn = canon(node_classes)
    if cert['classes'] != cn:
        raise Fail('certificate classes != replayed node')
    b = sha(json.dumps(cn, sort_keys=True, separators=(',', ':')).encode())
    if cert['binding_sha256'] != b:
        raise Fail('binding_sha256')
    if sum(c['n'] for c in cn) != 17:
        raise Fail('profile sum != 17')
    if F(cert['target']) != U_HI:
        raise Fail('target != U_hi')
    L_min = F(cert['L_min'])
    if not (0 < L_min <= L_KLED):
        raise Fail('L_min')
    pin()
    C = len(cn)
    keep = [int(v) for v in cert['keep']]
    if len(keep) != C or any(not (0 <= keep[k] <= cn[k]['n']) for k in range(C)):
        raise Fail('keep counts')
    kept = [k for k in range(C) if keep[k] > 0]
    imgs = {}
    for k in kept:
        imgs[k] = parse_images(cert['images'][str(k)], cn[k])
        raw = raw_images(cn[k])
        if not inside(raw[0], imgs[k][0][:2]):
            raise Fail('image 0 does not contain the identity image (class %d)' % k)
        for r in raw:
            if not any(inside(r, im[:2]) for im in imgs[k]):
                raise Fail('image list does not cover the D4 images (class %d)' % k)
    slots = [k for k in kept for _ in range(keep[k])]
    g10_skip = [int(k) for k in cert.get('g10_skip', [])]
    if any(k not in kept for k in g10_skip) or g10_skip != sorted(set(g10_skip)):
        raise Fail('g10_skip must be a sorted subset of the kept classes')
    n = len(slots)
    sa = int(cert['anchor_slot'])
    if not (0 <= sa < n and slots.index(slots[sa]) == sa):
        raise Fail('anchor must be the first slot of its class')
    # nogoods (exact refutations of product cells)
    ck = cg.checker()
    pair = set(); big = []
    for ng in cert['nogoods']:
        mem = [tuple(int(v) for v in m) for m in ng['members']]
        if [list(m) for m in mem] != sorted([list(m) for m in mem]):
            raise Fail('nogood members not sorted')
        for k, a in mem:
            if k not in imgs or not 0 <= a < len(imgs[k]):
                raise Fail('nogood member out of range')
        cell = {q: imgs[k][a][:2] for q, (k, a) in enumerate(mem)}
        st['proof_leaves'] += cg.verify_tree(ck, ng['tree'], cell)
        need = {}
        for m in mem:
            need[m] = need.get(m, 0) + 1
        if len(mem) == 2:
            pair.add((mem[0], mem[1])); pair.add((mem[1], mem[0]))
        else:
            big.append(need)
        st['nogoods'] += 1
    # survivors table
    surv = {}
    for sv in cert['survivors']:
        key = tuple(int(v) for v in sv['asg'])
        if len(key) != n or key in surv:
            raise Fail('survivor length / duplicate')
        surv[key] = sv
    st['survivors_listed'] = len(surv)
    reached = []
    asg = {}; counts = {}
    # sb3 core-first partial survivors: slots of the core classes are assigned first; at the first node where all of
    # them carry an image, a listed partial survivor (key = their images) with a valid SEMI-Burns witness for the
    # untied node of the core slots alone (>= 8 squares, sub-packing lemma) closes every completion.
    core = sorted(int(k) for k in cert.get('core_classes', []))
    if core and (core != sorted(set(core)) or any(k not in kept for k in core)):
        raise Fail('core_classes')
    S = [s for s in range(n) if slots[s] in core] if core else []
    if core and len(S) < 8:
        raise Fail('core needs >= 8 kept squares')
    ptab = {}
    for pv in cert.get('partial_survivors', []):
        key = tuple(int(v) for v in pv['key'])
        if not core or len(key) != len(S) or key in ptab:
            raise Fail('partial survivor key')
        ptab[key] = pv
    pdone = {}

    def partial_ok(key):
        if key not in pdone:
            pv = ptab[key]
            un = []
            for s_, a in zip(S, key):
                k_ = slots[s_]; c = cn[k_]
                if not 0 <= a < len(imgs[k_]):
                    raise Fail('partial key out of range')
                box, iv, sg = imgs[k_][a]
                un.append(dict(name='%s#%d' % (c['name'], a), n=1, box=[str(v) for v in box], k0=c['k0'], k1=c['k1'], signs=list(sg)))
            if json.dumps(pv['untied'], sort_keys=True) != json.dumps(un, sort_keys=True):
                raise Fail('partial survivor %s: stored untied node differs' % (key,))
            try:
                SBC.check(pv['semi'], un)
            except (SBC.Bad, KeyError, ValueError, TypeError) as e:
                raise Fail('partial survivor %s: SEMI-Burns witness refused: %s' % (key, e))
            pdone[key] = True; st['partial_verified'] = st.get('partial_verified', 0) + 1
        return True

    def contains_big(k, a):
        for need in big:
            if (k, a) in need and all(counts.get(m, 0) >= v for m, v in need.items()):
                return True
        return False

    def dfs(dom, sdone):
        st['dfs_nodes'] += 1
        free = [s for s in range(n) if s not in asg]
        freeS = [s for s in free if s in S]
        if S and not freeS and not sdone:
            key = tuple(asg[s] for s in S)
            if key in ptab and partial_ok(key):
                st['partial_reached'] = st.get('partial_reached', 0) + 1
                return
            sdone = True
        if not free:
            st['complete'] += 1
            key = tuple(asg[s] for s in range(n))
            if key not in surv:
                raise Fail('uncovered assignment %s' % (key,))
            reached.append(key)
            return
        s = min(free, key=lambda q: (len(dom[q]), q)); k = slots[s]
        for a in dom[s]:
            if any(slots[t] == k and ((t < s and bb > a) or (t > s and bb < a)) for t, bb in asg.items()):
                continue
            asg[s] = a; counts[(k, a)] = counts.get((k, a), 0) + 1
            dead = ((((k, a), (k, a)) in pair) and counts[(k, a)] >= 2) or contains_big(k, a)
            nd = {}
            if not dead:
                for t in free:
                    if t == s:
                        continue
                    nd[t] = [bb for bb in dom[t] if ((k, a), (slots[t], bb)) not in pair]
                    if not nd[t]:
                        dead = True; break
            if not dead:
                dfs(nd, sdone)
            counts[(k, a)] -= 1
            if not counts[(k, a)]:
                del counts[(k, a)]
            del asg[s]
    dom0 = {s: ([0] if s == sa else list(range(len(imgs[slots[s]])))) for s in range(n)}
    dfs(dom0, False)
    st['survivors_reached'] = len(reached)
    # g10 certificates of the reached survivors
    chain_ok = {}; contain_ok = {}
    os.makedirs(workdir, exist_ok=True)
    for j, key in enumerate(sorted(reached)):
        sv = surv[key]
        un = []
        for s, a in zip(slots, key):
            if s in g10_skip:
                continue            # square kept for the nogoods, left out of the chain (sub-packing lemma)
            c = cn[s]; box, iv, sg = imgs[s][a]
            un.append(dict(name='%s#%d' % (c['name'], a), n=1, box=[str(v) for v in box], k0=c['k0'], k1=c['k1'], signs=list(sg)))
        if json.dumps(sv['untied'], sort_keys=True) != json.dumps(un, sort_keys=True):
            raise Fail('survivor %s: stored untied node differs from the re-derived one' % (key,))
        if 'semi' in sv:
            if len(un) < 8 or g10_skip:
                raise Fail('semi survivor needs >= 8 kept squares and no g10_skip')   # sub-packing lemma for dropped squares
            try:
                SBC.check(sv['semi'], un)
            except (SBC.Bad, KeyError, ValueError, TypeError) as e:
                raise Fail('survivor %s: SEMI-Burns witness refused: %s' % (key, e))
            st['semi'] = st.get('semi', 0) + 1
            continue
        leaves = []

        def walk(tree, node):
            if 'split' in tree:
                jj, dim, cut = tree['split']; jj = int(jj)
                if not (0 <= jj < len(node)) or dim not in ('x', 'y', 't') or len(tree['kids']) != 2:
                    raise Fail('bad piece split')
                a = [dict(c, box=list(c['box'])) for c in node]; b = [dict(c, box=list(c['box'])) for c in node]
                if dim == 't':
                    # e3 extension: angle piece split of the untied class jj at chain index cut (integer,
                    # k0 < cut < k1): [k0, cut] and [cut, k1] cover [k0, k1]; sign set unchanged
                    if not (isinstance(cut, int) and not isinstance(cut, bool)):
                        raise Fail('t piece cut not an integer')
                    k0, k1 = int(node[jj]['k0']), int(node[jj]['k1'])
                    if not k0 < cut < k1:
                        raise Fail('t piece cut not interior')
                    a[jj]['k1'] = cut; b[jj]['k0'] = cut
                else:
                    cut = F(cut)
                    q = 0 if dim == 'x' else 2
                    lo, hi = F(node[jj]['box'][q]), F(node[jj]['box'][q + 1])
                    if not lo < cut < hi:
                        raise Fail('piece cut not interior')
                    a[jj]['box'][q + 1] = str(cut); b[jj]['box'][q] = str(cut)
                walk(tree['kids'][0], a); walk(tree['kids'][1], b)
            else:
                leaves.append((tree, node))
        walk(sv['tree'], un)
        st['pieces'] = st.get('pieces', 0) + len(leaves)
        for pi, (tree, node) in enumerate(leaves):
            if 'semi' in tree:                       # sb3: a piece closed by a SEMI-Burns witness (path B)
                if len(node) < 8 or g10_skip:
                    raise Fail('semi piece needs >= 8 kept squares and no g10_skip')
                try:
                    SBC.check(tree['semi'], node)
                except (SBC.Bad, KeyError, ValueError, TypeError) as e:
                    raise Fail('survivor %s piece %d: SEMI-Burns witness refused: %s' % (key, pi, e))
                st['semi_pieces'] = st.get('semi_pieces', 0) + 1
                continue
            rel = tree['chain']
            cpath = os.path.realpath(os.path.join(chains_root, rel))
            if not cpath.startswith(os.path.realpath(chains_root) + os.sep):
                raise Fail('chain path outside the certificate directory')
            craw = open(cpath, 'rb').read(); h = sha(craw)
            if h != tree['chain_sha256']:
                raise Fail('chain SHA-256 mismatch')
            cj = json.loads(craw)
            if cj.get('kind') != 'chain' or int(cj.get('n', -1)) != len(un) or cj.get('choices') or 'localised' in json.dumps(cj):
                raise Fail('chain kind/n/choices/localised')
            if F(cj['target']) < U_HI:
                raise Fail('chain target < U_hi')
            ntxt = json.dumps({'classes': node}, indent=1, sort_keys=True) + '\n'
            ckey = (sha(ntxt.encode()), h)
            if ckey not in contain_ok:       # identical (node, chain) pairs are checked once (same inputs)
                nf = os.path.join(workdir, 'surv_%d_%d.node.json' % (j, pi))
                open(nf, 'w').write(ntxt)
                rc1, so1 = run([PY, CONTAIN_CHECKER, nf, cpath, str(L_min)]); j1 = last_json(so1)
                st['contain_calls'] += 1
                contain_ok[ckey] = (rc1 == 0 and j1.get('pathA') is True and j1.get('pathB') is True, rc1)
            if not contain_ok[ckey][0]:
                raise Fail('survivor %s piece %d: containment FAIL (exit %d)' % (key, pi, contain_ok[ckey][1]))
            if h not in chain_ok:
                rc2, so2 = run([PY, CHAIN_CHECKER, cpath, str(U_HI)]); j2 = last_json(so2)
                chain_ok[h] = (rc2 == 0 and j2.get('ok') is True and j2.get('nfail') == 0 and 'localised' not in (j2.get('info') or {}))
                st['chains'] += 1
            if not chain_ok[h]:
                raise Fail('survivor %s piece %d: check_chain FAIL' % (key, pi))
    return st


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    cfile, nfile = args[0], args[1]
    root = os.path.dirname(os.path.abspath(cfile))
    if '--chains-root' in sys.argv:
        root = sys.argv[sys.argv.index('--chains-root') + 1]
    raw = open(cfile, 'rb').read()
    out = dict(cert=os.path.basename(cfile), cert_sha256=sha(raw))
    try:
        cert = json.loads(raw)
        node = json.load(open(nfile))
        st = check(cert, node['classes'], root, os.path.join(root, 'check_out', out['cert_sha256'][:16]))
        out.update(status='PASS', **st)
    except (Fail, SBC.Bad, cg.cp.Fail, AssertionError, KeyError, ValueError, TypeError, IndexError, ZeroDivisionError, OSError) as e:
        out.update(status='FAIL', error=repr(e)[:300])
    print(json.dumps(out), flush=True)
    sys.exit(0 if out['status'] == 'PASS' else 1)


if __name__ == '__main__':
    main()
