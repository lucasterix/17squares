"""Re-verify, in v2abs mode, only the leaves that failed in the full v2abs run, with a larger checker-side depth.
The leaf is located by replaying the pinned tree (same code path as check_window.main)."""
import sys, json, time, numpy as np
sys.argv = sys.argv[:1] + sys.argv[1:]
import check_window as cw
cw.V2ABS[0] = True
maxdepth = int(sys.argv[1]) if len(sys.argv) > 1 else 36
T = json.load(open('../runs/treeWIN.json'))
assert cw.sha256_file('../runs/treeWIN.json') == '5c8ad7ebba15e9cf17d92d9ef69ba80fb5cdc9113e483955c1d11b6a26c200dc'
dom = [(0.45, 0.65), cw.PHI_DOM, cw.C_DOM, cw.C_DOM]
B, certs, ns = cw.replay(T['tokens'], dom)
target = np.array([[0.64375, 0.65], [0.63754375, 0.662103125], [1.33828125, 1.3671875], [3.3328125, 3.3617187500000005]])
idx = [i for i in range(len(B)) if np.allclose(B[i], target, rtol=0, atol=1e-15)]
print('failed leaf index', idx, 'cert', certs[idx[0]][:6]); sys.stdout.flush()
t0 = time.process_time()
for md in (24, 30, maxdepth):
    ok, nsub = cw.verify_all(B[idx], [certs[i] for i in idx], maxdepth=md, group=1, cap=4_000_000)
    print(f'maxdepth {md}: ok={bool(ok.all())} depth_used={int(nsub.max())} cpu={time.process_time()-t0:.1f}s'); sys.stdout.flush()
    if ok.all(): break
print('RETRY ' + ('VERIFIED' if ok.all() else 'FAILED')); sys.exit(0 if ok.all() else 1)
