// klib.mjs -- a3 independent checker: exact arithmetic in K = Q[t]/(P_t) with BigInt, and certified sign
// evaluation at t0 by rational (dyadic fixed-point) interval Horner on a self-refined isolating interval.
// Written from scratch for a3; imports no code of other agents. Data source: e1_exact.json only.
import fs from 'node:fs';

export const E1PATH = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json';

// ---------------- BigInt helpers ----------------
export const abs = (a) => (a < 0n ? -a : a);
export function gcd(a, b) { a = abs(a); b = abs(b); while (b) { [a, b] = [b, a % b]; } return a; }
export function floorDiv(a, b) { // b > 0
  const q = a / b; return (a % b !== 0n && a < 0n) ? q - 1n : q;
}
export function ceilDiv(a, b) { return -floorDiv(-a, b); }

// ---------------- rationals {n, d} with d > 0, reduced ----------------
export function Q(n, d = 1n) {
  n = BigInt(n); d = BigInt(d);
  if (d === 0n) throw new Error('zero denominator');
  if (d < 0n) { n = -n; d = -d; }
  const g = gcd(n, d); return g > 1n ? { n: n / g, d: d / g } : { n, d };
}
export function parseQ(s) {
  s = String(s).trim();
  const i = s.indexOf('/');
  if (i < 0) return Q(BigInt(s), 1n);
  return Q(BigInt(s.slice(0, i)), BigInt(s.slice(i + 1)));
}
export const qadd = (a, b) => Q(a.n * b.d + b.n * a.d, a.d * b.d);
export const qsub = (a, b) => Q(a.n * b.d - b.n * a.d, a.d * b.d);
export const qmul = (a, b) => Q(a.n * b.n, a.d * b.d);
export const qneg = (a) => ({ n: -a.n, d: a.d });
export const qcmp = (a, b) => { const x = a.n * b.d - b.n * a.d; return x > 0n ? 1 : x < 0n ? -1 : 0; };
export const qstr = (a) => (a.d === 1n ? a.n.toString() : a.n.toString() + '/' + a.d.toString());
export const qfloat = (a) => Number(a.n * 10n ** 30n / a.d) / 1e30;

// ---------------- the field K ----------------
// P_t monic of degree 18; element = {c: BigInt[18] (integer numerators, ascending), d: BigInt > 0}; value = sum c_i t0^i / d
const E1RAW = JSON.parse(fs.readFileSync(E1PATH, 'utf8'));
export const E1JSON = E1RAW;
export const PT_DESC = E1RAW.P_t_desc.map(BigInt);
export const DEG = PT_DESC.length - 1; // 18
if (PT_DESC[0] !== 1n) throw new Error('P_t not monic');
export const PT_ASC = PT_DESC.slice().reverse(); // PT_ASC[i] = coefficient of t^i, PT_ASC[18] = 1

function knorm(c, d) {
  if (d < 0n) { d = -d; c = c.map((x) => -x); }
  let g = d;
  for (const x of c) { if (g === 1n) break; if (x !== 0n) g = gcd(g, x); }
  if (c.every((x) => x === 0n)) return { c: c.map(() => 0n), d: 1n };
  if (g > 1n) { c = c.map((x) => x / g); d = d / g; }
  return { c, d };
}
export function K(cs, d = 1n) { // from integer array (ascending) + denominator
  const c = new Array(DEG).fill(0n);
  for (let i = 0; i < cs.length; i++) c[i] = BigInt(cs[i]);
  if (cs.length > DEG) throw new Error('degree too high');
  return knorm(c, BigInt(d));
}
export function Kq(q) { const c = new Array(DEG).fill(0n); c[0] = q.n; return knorm(c, q.d); }
export function Kint(n) { return Kq(Q(BigInt(n))); }
export function parseK(list) { // list of rational strings, ascending
  const qs = list.map(parseQ);
  let D = 1n; for (const q of qs) D = D / gcd(D, q.d) * q.d;
  const c = new Array(DEG).fill(0n);
  qs.forEach((q, i) => { c[i] = q.n * (D / q.d); });
  if (qs.length > DEG) throw new Error('too many coefficients');
  return knorm(c, D);
}
export const KZERO = K([0]);
export const KONE = K([1]);
export function kadd(a, b) {
  if (a.d === b.d) return knorm(a.c.map((x, i) => x + b.c[i]), a.d);
  const g = gcd(a.d, b.d); const fa = b.d / g, fb = a.d / g;
  return knorm(a.c.map((x, i) => x * fa + b.c[i] * fb), a.d * fa);
}
export function kneg(a) { return { c: a.c.map((x) => -x), d: a.d }; }
export function ksub(a, b) { return kadd(a, kneg(b)); }
export function kscale(a, q) { return knorm(a.c.map((x) => x * q.n), a.d * q.d); }
export function kmul(a, b) {
  const r = new Array(2 * DEG - 1).fill(0n);
  for (let i = 0; i < DEG; i++) { const ai = a.c[i]; if (ai === 0n) continue; for (let j = 0; j < DEG; j++) { const bj = b.c[j]; if (bj !== 0n) r[i + j] += ai * bj; } }
  for (let k = 2 * DEG - 2; k >= DEG; k--) { const ck = r[k]; if (ck === 0n) continue; r[k] = 0n; for (let i = 0; i < DEG; i++) r[k - DEG + i] -= ck * PT_ASC[i]; }
  return knorm(r.slice(0, DEG), a.d * b.d);
}
export function kiszero(a) { return a.c.every((x) => x === 0n); }
export function keq(a, b) { return kiszero(ksub(a, b)); }
export function kfromT() { return K([0, 1]); }
// exact polynomial evaluation (integer coefficient list, descending) at a K element
export function kpolyDesc(coeffsDesc, x) {
  let acc = KZERO;
  for (const c of coeffsDesc) acc = kadd(kmul(acc, x), Kint(c));
  return acc;
}

