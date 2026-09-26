// Independent exact checker for G3 certificates (node.js, BigInt rationals; no shared code with make_cert_g3.py).
// Recomputes from the certificate alone:
//   (1) every vertex of every square lies in [0,L]^2 and L <= Lclaim;
//   (2) every pair has a separating axis among the 4 edge normals, axes built from vertex differences (SAT);
//   (3) the class condition, with cos(2 theta) computed as 2 cos^2(theta) - 1 (not as c^2 - s^2):
//       band: #{ i : C_i^2 <= r1^2 and C_i^2 >= r2^2 } >= k ; corner: for all i: C_i^2 < rt^2 or minX > delta or minY > delta
//       central: exists i with C_i^2 >= rt^2 and |centre - (L/2,L/2)|^2 <= rho2
//       frame/wall: #{ i : not(C_i^2 < rt^2 or gap > delta) } <= k-1   (gap = min over 4 walls / wall x=0)
// Usage: node check_cert_g3.mjs CERT.json [--expect-fail]   exit 0 iff all pass (or iff some fail with --expect-fail)
import fs from 'fs';

function gcd(a, b) { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) { [a, b] = [b, a % b]; } return a; }
class Q {
  constructor(n, d = 1n) { if (d === 0n) throw new Error('zero denominator'); if (d < 0n) { n = -n; d = -d; } const g = gcd(n, d) || 1n; this.n = n / g; this.d = d / g; }
  static parse(s) { const [a, b] = String(s).split('/'); return new Q(BigInt(a), b === undefined ? 1n : BigInt(b)); }
  add(o) { return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { return new Q(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { return new Q(this.n * o.n, this.d * o.d); }
  div(o) { return new Q(this.n * o.d, this.d * o.n); }
  cmp(o) { const l = this.n * o.d, r = o.n * this.d; return l < r ? -1 : (l > r ? 1 : 0); }
}
const ZERO = new Q(0n), ONE = new Q(1n), TWO = new Q(2n), HALF = new Q(1n, 2n), MHALF = new Q(-1n, 2n);
const args = process.argv.slice(2);
const expectFail = args.includes('--expect-fail');
const cert = JSON.parse(fs.readFileSync(args[0], 'utf8'));
const L = Q.parse(cert.L), LC = Q.parse(cert.Lclaim);
const sq = cert.squares.map(t => t.map(Q.parse));
const problems = [];
if (sq.length !== 17) problems.push('need 17 squares');
const polys = sq.map(([x, y, u]) => {
  const den = ONE.add(u.mul(u));
  const c = ONE.sub(u.mul(u)).div(den), s = TWO.mul(u).div(den);
  const C = TWO.mul(c).mul(c).sub(ONE);           // cos(2 theta)
  const V = [[HALF, HALF], [MHALF, HALF], [MHALF, MHALF], [HALF, MHALF]].map(([a, b]) => [x.add(a.mul(c)).sub(b.mul(s)), y.add(a.mul(s)).add(b.mul(c))]);
  let mnx = V[0][0], mxx = V[0][0], mny = V[0][1], mxy = V[0][1];
  for (const [vx, vy] of V) { if (vx.cmp(mnx) < 0) mnx = vx; if (vx.cmp(mxx) > 0) mxx = vx; if (vy.cmp(mny) < 0) mny = vy; if (vy.cmp(mxy) > 0) mxy = vy; }
  return { x, y, C2: C.mul(C), V, mnx, mxx, mny, mxy };
});
let cf = 0;
for (const P of polys) for (const [vx, vy] of P.V) if (vx.cmp(ZERO) < 0 || vx.cmp(L) > 0 || vy.cmp(ZERO) < 0 || vy.cmp(L) > 0) cf++;
if (cf) problems.push('containment violations ' + cf);
if (L.cmp(LC) > 0) problems.push('L > Lclaim');
function axesOf(P) { const out = []; for (let k = 0; k < 2; k++) { const [ax, ay] = P.V[k], [bx, by] = P.V[k + 1]; out.push([ay.sub(by), bx.sub(ax)]); } return out; }
function proj(P, [nx, ny]) { let lo = null, hi = null; for (const [vx, vy] of P.V) { const p = nx.mul(vx).add(ny.mul(vy)); if (lo === null || p.cmp(lo) < 0) lo = p; if (hi === null || p.cmp(hi) > 0) hi = p; } return [lo, hi]; }
let pairs = 0, sep = 0;
for (let i = 0; i < polys.length; i++) for (let j = i + 1; j < polys.length; j++) {
  pairs++;
  let ok = false;
  for (const a of [...axesOf(polys[i]), ...axesOf(polys[j])]) { const [l1, h1] = proj(polys[i], a), [l2, h2] = proj(polys[j], a); if (h1.cmp(l2) <= 0 || h2.cmp(l1) <= 0) { ok = true; break; } }
  if (ok) sep++;
}
if (sep !== pairs) problems.push('unseparated pairs ' + (pairs - sep));
const cls = cert.cls;
let info = '';
if (cls === 'band') {
  const r1 = Q.parse(cert.r1), r2 = Q.parse(cert.r2), k = Number(cert.k);
  const cnt = polys.filter(P => P.C2.cmp(r1.mul(r1)) <= 0 && P.C2.cmp(r2.mul(r2)) >= 0).length;
  info = 'band count ' + cnt; if (cnt < k) problems.push('band count ' + cnt + ' < ' + k);
} else if (cls === 'corner') {
  const rt = Q.parse(cert.rt), dl = Q.parse(cert.delta);
  const bad = polys.filter(P => !(P.C2.cmp(rt.mul(rt)) < 0 || P.mnx.cmp(dl) > 0 || P.mny.cmp(dl) > 0)).length;
  info = 'corner holders ' + bad; if (bad) problems.push('corner held by ' + bad);
} else if (cls === 'central') {
  const rt = Q.parse(cert.rt), rho2 = Q.parse(cert.rho2);
  const hit = polys.filter(P => { const dx = P.x.sub(L.mul(HALF)), dy = P.y.sub(L.mul(HALF)); return P.C2.cmp(rt.mul(rt)) >= 0 && dx.mul(dx).add(dy.mul(dy)).cmp(rho2) <= 0; }).length;
  info = 'central hits ' + hit; if (!hit) problems.push('no central near-axis square');
} else if (cls === 'afar') {
  const rt = Q.parse(cert.rt), dl = Q.parse(cert.delta);
  const hit = polys.filter(P => {
    let g = P.mnx; for (const v of [P.mny, L.sub(P.mxx), L.sub(P.mxy)]) if (v.cmp(g) < 0) g = v;
    return P.C2.cmp(rt.mul(rt)) >= 0 && g.cmp(dl) >= 0;
  }).length;
  info = 'afar squares ' + hit; if (!hit) problems.push('no near-axis square far from all walls');
} else if (cls === 'cpoint') {
  // centre point interior to Q_i  <=>  it is strictly inside all four edge half-planes (edge-vector test)
  const rt = Q.parse(cert.rt), cx = L.mul(HALF), cy = L.mul(HALF);
  const bad = polys.filter(P => {
    let inside = true;
    for (let k = 0; k < 4; k++) {
      const [ax, ay] = P.V[k], [bx, by] = P.V[(k + 1) % 4];
      const cr = bx.sub(ax).mul(cy.sub(ay)).sub(by.sub(ay).mul(cx.sub(ax)));   // cross product; CCW polygon
      if (cr.cmp(ZERO) <= 0) { inside = false; break; }
    }
    return inside && P.C2.cmp(rt.mul(rt)) < 0;
  }).length;
  info = 'steep squares containing centre ' + bad; if (bad) problems.push('centre inside a steep square: ' + bad);
} else if (cls === 'frame' || cls === 'wall') {
  const rt = Q.parse(cert.rt), dl = Q.parse(cert.delta), k = Number(cert.k);
  const near = polys.filter(P => {
    let g = P.mnx;
    if (cls === 'frame') for (const v of [P.mny, L.sub(P.mxx), L.sub(P.mxy)]) if (v.cmp(g) < 0) g = v;
    return !(P.C2.cmp(rt.mul(rt)) < 0 || g.cmp(dl) > 0);
  }).length;
  info = 'near count ' + near; if (near > k - 1) problems.push('near count ' + near + ' > ' + (k - 1));
} else problems.push('unknown class ' + cls);
if (cert.count_upper) {
  const r = Q.parse(cert.count_upper.r), mx = Number(cert.count_upper.max);
  const cu = polys.filter(P => P.C2.cmp(r.mul(r)) > 0).length;
  info += ' count_upper ' + cu;
  if (cu > mx) problems.push('count_upper ' + cu + ' > ' + mx);
}
const pass = problems.length === 0;
console.log(JSON.stringify({ file: args[0], cls, pairs, separated: sep, containment_violations: cf, L: Number(L.n) / Number(L.d), info, pass, problems }));
process.exit(pass !== expectFail ? 0 : 1);
