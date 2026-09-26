"""Post-processing of protocol (ii) results (FLOAT): calibration over COMPLETE subtrees (pooled sum(pred)/sum(exact),
median, fraction within factor 3), and consistency of censored subtrees (pred >= exact lower bound?)."""
import os, sys, json, glob
import numpy as np
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = []
for f in sorted(glob.glob(os.path.join(BASE, 'results', 'sub', 'SUB_*.json'))):
    s = json.load(open(f)); S = s['subtrees']
    comp = [x for x in S if x['complete']]; cens = [x for x in S if not x['complete']]
    r = np.array([x['pred'] / x['exact'] for x in comp]); r100 = np.array([x['pred100'] / x['exact'] for x in comp])
    big = [x for x in comp if x['exact'] >= 1e4]
    rec = dict(name=s['name'], d=s['d'], n_sub=len(S), complete=len(comp), censored=len(cens),
               exact_min=min(x['exact'] for x in S), exact_max_complete=max((x['exact'] for x in comp), default=None),
               n_complete_ge_1e4=len(big),
               pooled_complete=float(sum(x['pred'] for x in comp) / sum(x['exact'] for x in comp)),
               pooled_complete_N100=float(sum(x['pred100'] for x in comp) / sum(x['exact'] for x in comp)),
               median=float(np.median(r)), q10=float(np.quantile(r, .1)), q90=float(np.quantile(r, .9)),
               frac_within3=float(np.mean((r >= 1 / 3) & (r <= 3))),
               frac_within3_N100=float(np.mean((r100 >= 1 / 3) & (r100 <= 3))),
               ratio_ge1e4=[round(x['pred'] / x['exact'], 3) for x in big],
               censored_detail=[dict(lb=x['exact'], pred=x['pred'], pred100=x['pred100']) for x in cens],
               censored_consistent=all(x['pred'] >= x['exact'] for x in cens),
               cpu_s=s['cpu_s'])
    rec['pass_factor3_complete'] = bool(1 / 3 <= rec['pooled_complete'] <= 3 and 1 / 3 <= rec['median'] <= 3
                                        and rec['censored_consistent'])
    out.append(rec)
    print(json.dumps(rec)[:600])
json.dump(out, open(os.path.join(BASE, 'results', 'calib23.json'), 'w'), indent=1)
