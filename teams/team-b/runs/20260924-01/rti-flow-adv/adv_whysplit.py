"""adv_whysplit.py -- diagnostics only: where does the first Split of a piece come from?
python adv_whysplit.py FAM MODE LO HI   (prints the code location of the sign change)"""
from fractions import Fraction as Fr
import sys
import traceback

import adv_flow as A
from adv_geo import Split


def main():
    fam, mode, lo, hi = sys.argv[1], sys.argv[2], Fr(sys.argv[3]), Fr(sys.argv[4])
    try:
        A.eval_piece(fam, mode, lo, hi, True)
        print('no split on the piece')
    except Split as e:
        print('split at tau =', float(lo + Fr(0)) + float(e.sigma))
        for fr in traceback.extract_tb(e.__traceback__)[-6:]:
            print(f'   {fr.name}:{fr.lineno}  {fr.line}')


if __name__ == '__main__':
    main()
