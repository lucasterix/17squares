// Independent BigInt replay for UNTIED class certificates (self-describing input).
// Geometry and integer sweep follow Kleddamag's JavaScript verifier (verify_box.js variant);
// weights are per physical site / per rule image (no D4 tying).  Validity of the budget is
// purely combinatorial: a site lies in at most one of the disjoint cores; a threshold rule
// (coefficients a_i, threshold k) fires in at most floor(sum a / k) disjoint cores; a rule
// with an intersecting family of winning masks fires in at most one core.
// Input JSON: {A, L, coordinate_denominator, normalized_target, target, sites:[[x,y,w],...],
//   rules:[{sets:[i...], threshold, coefficients?, winning_masks?, weight}], budget_units,
//   classes:[{name, n, box:[x0,x1,y0,y1] (T-units), chains:[{mirror, start, end, entries}]}]}
// Mirror chains use the mirrored geometry x -> L - x (sites and box).
// Usage: node verify_untied.js cert.json out.json
const fs = require('fs'), crypto = require('crypto');
const begin = Date.now();
const file = process.argv[2], out = process.argv[3];
const raw = fs.readFileSync(file, 'utf8');
const d = JSON.parse(raw.replace(/([:\[,]\s*)(-?\d+)(?=\s*[,}\]])/g, '$1"$2"'));
const need = (v, s) => { if (!v) throw Error(s); };
const abs = a => a < 0n ? -a : a;
function gcd(a, b) { a = abs(a); b = abs(b); while (b) [a, b] = [b, a % b]; return a; }
function lcm(a, b) { return a / gcd(a, b) * b; }
function q(a, b = 1n) { a = BigInt(a); b = BigInt(b); need(b !== 0n, 'denominator'); if (b < 0n) { a = -a; b = -b; } const g = gcd(a, b); return [a / g, b / g]; }
function p(s) { const a = String(s).split('/'); return q(a[0], a[1] || 1); }
function add(a, b) { return q(a[0] * b[1] + b[0] * a[1], a[1] * b[1]); }
function sub(a, b) { return add(a, [-b[0], b[1]]); }
function mul(a, b) { return q(a[0] * b[0], a[1] * b[1]); }
function div(a, b) { return q(a[0] * b[1], a[1] * b[0]); }
const cmp = (a, b) => a < b ? -1 : a > b ? 1 : 0;
const le = (a, b) => a[0] * b[1] <= b[0] * a[1];
const eq = (a, b) => a[0] * b[1] === b[0] * a[1];
const positive = a => a[0] > 0n;
function floor(a, b) { const r = a / b; return a < 0n && a % b !== 0n ? r - 1n : r; }
const ceil = (a, b) => -floor(-a, b);
function trig(t) { return [q(t[1] * t[1] - t[0] * t[0], t[1] * t[1] + t[0] * t[0]), q(2n * t[0] * t[1], t[1] * t[1] + t[0] * t[0])]; }
const A = p(d.A), L = p(d.L), D = BigInt(d.coordinate_denominator), LD = L[0] * D / L[1];
need(positive(A) && le(A, L) && eq(div(L, A), p(d.normalized_target)) && eq(L, q(4613, 1000)) && D > 0n && L[0] * D % L[1] === 0n, 'container/scale');
const T = p(d.target);
need(eq(div(L, T), A), 'A = L/T');
// sites
const pts = [], pw = [];
const seen = new Set();
for (const rr of d.sites) {
  const [x, y, w] = rr.map(BigInt);
  need(x >= 0n && x <= LD && y >= 0n && y <= LD && w >= 0n, 'site');
  const key = x + ',' + y; need(!seen.has(key), 'distinct sites'); seen.add(key);
  pts.push([x, y]); pw.push(w);
}
const ptsM = pts.map(([x, y]) => [LD - x, y]);
let atoms = [], budget = 0n, absolute = 0n;
for (let i = 0; i < pw.length; i++) if (pw[i]) { atoms.push([[i], pw[i]]); budget += pw[i]; absolute += pw[i]; }
function weightedExpansion(co, k, rules = []) {
  const n = co.length; need(n <= 20, 'bounded Boolean rule');
  const v = Array.from({ length: 2 ** n }, (_, mask) => Number(rules.length ? rules.some(w => (mask & w) === w) : co.reduce((z, a, j) => z + ((mask >> j) & 1) * a, 0) >= k));
  for (let j = 0; j < n; j++) for (let mask = 0; mask < v.length; mask++) if ((mask >> j) & 1) v[mask] -= v[mask ^ (1 << j)];
  const o = [];
  for (let mask = 1; mask < v.length; mask++) if (v[mask]) o.push([Array.from({ length: n }, (_, j) => j).filter(j => (mask >> j) & 1), v[mask]]);
  return o;
}
for (const g of d.rules) {
  const w = BigInt(g.weight), k = Number(g.threshold), s = g.sets.map(Number), n = s.length;
  const co = g.coefficients ? g.coefficients.map(Number) : Array(n).fill(1), total = co.reduce((z, a) => z + a, 0);
  need(w >= 0n && Number.isSafeInteger(k) && k >= 1 && k <= total && co.length === n && co.every(a => Number.isSafeInteger(a) && a > 0), 'threshold rule');
  need(new Set(s).size === n && s.every(i => Number.isInteger(i) && i >= 0 && i < pts.length), 'rule sites');
  const masks = (g.winning_masks || []).map(Number);
  need(!masks.length || (n <= 12 && new Set(masks).size === masks.length && masks.every(m => Number.isInteger(m) && m > 0 && m < 2 ** n) && masks.every(a => masks.every(b => (a & b) !== 0))), 'intersecting winning masks');
  budget += w * BigInt(masks.length ? 1 : Math.floor(total / k));
  for (const [pos, coefficient] of weightedExpansion(co, k, masks)) { atoms.push([pos.map(j => s[j]), w * BigInt(coefficient)]); absolute += w * BigInt(Math.abs(coefficient)); }
}
need(budget === BigInt(d.budget_units), 'budget ' + budget + ' vs ' + d.budget_units);
need(absolute < 2n ** 50n, 'safe integer bound');
atoms = atoms.map(([ids, w]) => [ids, Number(w)]);
const L2 = q(4613, 2000);
const jobs = [];
for (let ci = 0; ci < d.classes.length; ci++) {
  const cl = d.classes[ci];
  const bxT = cl.box.map(p);
  need(le(bxT[0], bxT[1]) && le(bxT[2], bxT[3]), 'box');
  const bn = bxT.map(v => mul(v, A));
  const bm = [sub(L, bn[1]), sub(L, bn[0]), bn[2], bn[3]];
  for (const ch of cl.chains) {
    let cursor = p(ch.start);
    for (const row of ch.entries) {
      const [a, b, t, B] = row.map(p);
      need(eq(a, cursor) && le(q(0), a) && !eq(a, b) && le(a, b) && positive(B) && le(B, A) && !eq(B, A), 'interval chain');
      need(eq(t, mul(add(a, b), q(1, 2))), 'midpoint');
      const [c, s] = trig(t);
      let f = [], support = [];
      for (const u of [a, b]) {
        const [cu, su] = trig(u), dot = add(mul(c, cu), mul(s, su));
        let cross = sub(mul(c, su), mul(s, cu)); cross = [abs(cross[0]), cross[1]];
        need(positive(dot) && le(cross, dot), 'angular span');
        f.push(add(cu, su)); support.push(add(dot, cross));
      }
      const max = le(support[0], support[1]) ? support[1] : support[0], min = le(f[0], f[1]) ? f[0] : f[1];
      need(positive(sub(A, mul(B, max))), 'strict core');
      const rr = mul(mul(A, min), q(1, 2));
      need(le(mul(mul(B, add(c, s)), q(1, 2)), rr) && le(rr, mul(L, q(1, 2))), 'parent envelope');
      const H = sub(mul(L, q(1, 2)), rr);
      const mx = (u, v) => le(u, v) ? v : u, mn = (u, v) => le(u, v) ? u : v;
      const lo = [-H[0], H[1]];
      const bx = ch.mirror ? bm : bn;
      const reg = [mx(lo, sub(bx[0], L2)), mn(H, sub(bx[1], L2)), mx(lo, sub(bx[2], L2)), mn(H, sub(bx[3], L2))];
      jobs.push([t, B, H, reg, ci, !!ch.mirror]);
      cursor = b;
    }
    need(eq(cursor, p(ch.end)), 'chain end');
  }
}
function bisect(a, v, right) { let lo = 0, hi = a.length; while (lo < hi) { const mid = (lo + hi) >> 1; if (a[mid] < v || (right && a[mid] === v)) lo = mid + 1; else hi = mid; } return lo; }
function sweep(job) {
  const [t, B, H, reg, ci, mirror] = job;
  if (!(reg[0][0] * reg[1][1] < reg[1][0] * reg[0][1]) || !(reg[2][0] * reg[3][1] < reg[3][0] * reg[2][1])) return { minimum_units: null, cells: 0 };
  const a = t[0], b = t[1], C = b * b - a * a, S = 2n * a * b, TT = b * b + a * a;
  const scale = lcm(lcm(lcm(2n * D, div(B, q(2))[1]), H[1]), lcm(lcm(reg[0][1], reg[1][1]), lcm(reg[2][1], reg[3][1])));
  const factor = scale / (2n * D), bh = div(B, q(2));
  const half = bh[0] * (scale / bh[1]) * TT;
  const P = mirror ? ptsM : pts;
  const uvc = new Map();
  const uv = i => { let z = uvc.get(i); if (!z) { const [x, y] = P[i]; z = [(C * (2n * x - LD) + S * (2n * y - LD)) * factor, (-S * (2n * x - LD) + C * (2n * y - LD)) * factor]; uvc.set(i, z); } return z; };
  const map = new Map();
  for (const [ids, w] of atoms) {
    let [u0, v0] = uv(ids[0]); let u1 = u0, v1 = v0;
    for (const i of ids) { const [u, v] = uv(i); if (u > u0) u0 = u; if (u < u1) u1 = u; if (v > v0) v0 = v; if (v < v1) v1 = v; }
    const r = [u0 - half, u1 + half, v0 - half, v1 + half];
    if (r[0] >= r[1] || r[2] >= r[3]) continue;
    const key = r.join(',');
    let z = map.get(key); if (z) z[4] += w; else map.set(key, [...r, w]);
  }
  const rect = [...map.values()].filter(r => r[4]);
  const sc = v => v[0] * (scale / v[1]);
  const X0 = sc(reg[0]), X1 = sc(reg[1]), Y0 = sc(reg[2]), Y1 = sc(reg[3]);
  const poly = [[X0, Y0], [X1, Y0], [X1, Y1], [X0, Y1]].map(([x, y]) => [C * x + S * y, -S * x + C * y]);
  const xs = new Set(poly.map(q2 => q2[0])), ys = new Set(poly.map(q2 => q2[1]));
  for (const r of rect) { xs.add(r[0]); xs.add(r[1]); ys.add(r[2]); ys.add(r[3]); }
  const xe = [...xs].sort(cmp), ye = [...ys].sort(cmp), xi = new Map(xe.map((v, i) => [v, i])), yi = new Map(ye.map((v, i) => [v, i]));
  const events = Array.from({ length: xe.length }, () => []);
  for (const r of rect) { const lo = yi.get(r[2]), hi = yi.get(r[3]); events[xi.get(r[0])].push([lo, hi, r[4]]); events[xi.get(r[1])].push([lo, hi, -r[4]]); }
  const edges = [];
  for (let k = 0; k < 4; k++) { let [u, v] = poly[k], [z, w] = poly[(k + 1) % 4]; if (z === u) continue; if (z < u) { [u, z] = [z, u]; [v, w] = [w, v]; } edges.push([u, z, w - v, v * (z - u) - u * (w - v), z - u]); }
  const left = poly.reduce((v, q2) => q2[0] < v ? q2[0] : v, poly[0][0]), right = poly.reduce((v, q2) => q2[0] > v ? q2[0] : v, poly[0][0]);
  let n = 1; while (n < ye.length - 1) n *= 2;
  const mnT = new Float64Array(2 * n), lazy = new Float64Array(2 * n);
  function update(k, a2, b2, lo, hi, w) { if (hi <= a2 || b2 <= lo) return; if (lo <= a2 && b2 <= hi) { mnT[k] += w; lazy[k] += w; return; } const mid = (a2 + b2) >> 1; update(2 * k, a2, mid, lo, hi, w); update(2 * k + 1, mid, b2, lo, hi, w); mnT[k] = lazy[k] + Math.min(mnT[2 * k], mnT[2 * k + 1]); }
  function query(k, a2, b2, lo, hi) { if (hi <= a2 || b2 <= lo) return Infinity; if (lo <= a2 && b2 <= hi) return mnT[k]; const mid = (a2 + b2) >> 1; return lazy[k] + Math.min(query(2 * k, a2, mid, lo, hi), query(2 * k + 1, mid, b2, lo, hi)); }
  let best = null, cells = 0;
  for (let i = 0; i < xe.length - 1; i++) {
    for (const [l, h, w] of events[i]) update(1, 0, n, l, h, w);
    const a2 = xe[i], b2 = xe[i + 1];
    if (a2 < left || b2 > right) continue;
    const crossing = [];
    for (const [u, z, m, j, dd] of edges) if (u <= a2 && b2 <= z) crossing.push([m * a2 + j, dd], [m * b2 + j, dd]);
    need(crossing.length === 4, 'polygon crossings');
    let [bn2, bd] = crossing[0], [tn, td] = crossing[0];
    for (const [v, z] of crossing) { if (v * bd < bn2 * z) { bn2 = v; bd = z; } if (v * td > tn * z) { tn = v; td = z; } }
    const lo = bisect(ye, floor(bn2, bd), true) - 1, hi = bisect(ye, ceil(tn, td), false);
    need(lo >= 0 && lo < hi && hi <= ye.length - 1, 'query limits');
    const v = query(1, 0, n, lo, hi);
    need(Number.isSafeInteger(v), 'integer sweep');
    if (best === null || v < best) best = v;
    cells += hi - lo;
  }
  return { minimum_units: best === null ? null : String(best), cells };
}
const mins = d.classes.map(() => null);
for (let i = 0; i < jobs.length; i++) {
  const z = sweep(jobs[i]);
  if (z.minimum_units === null) continue;
  const ci = jobs[i][4], v = BigInt(z.minimum_units);
  if (mins[ci] === null || v < mins[ci]) mins[ci] = v;
}
let total = 0n;
for (let ci = 0; ci < mins.length; ci++) { const n = BigInt(d.classes[ci].n); if (n > 0n) { need(mins[ci] !== null, 'empty class'); total += n * mins[ci]; } }
const result = { status: total > budget ? 'PASS' : 'FAIL', class_minima: mins.map(v => v === null ? null : String(v)), sum_n_gamma: String(total), budget_units: String(budget), surplus: String(total - budget), certificate_sha256: crypto.createHash('sha256').update(raw).digest('hex'), seconds: (Date.now() - begin) / 1000 };
fs.writeFileSync(out, JSON.stringify(result, null, 2));
console.log(JSON.stringify(result));
