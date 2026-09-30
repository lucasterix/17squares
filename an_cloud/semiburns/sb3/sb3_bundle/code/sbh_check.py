"""sbh_check.py -- sb3-handover PATH B: INDEPENDENT exact checker of SEMI-Burns handover witnesses for UNTIED nodes.

Separate code from the producer sbh_core.py (no import of it): own D4 maps (integer matrices + translation), own
placement, positions in exact Fractions via the explicit half-planes of the chart rows, angles in mpmath.iv (200 bits)
with the reference angles from the HALF-ANGLE formula theta^R = 2 atan2(s, 1+c) and node angles atan2(2t, 1-t^2)
(producer: atan2(s, c) and 2 atan(t) in arb).
Checks (all must hold, else exit 1):
  * reference F2 file and the five layer spec files have the pinned SHA-256; layer 'EF' is re-derived (E and F equal
    except I_beta, adjacent); target L* of every spec = 4675540093604551/10^15 > T;
  * node: 17 classes (8..16 only for sub-packings: witness field nsq; the caller owns the sub-packing reduction), n = 1, boxes rational with 0 <= x0 <= x1 <= T, 0 <= y0 <= y1 <= T, 0 <= k0 < k1 <= 2486,
    sign sets in {[1], [-1], [-1,1]}; binding_sha256 = sha256 of the canonical class list;
  * L-pieces: exact rationals, sorted, contiguous, first = L_min = 466001/100000, last = T;
  * per piece: g in 0..7, tau in [0,1], layer in {A,B,C,E,F,EF}, pi injective pocket -> 0..16; for every pocket label
    q the rows hold at all 8 corners (x0|x1, y0|y1, La|Lb) of z' = xi L/T + tau (T - L); frame angles inside
    theta^R + [-ra, ra] + m pi/2; block: b_q - a_q' <= 2 ra (q != q'), b_q <= beta1 + ra, a_q >= beta0 - ra.
usage: sbh_check.py WITNESS.json [NODE.json]   (exit 0 PASS, 1 FAIL).  The witness may embed the node ('classes')."""
if not __debug__:
    raise SystemExit('run without -O')
import os, sys, json, hashlib
from fractions import Fraction as Fr
from mpmath import iv

iv.prec = 200
_HERE = os.path.dirname(os.path.abspath(__file__)); _ROOT = os.path.dirname(_HERE)
SIDE = Fr(4675530093604551, 10 ** 15); KLED = Fr(466001, 100000); TOPT = Fr(20711, 50000); KMAX = 2486
TARGET = Fr(4675540093604551, 10 ** 15)
PINS = {'ref': ('burns_F2_exact.json', 'c84301ab5af66bffc84bba9cb0a9e2ba2c71120343cf3b77fbf8d5dd0f2bb0bc'),
        'A': ('spec_v3.json', '7c68d5f00ef19c880d0e5981a0aefdfd6476474e1ef5358a5740200e0796cade'),
        'B': ('spec_v5.json', '59ae1ab9b3bfbfc02bbb02df59870ab7d9fae4503fa0c94938799583150a66e7'),
        'C': ('spec_v6.json', 'f4a986d79d39f4aadb17439ec023e649a22e7c77d66b56b67aad90240f3c3c58'),
        'E': ('spec_v8.json', 'b03fc435d56ccdb20649a51ee2e81a20b2479d2a3371535a2b65a3f84a059247'),
        'F': ('spec_v9.json', '194dbac637ed687a60882de4a5c943bc0178eb514b9e5146ea643d73d990b95b')}
LABELS_BLOCK = [14, 11, 10, 4]; LABELS_FRAME = [3, 16, 13, 9]