// ---------------- t0: exact refinement and certified evaluation ----------------
// P_t evaluated exactly at a rational (num/2^s): returns sign of 2^(18 s) P(num/2^s)
function ptSignDyadic(num, s) {
  let acc = 0n; const S = BigInt(s);
  for (let i = 0; i <= DEG; i++) { acc = acc * num + PT_DESC[i] * (1n << (S * BigInt(i))); }
  // acc = sum PT_DESC[i] num^(18-i) 2^(s i)  = 2^(18 s) P(num/2^s)
  return acc > 0n ? 1 : acc < 0n ? -1 : 0;
}
function ptSignQ(q) { // sign of P_t(q)
  let acc = 0n; // sum PT_DESC[i] n^(18-i) d^i
  for (let i = 0; i <= DEG; i++) acc = acc * q.n + PT_DESC[i] * (q.d ** BigInt(i));
  return acc > 0n ? 1 : acc < 0n ? -1 : 0;
}
export const T0_IN = E1RAW.t0_isolating_interval.map(parseQ);
export const SBITS = 1100; // fixed-point scale of the refined interval
export const TREF = (() => {
  const [a, b] = T0_IN;
  const sa = ptSignQ(a), sb = ptSignQ(b);
  if (!(sa < 0 && sb > 0)) throw new Error('given t0 interval: no sign change P(a)<0<P(b)');
  // dyadic bracket inside [a,b]:  lo = ceil(a 2^S), hi = floor(b 2^S); then bisect on the grid
  const S = BigInt(SBITS);
  let lo = ceilDiv(a.n << S, a.d), hi = floorDiv(b.n << S, b.d);
  // make sure P(lo) <= 0 <= P(hi); if lo is past the root use a itself: handle by stepping
  if (ptSignDyadic(lo, SBITS) > 0 || ptSignDyadic(hi, SBITS) < 0) throw new Error('grid bracket failed');
  let steps = 0;
  while (hi - lo > 1n) {
    const mid = (lo + hi) >> 1n; const s = ptSignDyadic(mid, SBITS);
    if (s === 0) { lo = mid; hi = mid; break; }
    if (s < 0) lo = mid; else hi = mid;
    steps++;
  }
  return { lo, hi, steps, S: SBITS, given: [a, b] };
})();
// powers of the endpoints, fixed point 2^S: PLO[k] <= t0^k 2^S <= PHI[k]
export const PLO = [], PHI = [];
{
  const S = BigInt(SBITS);
  let al = 1n << S, bh = 1n << S; // exact a^k 2^S computed with floor/ceil each step keeps enclosure (a,b>0)
  for (let k = 0; k < DEG; k++) {
    PLO.push(al); PHI.push(bh);
    al = (al * TREF.lo) >> S;                    // floor: lower bound stays lower
    bh = ceilDiv(bh * TREF.hi, 1n << S);         // ceil: upper bound stays upper
  }
}
// interval of numerator sum: value in [lo, hi] / (d 2^S)
export function kencl(a) {
  let lo = 0n, hi = 0n;
  for (let k = 0; k < DEG; k++) {
    const c = a.c[k]; if (c === 0n) continue;
    if (c > 0n) { lo += c * PLO[k]; hi += c * PHI[k]; } else { lo += c * PHI[k]; hi += c * PLO[k]; }
  }
  return { lo, hi, d: a.d };
}
export function ksign(a) { // certified sign of a(t0); 'U' if undecided
  if (kiszero(a)) return 0;
  const e = kencl(a);
  if (e.lo > 0n) return 1;
  if (e.hi < 0n) return -1;
  return 'U';
}
export function kfloat(a) { const e = kencl(a); const S = BigInt(SBITS); return Number(((e.lo + e.hi) / 2n) * 10n ** 20n / (a.d << S)) / 1e20; }
// rational upper bound of |a(t0)| on grid 2^-g : returns integer U with |a| <= U/2^g
export function kabsUp(a, g) {
  if (kiszero(a)) return 0n;
  const e = kencl(a); const m = abs(e.lo) > abs(e.hi) ? abs(e.lo) : abs(e.hi);
  return ceilDiv(m << BigInt(g), a.d << BigInt(SBITS));
}
// rigorous lower/upper bound on grid 2^-g: lo/2^g <= a <= hi/2^g
export function kbounds(a, g) {
  const e = kencl(a); const G = BigInt(g), S = BigInt(SBITS);
  return { lo: floorDiv(e.lo << G, a.d << S), hi: ceilDiv(e.hi << G, a.d << S) };
}
// compare a(t0) with a rational q: returns sign of a - q (certified), 'U' undecided
export function kcmpq(a, q) { return ksign(ksub(a, Kq(q))); }
