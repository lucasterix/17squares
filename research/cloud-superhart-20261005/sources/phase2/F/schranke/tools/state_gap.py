"""Lücke eines Runden-Zustands für die Rundensteuerung (F/schranke, 04.10.2026).

Gibt den Flach-Wert aus, falls die letzte Runde nach einer Auffrischung endete (M vor der letzten Auffrischung minus need,
näher am konvergierten Wert als das gemeldete M danach), sonst die gemeldete Lücke.  Nur Steuerung, keine Aussage.
usage: python3 tools/state_gap.py STATE.pkl
"""
import sys, pickle


def main():
    st = pickle.load(open(sys.argv[1], 'rb'))
    h = st['hist'][-1] if st.get('hist') else {}
    g = h.get('gap')
    r = h.get('refreshes') or []
    if r and h.get('M') is not None and g is not None:
        g = r[-1]['M_before'] - h['M'] + g
    print('%.6f' % (g if g is not None else 1.0))


if __name__ == '__main__':
    main()
