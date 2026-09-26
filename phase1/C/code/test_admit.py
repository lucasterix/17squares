import numpy as np, json, time
from admit import admit, compare_U, recheck_cert, U_LO
n = 17
for f in ('n17_seed1001.npy', 'n17_seed1004.npy'):
    X = np.load('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/calib/' + f)
    t0 = time.time()
    L, cert = admit(X, n)
    print(f, 'admitted eta', cert.get('eta'), 'L_exact-U_LO = %.3e' % float(L - U_LO) if L is not None else cert, compare_U(L), 'recheck', recheck_cert(cert, n)[0] if L is not None else None, '%.1fs' % (time.time() - t0))
# negative control: shrink positions by 1e-6 (creates overlaps) -> must NOT pass at tiny eta
X = np.load('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/calib/n17_seed1001.npy')
Y = X.copy(); Y[:2*n] *= (1 - 1e-4)
L, cert = admit(Y, n, etas=(1e-10, 1e-9, 1e-8, 1e-7, 1e-6))
print('neg control (compressed by 1e-4, etas<=1e-6):', 'admitted' if L is not None else 'rejected', cert.get('bad', '')[:5] if L is None else '')
