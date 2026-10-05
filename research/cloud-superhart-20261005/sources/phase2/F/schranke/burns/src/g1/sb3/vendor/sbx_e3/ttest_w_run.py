import os, json, sys
os.environ.update(LP_SOLVER='simplex', CHECK_SAFETY='1e-5', NODE_MAXIT='3', TB_WIDTHS='1/1500,1/6000', COARSE_FAR='100')
import tbnb
tbnb.init_worker('ttest_w')
root = json.load(open('ttest_w/root.json'))
task = dict(node=dict(id='r.5', classes=root['cases'][5]), libs=[], warm=None, res_pos=0.05, res_deg=2.0)
r = tbnb.evaluate(task)
print({k: v for k, v in r.items() if k != 'split'}, r.get('split'))
