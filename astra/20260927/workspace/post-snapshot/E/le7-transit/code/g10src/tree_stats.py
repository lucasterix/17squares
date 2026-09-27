"""split statistics of window-tree certificates (which squares / pairs are split; depth; leaves)."""
import sys
import json
import collections


def walk(c, st, depth=0):
    st['chains'] += 1
    st['maxdepth'] = max(st['maxdepth'], depth)
    fin = c.get('final')
    if fin is None:
        st['closed_in_tightening'] += 1
        return
    if 'split' in fin:
        st['angle_split'][fin['split']] += 1
        for k in fin['kids']:
            walk(k, st, depth + 1)
    elif 'split_pair' in fin:
        st['pair_split'][tuple(fin['split_pair'])] += 1
        for k in fin['kids']:
            walk(k, st, depth + 1)
    elif 'localised' in fin:
        st['localised'] += 1
    else:
        st['node_cert_leaf'] += 1


if __name__ == '__main__':
    for fn in sys.argv[1:]:
        c = json.load(open(fn))
        st = {'chains': 0, 'maxdepth': 0, 'angle_split': collections.Counter(), 'pair_split': collections.Counter(),
              'closed_in_tightening': 0, 'localised': 0, 'node_cert_leaf': 0}
        walk(c, st)
        st['angle_split'] = dict(sorted(st['angle_split'].items()))
        st['pair_split'] = {'%d-%d' % k: v for k, v in sorted(st['pair_split'].items())}
        print(fn.split('/')[-1], json.dumps(st))
