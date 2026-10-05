import json, os, time, random, hashlib
from fractions import Fraction as F
import exact_box as xb
from verify_untied import untied_data
from verify_maxtilt_cert import check_interval, LNAT
cert = json.load(open(os.environ.get('CERT', 'u12_BLBR_2323_ucert.json')))
base = json.load(open(os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')))
data, mdata, M = untied_data(base, cert['site_weights'], cert['rule_weights'])
T = F(cert['target']); A = LNAT / T
ents = cert['entries']
rng = random.Random(int(os.environ.get('SEED', '1')))
boxes = [['4/5', str(T - F(4, 5)), '4/5', str(T - F(4, 5))], ['0', '4/5', '0', '4/5'], [str(T - F(4, 5)), str(T), '4/5', str(T - F(4, 5))]]
t_o = t_f = 0; n = 0; mism = 0
for trial in range(int(os.environ.get('N', '60'))):
    a, b, t, B = (F(v) for v in ents[rng.randrange(len(ents))])
    H = check_interval(a, b, t, B, A, cert['r_denominator'])
    if trial % 3 == 0:
        bx = boxes[rng.randrange(3)]
    else:
        x0 = F(rng.randrange(0, 4000), 1000); y0 = F(rng.randrange(0, 4000), 1000); w = F(rng.randrange(20, 900), 1000)
        bx = [str(x0), str(min(x0 + w, T)), str(y0), str(min(y0 + w, T))]
    X0, X1, Y0, Y1 = (F(v) for v in bx)
    for dat, bb in ((data, (A * X0, A * X1, A * Y0, A * Y1)), (mdata, (LNAT - A * X1, LNAT - A * X0, A * Y0, A * Y1))):
        t1 = time.time(); m1 = xb.min_units_original(dat, t, B, H, bb); t2 = time.time(); m2 = xb.min_units_fast(dat, t, B, H, bb); t3 = time.time()
        t_o += t2 - t1; t_f += t3 - t2; n += 1
        if m1 != m2:
            mism += 1; print('MISMATCH', trial, bx, m1, m2, flush=True)
print('cases', n, 'mismatches', mism, 'orig %.2fs fast %.2fs speedup %.1fx' % (t_o, t_f, t_o / max(t_f, 1e-9)))
