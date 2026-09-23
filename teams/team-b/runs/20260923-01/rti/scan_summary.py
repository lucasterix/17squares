"""scan_summary.py -- compact table of the scan42 records (worker rti).  Reads logs/scan42_*.json
(written by scan42.py, exact values printed as floats) and prints, per base and signed motion, the
exact one-sided derivatives d/dtau of (vert, horiz, band, above) along (motion, dL = -1) at h = 1,
the values minus requirement at tau = 1e-5, and the 7-cluster admissibility at tau = 1e-5.
    python teams/team-b/runs/20260923-01/rti/scan_summary.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    for base in ('E1p', 'E1', 'E1pp'):
        p = os.path.join(HERE, 'logs', f'scan42_{base}.json')
        if not os.path.exists(p):
            continue
        d = json.load(open(p))
        b = d['_base']
        print(f'== base {base}: capacities at tau = 0 (L = U, h = 1): ' +
              ', '.join(f'{k} {v:.6f}' for k, v in b.items()))
        print(f'{"motion":8s} {"d vert":>9s} {"d horiz":>9s} {"d band":>9s} {"d above":>9s} '
              f'{"min(val-req)@1e-5":>18s} {"binding":>8s} adm7')
        n_caps = n_adm = n_ok = 0
        for k, r in d.items():
            if k.startswith('_'):
                continue
            dv = r['deriv']
            vm = r['value_minus_req']
            w = min(vm, key=lambda z: vm[z])
            print(f'{k:8s} {dv["vert"]:9.4f} {dv["horiz"]:9.4f} {dv["band"]:9.4f} {dv["above"]:9.4f} '
                  f'{vm[w]:18.3e} {w:>8s} {r["adm7"]}')
            n_caps += r['caps_ok']
            n_adm += r['adm7']
            n_ok += r['ok']
        print(f'   {base}: {len(d) - 1} motions; all capacities >= req at 1e-5: {n_caps}; '
              f'7-cluster admissible: {n_adm}; both: {n_ok}')


if __name__ == '__main__':
    main()
