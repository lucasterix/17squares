// Independent exact checker (node.js, BigInt rationals; no shared code with make_witness_cert2.py), general threshold:
// the certificate carries c0 = cos(2 alpha0) (rational, 0<c0<1); tilt > alpha0 <=> (c^2-s^2)^2 < c0^2.
// (Generalisation of check_witness.mjs, which is hard-wired to alpha0 = 30 deg, i.e. c0 = 1/2.)  Recomputes from the certificate alone:
//   (1) every vertex of every square lies in [0,L]^2;
//   (2) every pair of squares has a separating axis among the 4 edge normals (SAT, touching allowed),
//       which for convex polygons is equivalent to disjoint interiors;
//   (3) k = #{ i : 4 cos^2(theta_i) < 3 } (unsigned tilt > 30 deg, since |theta_i| < 90 deg is checked via |u|<1) <= 5;
//   (4) L > 4 and (L-4)^2 < 1/2, i.e. L < 4 + 1/sqrt(2).
// Different method for (2) than the generator: here projections are compared after clearing denominators with a
// common positive scale per axis, and the axis set is built from vertex differences (edge vectors), not from (c,s).
// Usage: node check_witness.mjs CERT.json [--expect-fail]
// Exit 0 iff all checks pass (or, with --expect-fail, iff some check fails).
import fs from 'fs';

function gcd(a, b) { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) { [a, b] = [b, a % b]; } return a; }
class Q {
  constructor(n, d = 1n) { if (d === 0n) throw new Error('zero denominator'); if (d < 0n) { n = -n; d = -d; } const g = gcd(n, d) || 1n; this.n = n / g; this.d = d / g; }
  static parse(s) { const [a, b] = s.split('/'); return new Q(BigInt(a), b === undefined ? 1n : BigInt(b)); }
  add(o) { return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { return new Q(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { return new Q(this.n * o.n, this.d * o.d); }
  div(o) { return new Q(this.n * o.d, this.d * o.n); }
  cmp(o) { const l = this.n * o.d, r = o.n * this.d; return l < r ? -1 : (l > r ? 1 : 0); }
  abs() { return new Q(this.n < 0n ? -this.n : this.n, this.d); }
}
const ZERO = new Q(0n), ONE = new Q(1n), HALF = new Q(1n, 2n);

const args = process.argv.slice(2);
const expectFail = args.includes('--expect-fail');
const cert = JSON.parse(fs.readFileSync(args[0], 'utf8'));
const L = Q.parse(cert.L);
const C0 = Q.parse(cert.c0);
if (!(C0.cmp(ZERO) > 0 && C0.cmp(ONE) < 0)) { console.log('c0 out of range'); process.exit(expectFail ? 0 : 1); }
const sq = cert.squares.map(t => t.map(Q.parse));
let problems = [];
if (sq.length !== 17) problems.push('need 17 squares, got ' + sq.length);

// vertices: centre + R(theta) * (+-1/2, +-1/2) with cos=(1-u^2)/(1+u^2), sin=2u/(1+u^2)
const polys = sq.map(([x, y, u]) => {
  const den = ONE.add(u.mul(u));
  const c = ONE.sub(u.mul(u)).div(den), s = new Q(2n).mul(u).div(den);
  const corners = [[HALF, HALF], [HALF.mul(new Q(-1n)), HALF], [HALF.mul(new Q(-1n)), HALF.mul(new Q(-1n))], [HALF, HALF.mul(new Q(-1n))]];
  return { u, c, s, V: corners.map(([a, b]) => [x.add(a.mul(c)).sub(b.mul(s)), y.add(a.mul(s)).add(b.mul(c))]) };
});

// (1) containment
let contFail = 0;
for (const P of polys) for (const [vx, vy] of P.V) {
  if (vx.cmp(ZERO) < 0 || vx.cmp(L) > 0 || vy.cmp(ZERO) < 0 || vy.cmp(L) > 0) contFail++;
}
if (contFail) problems.push('containment violations: ' + contFail);

// (2) SAT with axes = normals of the edge vectors (built from vertex differences)
function axesOf(P) {
  const out = [];
  for (let k = 0; k < 2; k++) {
    const [ax, ay] = P.V[k], [bx, by] = P.V[k + 1];
    const ex = bx.sub(ax), ey = by.sub(ay);
    out.push([ey.mul(new Q(-1n)), ex]); // normal of edge k
  }
  return out;
}
function proj(P, [nx, ny]) {
  let lo = null, hi = null;
  for (const [vx, vy] of P.V) {
    const p = nx.mul(vx).add(ny.mul(vy));
    if (lo === null || p.cmp(lo) < 0) lo = p;
    if (hi === null || p.cmp(hi) > 0) hi = p;
  }
  return [lo, hi];
}
let pairs = 0, sep = 0;
for (let i = 0; i < polys.length; i++) for (let j = i + 1; j < polys.length; j++) {
  pairs++;
  const axes = [...axesOf(polys[i]), ...axesOf(polys[j])];
  let ok = false;
  for (const a of axes) {
    const [l1, h1] = proj(polys[i], a), [l2, h2] = proj(polys[j], a);
    if (h1.cmp(l2) <= 0 || h2.cmp(l1) <= 0) { ok = true; break; }
  }
  if (ok) sep++; else problems.push('pair ' + i + ',' + j + ' not separated');
}

// (3) tilt classes; unit-square sanity: c^2 + s^2 == 1 and |u| < 1 (theta in (-90,90))
let big = 0;
for (const P of polys) {
  if (P.c.mul(P.c).add(P.s.mul(P.s)).cmp(ONE) !== 0) problems.push('not a rotation');
  if (P.u.abs().cmp(ONE) >= 0) problems.push('|u| >= 1');
  // unsigned tilt = distance of theta to the nearest multiple of 90 deg; with |theta| < 90:
  // tilt > 30 deg  <=>  30 < |theta| < 60  <=>  |cos 2theta| < 1/2  <=>  4 (c^2 - s^2)^2 < 1
  const c2 = P.c.mul(P.c).sub(P.s.mul(P.s));
  if (c2.mul(c2).cmp(C0.mul(C0)) < 0) big++;
}
if (big > 5) problems.push('more than 5 large tilts: ' + big);

// (4) L < 4 + 1/sqrt2
const four = new Q(4n);
if (!(L.cmp(four) > 0 && L.sub(four).mul(L.sub(four)).cmp(HALF) < 0)) problems.push('L not below 4+1/sqrt2');

const pass = problems.length === 0;
console.log(JSON.stringify({ checker: 'node BigInt', pass, pairs, separated: sep, containment_violations: contFail, large_tilts: big, alpha0_deg: 0.5 * Math.acos(Number(C0.n) / Number(C0.d)) * 180 / Math.PI, L: Number(L.n * 1000000000000n / L.d) / 1e12, problems: problems.slice(0, 5) }));
process.exit(expectFail ? (pass ? 1 : 0) : (pass ? 0 : 1));