class Bad(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise Bad(msg)


def _read_pinned(key):
    fn, h = PINS[key]
    raw = open(os.path.join(_ROOT, 'data', fn), 'rb').read()
    need(hashlib.sha256(raw).hexdigest() == h, 'pinned hash ' + fn)
    return json.loads(raw)


def setup():
    ref = _read_pinned('ref')['squares']
    need(len(ref) == 17, 'ref size')
    R = {}
    for q, s in enumerate(ref):
        c, sn = Fr(s['cos']), Fr(s['sin'])
        need(c * c + sn * sn == 1 and c > -1, 'ref unit vector')
        R[q] = (Fr(s['x']), Fr(s['y']), c, sn)
    lay = {}
    for X in 'ABCEF':
        sp = _read_pinned(X)
        need(Fr(sp['target']) == TARGET and TARGET > SIDE, 'target')
        lay[X] = {'rp': Fr(sp['rp']), 'ra': Fr(sp['ra']), 'b0': Fr(sp['beta_range'][0]), 'b1': Fr(sp['beta_range'][1]),
                  'sl': {14: tuple(map(Fr, sp['s14_range'])), 4: tuple(map(Fr, sp['s4_range'])),
                         16: tuple(map(Fr, sp['s16_range']))}}
    e, f = lay['E'], lay['F']
    need(e['rp'] == f['rp'] and e['ra'] == f['ra'] and e['sl'] == f['sl'] and f['b1'] == e['b0'], 'E/F merge')
    lay['EF'] = dict(e); lay['EF']['b0'] = f['b0']
    return R, lay


# D4 as affine maps xi -> M xi + c with c in {0, T}: g = r + 4 f (r quarter turns (x,y) -> (T-y, x), then swap if f)
def d4_affine(g):
    M = ((1, 0), (0, 1)); c = (Fr(0), Fr(0))
    for _ in range(g % 4):          # compose with (x,y) -> (T - y, x)
        M = ((-M[1][0], -M[1][1]), (M[0][0], M[0][1])); c = (SIDE - c[1], c[0])
    if g >= 4:
        M = (M[1], M[0]); c = (c[1], c[0])
    return M, c


def map_box(g, box):
    M, c = d4_affine(g)
    xs, ys = [], []
    for x in (box[0], box[1]):
        for y in (box[2], box[3]):
            xs.append(M[0][0] * x + M[0][1] * y + c[0]); ys.append(M[1][0] * x + M[1][1] * y + c[1])
    return min(xs), max(xs), min(ys), max(ys)


def ivq(z):
    return iv.mpf(z.numerator) / z.denominator


def angle_set(c):
    t = lambda k: TOPT if k >= KMAX else Fr(k, 6000)
    k0, k1 = int(c['k0']), int(c['k1']); sg = sorted(int(v) for v in c['signs'])
    ta, tb = t(k0), t(k1)                        # theta = 2 atan t = atan2(2t, 1 - t^2) for 0 <= t < 1
    A = iv.atan2(ivq(2 * ta), ivq(1 - ta * ta)); B = iv.atan2(ivq(2 * tb), ivq(1 - tb * tb))
    if sg == [1]:
        return A, B
    if sg == [-1]:
        return -B, -A
    need(sg == [-1, 1], 'signs')
    if k0 == 0:
        return -B, B
    if k1 >= KMAX:
        return A, iv.pi / 2 - A
    return -B, B


def certain_le(x, y):
    """x <= y for all points of the intervals"""
    d = y - x
    return bool(d.a >= 0)


def check_node(classes):
    need(isinstance(classes, list) and 8 <= len(classes) <= 17, '8..17 squares')
    out = []
    for c in classes:
        need(int(c.get('n', 1)) == 1, 'n = 1')
        b = [Fr(str(v)) for v in c['box']]
        need(len(b) == 4 and 0 <= b[0] <= b[1] <= SIDE and 0 <= b[2] <= b[3] <= SIDE, 'box')
        need(0 <= int(c['k0']) < int(c['k1']) <= KMAX, 'k range')
        out.append((tuple(b), angle_set(c)))
    return out


def canon(classes):
    return [dict(name=str(c.get('name', 'c')), n=int(c.get('n', 1)), box=[str(Fr(str(v))) for v in c['box']],
                 k0=int(c['k0']), k1=int(c['k1']), signs=sorted(int(v) for v in c['signs'])) for c in classes]


def halfplanes(q, ly, R, u, v):
    """list of (n, lo, hi): lo <= n . (z - z_q^R) <= hi"""
    rp = ly['rp']
    ex, ey = (Fr(1), Fr(0)), (Fr(0), Fr(1))
    if q == 14:
        a, b = ly['sl'][14]; return [(u, a - rp, b + rp), (v, -rp, rp)]
    if q == 4:
        a, b = ly['sl'][4]; return [(v, a - rp, b + rp), (u, -rp, rp)]
    if q == 16:
        a, b = ly['sl'][16]; return [(ex, a - rp, b + rp), (ey, -rp, rp)]
    return [(ex, -rp, rp), (ey, -rp, rp)]


def check_piece(p, sq, R, lay):
    X = p['layer']; need(X in lay, 'layer'); ly = lay[X]
    g = int(p['g']); need(0 <= g <= 7, 'g')
    tau = Fr(p['tau']); need(0 <= tau <= 1, 'tau')
    La, Lb = Fr(p['L'][0]), Fr(p['L'][1]); need(KLED <= La < Lb <= SIDE, 'L piece')
    pi = {int(k): int(v) for k, v in p['pi'].items()}
    need(sorted(pi) == sorted(LABELS_BLOCK + LABELS_FRAME), 'pi domain')
    need(len(set(pi.values())) == 8 and all(0 <= j < 17 for j in pi.values()), 'pi injective')
    u = (R[14][2], R[14][3]); v = (-R[14][3], R[14][2])
    ra = ivq(ly['ra']); dev = {}
    for q, j in pi.items():
        box, (lo, hi) = sq[j]
        bx = map_box(g, box)
        if g >= 4:
            lo, hi = -hi, -lo
        hp = halfplanes(q, ly, R, u, v)
        for x in (bx[0], bx[1]):
            for y in (bx[2], bx[3]):
                for L in (La, Lb):
                    zx = x * L / SIDE + tau * (SIDE - L) - R[q][0]; zy = y * L / SIDE + tau * (SIDE - L) - R[q][1]
                    for (n, a, b) in hp:
                        val = n[0] * zx + n[1] * zy
                        need(a <= val <= b, 'row q=%d' % q)
        thr = 2 * iv.atan2(ivq(R[q][3]), ivq(1 + R[q][2]))          # half-angle formula, 1 + c > 0
        k = int(round(float(((lo + hi) / 2 - thr).mid) / float((iv.pi / 2).mid)))      # representative only
        a_, b_ = lo - thr - k * iv.pi / 2, hi - thr - k * iv.pi / 2
        if q in LABELS_FRAME:
            need(certain_le(-ra, a_) and certain_le(b_, ra), 'frame angle q=%d' % q)
        else:
            dev[q] = (a_, b_)
    b0, b1 = ivq(ly['b0']), ivq(ly['b1'])
    for q in LABELS_BLOCK:
        a_, b_ = dev[q]
        need(certain_le(b_, b1 + ra) and certain_le(b0 - ra, a_), 'beta range q=%d' % q)
        for q2 in LABELS_BLOCK:
            if q2 != q:
                need(certain_le(b_ - dev[q2][0], 2 * ra), 'block spread %d,%d' % (q, q2))
    return (La, Lb)


def check(wit, classes=None):
    R, lay = setup()
    if classes is None:
        classes = wit['classes']
    need(wit.get('format') == 'sb3-semiburns-untied/1', 'format')
    need(hashlib.sha256(json.dumps(canon(classes), sort_keys=True, separators=(',', ':')).encode()).hexdigest()
         == wit.get('binding_sha256'), 'binding')
    if 'classes' in wit:
        need(canon(wit['classes']) == canon(classes), 'embedded classes differ')
    sq = check_node(classes)
    need(int(wit.get('nsq', -1)) == len(classes), 'nsq')
    ivs = sorted(check_piece(p, sq, R, lay) for p in wit['pieces'])
    need(len(ivs) >= 1 and ivs[0][0] == KLED and ivs[-1][1] == SIDE, 'L cover ends')
    for (a, b), (c, d) in zip(ivs, ivs[1:]):
        need(b == c, 'L cover gap/overlap')
    return len(ivs)


def main():
    wit = json.load(open(sys.argv[1]))
    classes = None
    if len(sys.argv) > 2:
        nd = json.load(open(sys.argv[2])); classes = nd['classes'] if isinstance(nd, dict) else nd
    try:
        n = check(wit, classes)
    except (Bad, KeyError, ValueError, TypeError, ZeroDivisionError) as e:
        print(json.dumps(dict(verdict='FAIL', reason=str(e)[:200]))); sys.exit(1)
    print(json.dumps(dict(verdict='PASS', pieces=n))); sys.exit(0)


if __name__ == '__main__':
    main()
