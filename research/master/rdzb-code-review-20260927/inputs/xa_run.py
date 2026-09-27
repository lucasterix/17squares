"""xa_run.py -- resumable driver: runs xa_cert chunks for every job of a job file within a time budget.
Job file lines: WEIGHT a b theta OUT.jsonl [sub=NBxNU]   (paths relative to this directory).
With sub=NBxNU every chunk not yet completed is certified as NB*NB*NU sub-chunks (exact tiling of the chunk,
xa_cert.subchunks), each recorded separately (kind 'sub'), so that one run never has to finish a heavy chunk.
Usage: xa_run.py JOBS.txt BUDGET_SECONDS"""
import sys, os, json, time
from fractions import Fraction as Fr
import xa_cert
from xa_kernel import Band, load_weight

def rec(res, wsha, a, b, th, U1, U2, geo, cid, t1, sub=None, nsub=None):
    u1, u2, zx, zy, r = geo
    res.update({'kind': 'chunk' if sub is None else 'sub', 'weight_sha256': wsha, 'a': str(a), 'b': str(b),
                'theta': str(th), 'U1': str(U1), 'U2': str(U2), 'id': list(cid), 'u1': str(u1), 'u2': str(u2),
                'zx': str(zx), 'zy': str(zy), 'r': str(r), 'sec': round(time.time() - t1, 2)})
    if sub is not None:
        res['sub'] = list(sub); res['nsub'] = list(nsub)
    return res

def main():
    jf, budget = sys.argv[1], float(sys.argv[2])
    t0 = time.time()
    cacheB = {}
    for line in open(jf):
        line = line.split('#')[0].strip()
        if not line: continue
        parts = line.split()
        wfn, a, b, th, ofn = parts[:5]
        nsub = None
        if len(parts) > 5 and parts[5].startswith('sub='):
            nb, nu2 = parts[5][4:].split('x'); nsub = (int(nb), int(nu2))
        a, b, th = Fr(a), Fr(b), Fr(th)
        if wfn not in cacheB:
            X, wsha = load_weight(wfn); cacheB[wfn] = (Band(X), wsha)
        B, wsha = cacheB[wfn]
        U1, U2, ch = xa_cert.chunks(a, b)
        done = set(); subdone = set()
        if os.path.exists(ofn):
            for l2 in open(ofn):
                J = json.loads(l2)
                if J['a'] == str(a) and J['b'] == str(b) and J['theta'] == str(th) and J['weight_sha256'] == wsha:
                    if J['kind'] == 'chunk': done.add(tuple(J['id']))
                    elif nsub is not None and tuple(J['nsub']) == nsub: subdone.add((tuple(J['id']), tuple(J['sub'])))
        with open(ofn, 'a') as fo:
            for (u1, u2, zx, zy, r, cid) in ch:
                if cid in done: continue
                if nsub is None:
                    if time.time() - t0 > budget:
                        print(f'budget reached in [{a},{b}] {th}', flush=True); return
                    t1 = time.time()
                    res = xa_cert.certify_chunk(B, th, u1, u2, zx, zy, r)
                    fo.write(json.dumps(rec(res, wsha, a, b, th, U1, U2, (u1, u2, zx, zy, r), cid, t1)) + '\n'); fo.flush()
                    if res['status'] != 'PASS': print('CHUNK FAIL', wfn, a, b, th, cid, res['fails'], flush=True)
                    continue
                for (v1, v2, sx, sy, rr, sid) in xa_cert.subchunks(u1, u2, zx, zy, r, *nsub):
                    if (cid, sid) in subdone: continue
                    if time.time() - t0 > budget:
                        print(f'budget reached in [{a},{b}] {th} (sub-chunks)', flush=True); return
                    t1 = time.time()
                    ck = ofn + '.ckpt_' + '_'.join(map(str, cid + sid))
                    res = xa_cert.certify_chunk_ckpt(B, th, v1, v2, sx, sy, rr, ck, budget - (time.time() - t0))
                    if res is None:
                        print(f'budget reached inside sub-chunk {cid} {sid} (checkpoint {ck})', flush=True); return
                    fo.write(json.dumps(rec(res, wsha, a, b, th, U1, U2, (v1, v2, sx, sy, rr), cid, t1, sid, nsub)) + '\n'); fo.flush()
                    if res['status'] != 'PASS': print('SUBCHUNK FAIL', wfn, a, b, th, cid, sid, res['fails'], flush=True)
        print(f'job done: {wfn} [{a},{b}] {th} ({time.time()-t0:.0f}s elapsed)', flush=True)
    print('ALL JOBS COMPLETE', flush=True)

if __name__ == '__main__':
    main()
