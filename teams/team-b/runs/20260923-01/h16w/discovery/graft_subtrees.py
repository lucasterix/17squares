"""Graft subtrees into the failed leaves of a partial covering tree (Team B worker h16w, run
20260923-01; DISCOVERY-side tool, like merge_subtrees.py: the result is re-verified from the root
by h16w_certificate.py / h16w_residual.py, which trust nothing produced here).

  python discovery/graft_subtrees.py paths PARTIAL.json.gz
      -> prints the SUBPATH of every failed leaf ('f'), one per line
  python discovery/graft_subtrees.py graft PARTIAL.json.gz OUT.json.gz SUB1.json.gz ...
      -> replaces each 'f' whose SUBPATH equals a subtree's 'subpath' by that subtree's codes
         and witnesses (pre-order positions preserved); other 'f' stay
"""
import gzip
import json
import sys


def load(p):
    op = gzip.open if p.endswith('.gz') else open
    with op(p, 'rt', encoding='utf-8') as fh:
        return json.load(fh)


def save(p, d):
    op = gzip.open if p.endswith('.gz') else open
    with op(p, 'wt', encoding='utf-8') as fh:
        fh.write(json.dumps(d))


def base_path(d):
    # tokens stripped: a SUBPATH read from a CRLF file carries a trailing '\r' (the generator's
    # parseInt ignores it, so the generated cell is the intended one)
    return tuple(t.strip() for t in d.get('subpath', '').split(',') if t.strip())


def walk(codes, base=()):
    """yield (position, code, path) in pre-order"""
    stack = [base]
    pos = 0
    while stack:
        path = stack.pop()
        ch = codes[pos]
        yield pos, ch, path
        pos += 1
        if ch in 'abcde':
            stack.append(path + (ch + '1',))
            stack.append(path + (ch + '0',))
    if pos != len(codes):
        raise SystemExit('trailing codes')


def main(argv):
    mode = argv[1]
    d = load(argv[2])
    base = base_path(d)
    if mode == 'paths':
        for pos, ch, path in walk(d['codes'], base):
            if ch == 'f':
                print(','.join(path))
        return
    out = argv[3]
    subs = {}
    for p in argv[4:]:
        s = load(p)
        for k in ('w1', 'L', 'NS', 'NL', 'HM', 'H1', 'NT', 'useE'):
            if s.get(k) != d.get(k):
                raise SystemExit('header mismatch %s in %s' % (k, p))
        subs[base_path(s)] = (p, s)
    codes, wits, used = [], [], []
    wi = 0
    for pos, ch, path in walk(d['codes'], base):
        if ch == 'f' and path in subs:
            p, s = subs[path]
            codes.append(s['codes'])
            wits.extend(s['witnesses'])
            used.append({'file': p, 'subpath': ','.join(path), 'n_fail': s['n_fail'], 'timeout': s['timeout']})
            continue
        codes.append(ch)
        if ch == 'l':
            wits.append(d['witnesses'][wi])
            wi += 1
    if wi != len(d['witnesses']):
        raise SystemExit('witness count mismatch')
    if len(used) != len(subs):
        raise SystemExit('some subtrees did not match a failed leaf')
    res = dict(d)
    res['codes'] = ''.join(codes)
    res['witnesses'] = wits
    res['n_fail'] = res['codes'].count('f')
    res['timeout'] = res['n_fail'] > 0
    res['grafted'] = used
    res['fails'] = []
    save(out, res)
    print(json.dumps({'out': out, 'grafted': len(used), 'leaves': len(wits), 'n_fail': res['n_fail']}))


if __name__ == '__main__':
    main(sys.argv)
