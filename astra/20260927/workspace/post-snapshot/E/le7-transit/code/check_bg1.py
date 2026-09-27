"""Run g10's INDEPENDENT checker (copied check2/check_chain.py: mpmath.iv + Fractions, no src/ code) on every B-g1
certificate, plus negative controls on a few of them.  Writes runs/check_bg1.json.
usage: check_bg1.py <n_negctl>"""
import sys, os, json, glob, subprocess, copy, time
from fractions import Fraction as Q
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
CHK = ME + '/code/g10check/check_chain.py'
NNC = int(sys.argv[1]) if len(sys.argv) > 1 else 3
os.makedirs(ME + '/certs/negctl', exist_ok=True)


def chk(fn, target=None):
    p = subprocess.run([PY, CHK, fn] + ([target] if target else []), capture_output=True, text=True)
    return p.returncode, (p.stdout.strip() + ' ' + p.stderr.strip())[-160:]


out = {'certs': {}, 'negctl': []}
t0 = time.time()
fns = sorted(glob.glob(ME + '/certs/bg1/*.json'))
for fn in fns:
    rc, msg = chk(fn)
    out['certs'][os.path.basename(fn)] = [rc, msg]
ok = sum(1 for v in out['certs'].values() if v[0] == 0)
print('checker: %d / %d accepted (exit 0)' % (ok, len(fns)))


def t_target(c):
    c['target'] = str(Q(c['target']) + Q(1, 100))


def t_enlarge(c):
    c['B0']['rx'] = [str(Q(v) * 3) for v in c['B0']['rx']]
    c['B0']['ry'] = [str(Q(v) * 3) for v in c['B0']['ry']]


def t_angle(c):
    c['B0']['elo'] = [str(Q(v) * 3) for v in c['B0']['elo']]
    c['B0']['ehi'] = [str(Q(v) * 3) for v in c['B0']['ehi']]
    c['B0']['w'] = [str(Q(v) * 3) for v in c['B0']['w']]


U_HI = Q(6516737830346070288263373431971037812025159, 1393796574908163946345982392040522594123776)
for fn in [f for f in fns if '_w1_50' in f][:NNC]:
    c0 = json.load(open(fn))
    for dt in (Q(1, 100), Q(1, 1000)):          # raised target passed on the command line (the checker ignores the cert field)
        rc, msg = chk(fn, str(U_HI + dt))
        out['negctl'].append(dict(cert=os.path.basename(fn), tamper='argv target U_hi+%s' % dt, exit=rc, rejected=(rc != 0), msg=msg))
        print('negctl', os.path.basename(fn), 'target+%s' % dt, 'exit', rc)
    for nm, fun in (('B0 centres x3', t_enlarge), ('B0 angles x3', t_angle)):
        c = copy.deepcopy(c0); fun(c)
        nf = ME + '/certs/negctl/' + os.path.basename(fn).replace('.json', '_%s.json' % nm.split()[0].replace('+', 'p').replace('/', '_'))
        json.dump(c, open(nf, 'w'))
        rc, msg = chk(nf)
        out['negctl'].append(dict(cert=os.path.basename(fn), tamper=nm, exit=rc, rejected=(rc != 0), msg=msg))
        print('negctl', os.path.basename(fn), nm, 'exit', rc)
out['summary'] = dict(n=len(fns), accepted=ok, negctl_total=len(out['negctl']),
                      negctl_rejected=sum(1 for e in out['negctl'] if e['rejected']), wall_s=time.time() - t0)
json.dump(out, open(ME + '/runs/check_bg1.json', 'w'), indent=1)
print(json.dumps(out['summary']))
sys.exit(0 if ok == len(fns) and out['summary']['negctl_rejected'] == out['summary']['negctl_total'] else 1)
