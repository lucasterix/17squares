# summarize.py -- collect key numbers from the run logs into out/summary.json (FLOAT unless stated)
import json, os, glob
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = os.path.join(HERE, 'out')


def runlog(path):
    recs, head, tail = [], None, []
    for l in open(path):
        l = l.strip()
        if l.startswith('{'):
            d = json.loads(l)
            if 'UB' in d:
                recs.append(d)
            else:
                tail.append(d)
        elif l.startswith('=='):
            head = l[:400] if head is None else head
        else:
            tail.append(l)
    if not recs:
        return None
    last = recs[-1]
    return dict(file=os.path.basename(path), iters=len(recs), UB_last=last['UB'], LB_last=last['LB'],
                UB_min=min(r['UB'] for r in recs), LB_max=max(r['LB'] for r in recs),
                gs17=last.get('gs'), ga17=last.get('ga'), Gs17=last.get('Gs'), Gl17=last.get('Gl'),
                converged=any(isinstance(t, str) and 'converged' in t for t in tail),
                extra=[t for t in tail if isinstance(t, dict)][-3:])


def main():
    out = {}
    for p in sorted(glob.glob(os.path.join(O, '*.log'))):
        if 'test' in p:
            continue
        r = runlog(p)
        if r:
            out[os.path.basename(p)[:-4]] = r
    json.dump(out, open(os.path.join(O, 'summary.json'), 'w'), indent=1)
    for k, v in out.items():
        print('%-28s it %3d UBmin %.5f LBmax %.5f conv %s' % (k, v['iters'], v['UB_min'], v['LB_max'], v['converged']))


if __name__ == '__main__':
    main()
