"""Assemble subtree outputs of discovery/cover_search_v2.js (SUBPATH option) into one certificate
(Team B worker h16w, run 20260923-01; DISCOVERY-side tool: it only concatenates codes and
witnesses; the result is verified from the root by h16w_certificate.py, which rebuilds every
cell exactly and trusts nothing produced here).

The subpaths of the inputs must form a complete binary prefix tree: every internal node splits
along one dimension and has both children present; the leaves are the inputs.  The merged code
string is the pre-order concatenation (split letter, lower child, upper child).
usage (from the h16w directory):
  python discovery/merge_subtrees.py OUT.json.gz IN1.json.gz IN2.json.gz ...
"""
import gzip
import json
import sys

HEAD = ('w1', 'L', 'NS', 'NL', 'HM', 'H1', 'NT', 'useE', 'zdisk_control')


def load(p):
    if p.endswith('.gz'):
        with gzip.open(p, 'rt', encoding='utf-8') as fh:
            return json.load(fh)
    with open(p, encoding='utf-8') as fh:
        return json.load(fh)


def main(argv):
    out, ins = argv[1], argv[2:]
    subs = {}
    head = None
    for p in ins:
        d = load(p)
        h = {k: d.get(k) for k in HEAD}
        if head is None:
            head = h
        elif h != head:
            raise SystemExit('header mismatch in ' + p)
        path = tuple(t for t in d.get('subpath', '').split(',') if t)
        if path in subs:
            raise SystemExit('duplicate subpath ' + str(path))
        subs[path] = (p, d)
    codes, wits, info = [], [], []

    def build(prefix):
        if prefix in subs:
            p, d = subs[prefix]
            codes.append(d['codes'])
            wits.extend(d['witnesses'])
            info.append({'file': p, 'subpath': ','.join(prefix), 'n_fail': d['n_fail'], 'timeout': d['timeout'],
                         'leaves': len(d['witnesses']), 'seconds': d.get('seconds')})
            return
        kids = {t for q in subs for t in [q[len(prefix)]] if len(q) > len(prefix) and q[:len(prefix)] == prefix}
        dims = {t[0] for t in kids}
        if len(dims) != 1 or kids != {dims.copy().pop() + '0', dims.copy().pop() + '1'}:
            raise SystemExit('incomplete or inconsistent prefix tree at ' + str(prefix) + ': ' + str(kids))
        dim = dims.pop()
        codes.append(dim)
        build(prefix + (dim + '0',))
        build(prefix + (dim + '1',))

    build(())
    used = {tuple(i['subpath'].split(',')) if i['subpath'] else () for i in info}
    if used != set(subs):
        raise SystemExit('unused inputs')
    res = dict(head)
    res.update({'note': 'merged by discovery/merge_subtrees.py from cover_search_v2.js subtrees; verify with h16w_certificate.py',
                'root': 'p in [1/2,L/2]^2 (cells with px > py discarded by symmetry), c in [1/2,L-1/2]^2, h in [-HM,HM]',
                'codes': ''.join(codes), 'witnesses': wits,
                'n_fail': sum(i['n_fail'] for i in info), 'timeout': any(i['timeout'] for i in info),
                'subtrees': info})
    data = json.dumps(res)
    if out.endswith('.gz'):
        with gzip.open(out, 'wt', encoding='utf-8') as fh:
            fh.write(data)
    else:
        with open(out, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(data)
    print(json.dumps({'out': out, 'subtrees': len(info), 'leaves': len(wits), 'n_fail': res['n_fail'],
                      'timeout': res['timeout']}))


if __name__ == '__main__':
    main(sys.argv)
