"""dump_producer.py -- runs the PRODUCER's wall_core.wall_pieces (the object under test) on given cases and
writes its pieces as exact rationals to JSON.  This is the only file of dtl-wall-adv that imports producer
code; the adversary's checker (adv_core.py, cmp_pieces.py) never imports it and only reads the JSON.
Run with python -B (no bytecode written into dtl-wall/).

Usage: python -B dump_producer.py cases.json out.json
cases.json: [{"C","S","L","cx","cy"}] (rationals as strings)
out.json:   [{"case": i, "pieces": [{"type", "poly": [[x,y],...] (RELATIVE to the centre)}]}]
"""
import sys, os, json
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, '..', 'dtl-wall'))
import wall_core as W  # noqa: E402  (object under test)


def main():
    cases = json.load(open(sys.argv[1], encoding='utf-8'))
    out = []
    for i, c in enumerate(cases):
        C, S, L, cx, cy = (F(c[k]) for k in ('C', 'S', 'L', 'cx', 'cy'))
        sq = W.Sq(cx, cy, C, S)
        walls = c.get('walls', 'near')
        pcs = W.wall_pieces(sq, L, prune=False, walls=walls)
        rec = []
        for (lab, P) in pcs:
            rec.append({'type': lab[0], 'poly': [[str(v[0] - cx), str(v[1] - cy)] for v in P]})
        out.append({'case': i, 'pieces': rec})
    with open(sys.argv[2], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f)


if __name__ == '__main__':
    main()
