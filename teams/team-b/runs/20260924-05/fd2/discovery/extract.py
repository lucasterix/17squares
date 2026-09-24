"""extract.py -- copy one float configuration out of a campaign jsonl (DISCOVERY bookkeeping).
usage: python extract.py <campaign.jsonl> <idx> <best|hit> <out.json>
  best -> the record's best_config (L = V, radius r_best); hit -> hit_config_at_Lmin (radius 1/2 + 2e-6).
"""
import gzip
import json
import sys


def main(argv):
    src, idx, which, out = argv[1], int(argv[2]), argv[3], argv[4]
    for line in (gzip.open(src, 'rt', encoding='utf-8') if src.endswith('.gz') else open(src, encoding='utf-8')):
        d = json.loads(line)
        if d['idx'] != idx:
            continue
        cfg = d['best_config'] if which == 'best' else d['hit_config_at_Lmin']
        cfg = dict(cfg, source={'campaign': d['campaign'], 'family': d['family'], 'idx': idx, 'seed': d['seed'],
                                'which': which, 'm': d['m'], 'w': d['w']})
        with open(out, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(cfg, indent=1) + '\n')
        print('extracted %s idx %d (%s): r = %s, L = %s' % (d['family'], idx, which, cfg['r'], cfg['L']))
        return 0
    print('idx not found')
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
