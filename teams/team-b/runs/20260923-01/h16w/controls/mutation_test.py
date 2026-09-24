"""Mutation tests of the exact H16W certificate verifier (Team B worker h16w, run 20260923-01).

Each mutation of a genuine certificate must make h16w_certificate.verify raise CertificateError
(or the setup refuse the parameters).  Mutations: larger w1 in the header; L > V; a G witness made
incompatible; a G witness point moved to a label far away; a chord segment endpoint moved outside
its object; an E witness whose Lemma-E choice is changed; an E rectangle chain broken; a split
code changed; a leaf removed; an O witness on a far cell.
usage (repository root):
  python teams/team-b/runs/20260923-01/h16w/controls/mutation_test.py <cert.json[.gz]>
expected last line: MUTATION TEST PASS
"""
import copy
import gzip
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import h16w_certificate as C


def load(path):
    if path.endswith('.gz'):
        with gzip.open(path, 'rt', encoding='utf-8') as fh:
            return json.load(fh)
    return json.load(open(path, encoding='utf-8'))


def run(d):
    fd, p = tempfile.mkstemp(suffix='.json')
    os.close(fd)
    try:
        with open(p, 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(d, fh)
        C.verify(p, quiet=True)
        return 'ACCEPTED'
    except C.CertificateError as e:
        return 'rejected: ' + str(e)[:70]
    finally:
        os.remove(p)


def first(d, typ, pred=lambda w: True):
    for i, w in enumerate(d['witnesses']):
        if w[0] == typ and pred(w):
            return i
    return None


def main(argv):
    base = load(argv[1])
    muts = []
    m = copy.deepcopy(base)
    m['w1'] = [5479, 5000]
    muts.append(('header w1 -> 5479/5000', m))
    m = copy.deepcopy(base)
    m['L'] = [4708, 1000]
    muts.append(('header L -> 4.708 > V', m))
    i = first(base, 'G', lambda w: w[2] != w[7])
    if i is not None:
        m = copy.deepcopy(base)
        w = m['witnesses'][i]
        # make the first-coordinate order wrong: swap the two first-offset indices' order
        w[4], w[9] = (w[9], w[4]) if w[4] != w[9] else (w[4], (w[9] + 1) % base['NS'])
        muts.append(('G witness with reversed offset order', m))
        m = copy.deepcopy(base)
        w = m['witnesses'][i]
        w[2] = (w[2] + 2) % 4
        muts.append(('G witness point moved to a far label', m))
    i = first(base, 'V2', lambda w: w[4][0] == 'len')
    if i is not None:
        m = copy.deepcopy(base)
        seg = m['witnesses'][i][4][1][0]
        seg[2] = seg[2] + 0.3
        muts.append(('V2 segment endpoint moved outside its object', m))
    if 'H1' in base:
        # rev-4 resume: raise w1 by 1/100 relative to the certificate's own w1 (a STRONGER claim;
        # the earlier fixed value 1040/1000 would be weaker than a 1042/1000 certificate) and
        # adjust h1 to a valid value for the raised width
        from fractions import Fraction as Fr
        w1n = Fr(base['w1'][0], base['w1'][1]) + Fr(1, 100)
        h = Fr(base['H1'][0], base['H1'][1])
        while (1 - h * h + 2 * h) / (1 + h * h) < w1n:
            h += Fr(1, 10 ** 6)
        m = copy.deepcopy(base)
        m['w1'] = [w1n.numerator, w1n.denominator]
        m['H1'] = [h.numerator, h.denominator]
        muts.append(('header w1 -> w1 + 1/100 (h1 adjusted)', m))
    i = first(base, 'E')
    if i is not None:
        m = copy.deepcopy(base)
        ch = m['witnesses'][i][3]
        ch[0] = [ch[0][2], (ch[0][3] + 2) % 4, ch[0][0], (ch[0][1] + 1) % 4]
        muts.append(('E witness with a changed Lemma-E corner pair', m))
    i = first(base, 'E', lambda w: len(w[2]) >= 2)
    if i is not None:
        if True:
            m = copy.deepcopy(base)
            rects = m['witnesses'][i][2]
            r = rects[1]
            if r[0] == 'C':
                r[10] = (r[10] + 2) % 4
            else:
                r[6] = (r[6] + 2) % 4
            muts.append(('E rectangle chain broken (label/chord index changed)', m))
    m = copy.deepcopy(base)
    codes = m['codes']
    j = next(k for k, ch in enumerate(codes) if ch in 'abcd' and k > 10)
    m['codes'] = codes[:j] + ('b' if codes[j] != 'b' else 'a') + codes[j + 1:]
    muts.append(('one split dimension changed', m))
    m = copy.deepcopy(base)
    k = m['codes'].index('l')
    m['codes'] = m['codes'][:k] + m['codes'][k + 1:]
    muts.append(('one leaf removed', m))
    i = first(base, 'O')
    if i is not None:
        m = copy.deepcopy(base)
        # replace the first non-O witness by an O witness (its cell has |p - c| >= 1 somewhere)
        j = first(base, 'G')
        m['witnesses'][j] = ['O']
        muts.append(('O witness on a cell where D and Z may be apart', m))
    bad = 0
    for name, m in muts:
        r = run(m)
        ok = r.startswith('rejected')
        bad += not ok
        print('  %-52s %s' % (name, r))
    if bad:
        raise SystemExit('MUTATION TEST FAILED: %d mutation(s) accepted' % bad)
    print('MUTATION TEST PASS (%d mutations, all rejected)' % len(muts))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
