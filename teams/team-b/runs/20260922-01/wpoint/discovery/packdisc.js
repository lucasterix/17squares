'use strict';
// DISCOVERY ONLY (floating point, not a proof).
// Pack side of the weighted-point LP with LATTICE-ROBUST rows:
//   max sum_S x_S   s.t.  sum_S |o cap S^h| x_S <= n_o   for lattice point orbits o (points X/NLAT)
// S^h = square concentric and coaxial with the unit placement S, half-side h > 1/2.
// If every lattice point of [0,L]^2 has h-coverage <= 1 and h >= 1/2 + 1/(NLAT*sqrt2), then every
// point of the plane has interior depth <= 1 w.r.t. the unit squares (exact version and proof:
// ../nu_lattice_check.py, ../WP_THEOREM.tex).  x lives on placement representatives; the family is
// the D4 symmetrisation (each distinct image carries x/k), so the orbit rows are exact.
// Row generation: exact-lattice coverage scan (float) of the symmetrised family.
// Column generation: float placement branch-and-bound on the dual weights (as in wpdisc.js).
// usage: node packdisc.js --L 1192/256 --nlat 1024 --h 0.50072 --resume STATE.json --out OUT.json
//                         [--minutes 30] [--maxaddq 200] [--maxaddp 150] [--coarse 16]
const fs = require('fs');
const { vOracle } = require('./vorcl.js');
const { solveLP } = require((process.argv.includes('--lp') ? './' + process.argv[process.argv.indexOf('--lp') + 1] : './lp') + '.js');

function parseArgs() { const a = process.argv.slice(2); const o = {}; for (let i = 0; i < a.length; i += 2) o[a[i].replace(/^--/, '')] = a[i + 1]; return o; }
const args = parseArgs();
const VMARGIN = args.voracle ? parseFloat(args.voracle) : null;   // use the float verifier mirror as placement oracle
const [LN, LD] = args.L.split('/').map(Number);
const L = LN / LD;
const NLAT = parseInt(args.nlat || '1024');
const ML = Math.round(L * NLAT);
if (Math.abs(ML / NLAT - L) > 1e-12) throw new Error('L*NLAT must be an integer');
const H = parseFloat(args.h);
const OUT = args.out;
const TOLP = parseFloat(args.tolp || '1e-6');
const TOLQ = parseFloat(args.tolq || '2e-5');
const MAXADDP = parseInt(args.maxaddp || '150');
const MAXADDQ = parseInt(args.maxaddq || '200');
const SEP = parseInt(args.sep || '3');
const COARSE = parseInt(args.coarse || '16');
const HMIN = parseFloat(args.hmin || '0.004');
const BPERT = parseFloat(args.bpert || '1e-6');
const PEVERY = parseInt(args.pevery || '1');
const MAXROWS = parseInt(args.maxrows || '1500');
const COLD = (args.cold || '0') === '1';
const NOCOLS = (args.nocols || '0') === '1';
const NOROWS = (args.norows || '0') === '1';   // freeze the point set (cover-side use)
const MAXROUNDS = parseInt(args.maxrounds || '100000');
const TIMELIMIT = parseFloat(args.minutes || '30') * 60000;
const T_START = Date.now();
const log = (...s) => console.log(new Date().toISOString().slice(11, 19), ...s);

// ---------------- lattice point orbits (rows) ----------------
const keyXY = (X, Y) => X * (ML + 1) + Y;
function canonXY(X, Y) { let a = Math.min(X, ML - X), b = Math.min(Y, ML - Y); if (a > b) { const t = a; a = b; b = t; } return [a, b]; }
let rows = []; let rowKey = new Map();
const BK = 0.25; const NB = Math.ceil(L / BK) + 1;
let buckets = Array.from({ length: NB * NB }, () => []);
function addRow(X, Y) {
  const [a, b] = canonXY(X, Y); const k = keyXY(a, b);
  if (rowKey.has(k)) return -1;
  const im = [[a, b], [ML - a, b], [a, ML - b], [ML - a, ML - b], [b, a], [ML - b, a], [b, ML - a], [ML - b, ML - a]];
  const seen = new Set(); const pts = [];
  for (const [p, q] of im) { const kk = keyXY(p, q); if (!seen.has(kk)) { seen.add(kk); pts.push([p / NLAT, q / NLAT]); } }
  const ri = rows.length;
  rows.push({ X: a, Y: b, n: pts.length, pts, u: 0 });
  rowKey.set(k, ri);
  for (const [x, y] of pts) buckets[Math.min(NB - 1, Math.floor(x / BK)) * NB + Math.min(NB - 1, Math.floor(y / BK))].push([x, y, ri]);
  return ri;
}
function pointsNear(cx, cy, rad) {
  const res = [];
  const i0 = Math.max(0, Math.floor((cx - rad) / BK)), i1 = Math.min(NB - 1, Math.floor((cx + rad) / BK));
  const j0 = Math.max(0, Math.floor((cy - rad) / BK)), j1 = Math.min(NB - 1, Math.floor((cy + rad) / BK));
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) for (const p of buckets[i * NB + j]) res.push(p);
  return res;
}

// ---------------- placements (columns) ----------------
function rOf(th) { return (Math.abs(Math.cos(th)) + Math.abs(Math.sin(th))) / 2; }
function inSq(px, py, cx, cy, c, s, h) { const dx = px - cx, dy = py - cy; const a = dx * c + dy * s, b = -dx * s + dy * c; return Math.abs(a) <= h && Math.abs(b) <= h; }
const RAD = H * Math.SQRT2 + 1e-9;
const placements = []; const plKey = new Set();
function addPlacement(cx, cy, th) {
  let t = th % (Math.PI / 2); if (t < 0) t += Math.PI / 2;
  if (t > Math.PI / 4) { // reflect into [0, pi/4] by the swap (x,y)->(y,x) which maps angle t to -t
    const tmp = cx; cx = cy; cy = tmp; t = Math.PI / 2 - t;
  }
  const r = rOf(t);
  cx = Math.max(r, Math.min(L / 2, cx)); cy = Math.max(r, Math.min(L / 2, cy));
  const k = Math.round(cx * 1e8) + ',' + Math.round(cy * 1e8) + ',' + Math.round(t * 1e8);
  if (plKey.has(k)) return -1;
  plKey.add(k);
  placements.push({ cx, cy, th: t, col: null });
  return placements.length - 1;
}
function columnOf(pl) {
  const c = Math.cos(pl.th), s = Math.sin(pl.th);
  const cnt = new Map();
  for (const [x, y, ri] of pointsNear(pl.cx, pl.cy, RAD)) if (inSq(x, y, pl.cx, pl.cy, c, s, H)) cnt.set(ri, (cnt.get(ri) || 0) + 1);
  return cnt;
}
function colArrays(cnt) { return { idx: Int32Array.from(cnt.keys()), val: Float64Array.from(cnt.values()) }; }

// ---------------- symmetrised family and lattice coverage ----------------
const MAPS = [
  (a, b, t) => [a, b, t], (a, b, t) => [L - a, b, -t], (a, b, t) => [a, L - b, -t], (a, b, t) => [L - a, L - b, t],
  (a, b, t) => [b, a, -t], (a, b, t) => [L - b, a, t], (a, b, t) => [b, L - a, t], (a, b, t) => [L - b, L - a, -t]];
function sqKey(cx, cy, th) { let t = th % (Math.PI / 2); if (t < 0) t += Math.PI / 2; if (t > Math.PI / 2 - 1e-12) t = 0; return Math.round(cx * 1e9) + ',' + Math.round(cy * 1e9) + ',' + Math.round(t * 1e9); }
function familyOf(x) {
  const fam = [];
  placements.forEach((pl, j) => {
    if (!(x[j] > 1e-13)) return;
    const seen = new Set(); const imgs = [];
    for (const f of MAPS) { const [cx, cy, th] = f(pl.cx, pl.cy, pl.th); const k = sqKey(cx, cy, th); if (!seen.has(k)) { seen.add(k); imgs.push([cx, cy, th]); } }
    for (const [cx, cy, th] of imgs) { let t = th % (Math.PI / 2); if (t < 0) t += Math.PI / 2; if (t > Math.PI / 2 - 1e-9) t = 0; fam.push({ cx, cy, c: Math.cos(t), s: Math.sin(t), m: x[j] / imgs.length }); }
  });
  return fam;
}
// coverage of the lattice quarter 0 <= X,Y <= Q (Q = floor(ML/2)) by h-squares, via row difference arrays
function coverage(fam, h) {
  const Q = Math.floor(ML / 2);
  const W = Q + 2;
  const cov = new Float64Array((Q + 1) * W);
  for (const f of fam) {
    const ext = h * (f.c + f.s);
    const Y0 = Math.max(0, Math.ceil((f.cy - ext) * NLAT - 1e-9)), Y1 = Math.min(Q, Math.floor((f.cy + ext) * NLAT + 1e-9));
    for (let Y = Y0; Y <= Y1; Y++) {
      const dy = Y / NLAT - f.cy;
      let lo = (-h - dy * f.s) / f.c, hi = (h - dy * f.s) / f.c;
      if (f.s > 1e-12) { lo = Math.max(lo, (dy * f.c - h) / f.s); hi = Math.min(hi, (dy * f.c + h) / f.s); }
      else if (Math.abs(dy * f.c) > h) continue;
      const X0 = Math.max(0, Math.ceil((f.cx + lo) * NLAT - 1e-9)), X1 = Math.min(Q, Math.floor((f.cx + hi) * NLAT + 1e-9));
      if (X0 > X1) continue;
      cov[Y * W + X0] += f.m; cov[Y * W + X1 + 1] -= f.m;
    }
  }
  for (let Y = 0; Y <= Q; Y++) { let run = 0; for (let X = 0; X <= Q + 1; X++) { run += cov[Y * W + X]; cov[Y * W + X] = run; } }
  return { cov, Q, W };
}
function rowOracle(x) {
  const fam = familyOf(x);
  const { cov, Q, W } = coverage(fam, H);
  let maxc = 0; const cands = [];
  for (let Y = 0; Y <= Q; Y++) for (let X = 0; X <= Y; X++) {
    const v = cov[Y * W + X];
    if (v > maxc) maxc = v;
    if (v > 1 + TOLQ) cands.push([v, X, Y]);
  }
  cands.sort((p, q) => q[0] - p[0]);
  const chosen = []; const taken = new Set();
  for (const [v, X, Y] of cands) {
    if (rowKey.has(keyXY(...canonXY(X, Y)))) continue;
    let near = false;
    for (let dx = -SEP + 1; dx < SEP && !near; dx++) for (let dy = -SEP + 1; dy < SEP; dy++) if (taken.has(keyXY(X + dx, Y + dy))) { near = true; break; }
    if (near) continue;
    taken.add(keyXY(X, Y)); chosen.push([v, X, Y]);
    if (chosen.length >= MAXADDQ) break;
  }
  return { chosen, maxc, ncand: cands.length, nfam: fam.length };
}

// ---------------- placement oracle (float B&B on dual weights; copied from wpdisc.js) --------------
function placementOracle(thr, hmin, maxRecord) {
  const recs = []; let nodes = 0;
  const G0 = 12, TG = 6, half = L / 2;
  for (let ix = 0; ix < G0; ix++) for (let iy = 0; iy < G0; iy++) for (let it = 0; it < TG; it++) {
    const x0 = half * ix / G0, x1 = half * (ix + 1) / G0, y0 = half * iy / G0, y1 = half * (iy + 1) / G0;
    const t0 = Math.PI / 4 * it / TG, t1 = Math.PI / 4 * (it + 1) / TG;
    const rad = RAD + Math.hypot(x1 - x0, y1 - y0) / 2;
    const cand = pointsNear((x0 + x1) / 2, (y0 + y1) / 2, rad).filter(p => rows[p[2]].u > 0).map(p => [p[0], p[1], rows[p[2]].u]);
    const stack = [[x0, x1, y0, y1, t0, t1, cand, 0]];
    let best = thr, bestRec = null;
    while (stack.length) {
      let [a0, a1, b0, b1, s0, s1, cd, inh] = stack.pop();
      nodes++;
      if (inh >= best) continue;
      const r0 = rOf(s0);
      if (a0 < r0) a0 = r0; if (b0 < r0) b0 = r0;
      if (a0 > a1 || b0 > b1) continue;
      const xm = (a0 + a1) / 2, ym = (b0 + b1) / 2, tm = (s0 + s1) / 2;
      const hx = (a1 - a0) / 2, hy = (b1 - b0) / 2, ht = (s1 - s0) / 2;
      const c = Math.cos(tm), s = Math.sin(tm);
      let sure = 0; const und = [];
      for (const p of cd) {
        const dx = p[0] - xm, dy = p[1] - ym;
        const A = dx * c + dy * s, B = -dx * s + dy * c;
        const rho = Math.hypot(dx, dy);
        const ma = hx * (c + ht) + hy * (s + ht) + rho * ht, mb = hx * (s + ht) + hy * (c + ht) + rho * ht;
        if (Math.abs(A) - ma > H || Math.abs(B) - mb > H) continue;
        if (Math.abs(A) + ma <= H && Math.abs(B) + mb <= H) sure += p[2]; else und.push(p);
      }
      const tot = inh + sure;
      if (tot >= best) continue;
      for (const tt of [s0, tm, s1]) {
        const ct = Math.cos(tt), st = Math.sin(tt), r2 = rOf(tt);
        for (const [ex, ey] of [[a0, b0], [a1, b0], [a0, b1], [a1, b1], [xm, ym]]) {
          const cx2 = Math.max(ex, r2), cy2 = Math.max(ey, r2);
          if (cx2 > half + 1e-12 || cy2 > half + 1e-12) continue;
          let w = inh; for (const p of cd) if (inSq(p[0], p[1], cx2, cy2, ct, st, H)) w += p[2];
          if (w < best) { best = w; bestRec = [w, cx2, cy2, tt]; }
        }
      }
      const wmax = Math.max(a1 - a0, b1 - b0, 0.75 * (s1 - s0));
      if (wmax < hmin) continue;
      if (wmax === a1 - a0) { const mm = (a0 + a1) / 2; stack.push([a0, mm, b0, b1, s0, s1, und, tot]); stack.push([mm, a1, b0, b1, s0, s1, und, tot]); }
      else if (wmax === b1 - b0) { const mm = (b0 + b1) / 2; stack.push([a0, a1, b0, mm, s0, s1, und, tot]); stack.push([a0, a1, mm, b1, s0, s1, und, tot]); }
      else { const mm = (s0 + s1) / 2; stack.push([a0, a1, b0, b1, s0, mm, und, tot]); stack.push([a0, a1, b0, b1, mm, s1, und, tot]); }
    }
    if (bestRec) recs.push(bestRec);
  }
  recs.sort((p, q) => p[0] - q[0]);
  const chosen = [];
  for (const r of recs) {
    if (chosen.some(q => Math.abs(q[1] - r[1]) < 0.01 && Math.abs(q[2] - r[2]) < 0.01 && Math.abs(q[3] - r[3]) < 0.02)) continue;
    chosen.push(r); if (chosen.length >= maxRecord) break;
  }
  return { chosen, nviol: recs.length, nodes, minw: recs.length ? recs[0][0] : null };
}

// ---------------- main ----------------
// remove rows whose slack is basic (non-binding) when there are too many rows; returns the new basis
function pruneRows(basis, x) {
  const m = rows.length;
  if (m <= MAXROWS) return basis;
  const slackBasic = new Set(); for (const e of basis) if (e < 0) slackBasic.add(-e - 1);
  // coverage per row (orbit average) from x
  const covRow = new Float64Array(m);
  placements.forEach((pl, j) => { if (x[j] > 0) for (const [ri, v] of pl.col) covRow[ri] += x[j] * v; });
  const cand = [];
  for (let i = 0; i < m; i++) if (slackBasic.has(i) && covRow[i] / rows[i].n < 1 - 1e-3) cand.push([covRow[i] / rows[i].n, i]);
  cand.sort((a, b) => a[0] - b[0]);
  const nrem = Math.min(cand.length, m - Math.floor(MAXROWS * 0.7));
  const rem = new Set(cand.slice(0, nrem).map(c => c[1]));
  if (!rem.size) return basis;
  const newIdx = new Int32Array(m).fill(-1); const kept = [];
  for (let i = 0; i < m; i++) if (!rem.has(i)) { newIdx[i] = kept.length; kept.push(rows[i]); }
  rows = kept; rowKey = new Map(); buckets = Array.from({ length: NB * NB }, () => []);
  rows.forEach((r, ri) => { rowKey.set(keyXY(r.X, r.Y), ri); for (const [x_, y_] of r.pts) buckets[Math.min(NB - 1, Math.floor(x_ / BK)) * NB + Math.min(NB - 1, Math.floor(y_ / BK))].push([x_, y_, ri]); });
  for (const pl of placements) { const nc = new Map(); for (const [ri, v] of pl.col) if (newIdx[ri] >= 0) nc.set(newIdx[ri], v); pl.col = nc; pl.mc = rows.length; }
  const nb = [];
  for (const e of basis) { if (e >= 0) nb.push(e); else { const i = -e - 1; if (newIdx[i] >= 0) nb.push(-(newIdx[i] + 1)); } }
  log(`pruned ${rem.size} non-binding rows -> ${rows.length}`);
  return nb;
}

function main() {
  const st = JSON.parse(fs.readFileSync(args.resume));
  const s = L / st.L;
  const sameLat = st.rowsXY && st.nlat === NLAT && Math.abs(st.L - L) < 1e-12;
  if (sameLat) for (const [X, Y] of st.rowsXY) addRow(X, Y);
  const nRowsState = rows.length;
  for (let X = 0; X <= ML / 2; X += NLAT / COARSE) for (let Y = X; Y <= ML / 2; Y += NLAT / COARSE) addRow(Math.round(X), Math.round(Y));
  if (sameLat) {}
  else for (const o of (st.orbits || [])) {
    let x, y; if (st.fpts || st.rowsXY) { x = o[0]; y = o[1]; } else { x = o[0] / st.N; y = o[1] / st.N; }
    addRow(Math.round(x * s * NLAT), Math.round(y * s * NLAT));
  }
  const src = st.placements || st.support || [];
  for (const p of src) addPlacement(p[0] * s, p[1] * s, p[2]);
  if (st.support) for (const p of st.support) addPlacement(p[0] * s, p[1] * s, p[2]);
  if (args.extra) for (const f of args.extra.split(',')) { if (!fs.existsSync(f)) continue; const ex = JSON.parse(fs.readFileSync(f)); for (const e of ex) addPlacement(e[0], e[1], 2 * Math.atan(e[2])); log('added', ex.length, 'extra placements from', f); }
  log(`start: L=${args.L} NLAT=${NLAT} ML=${ML} h=${H} rows=${rows.length} placements=${placements.length}`);
  let prevBasis = null, prevN = 0, hmin = HMIN;
  if (sameLat && st.basis && st.basisN <= placements.length && st.basis.length <= nRowsState) {
    prevBasis = st.basis; prevN = st.basisN; log(`warm basis from state (${st.basis.length} rows, ${st.basisN} cols)`);
  }
  let bestFeas = null;
  for (let round = 0; ; round++) {
    const m = rows.length, n = placements.length;
    for (const pl of placements) {
      if (!pl.col) { pl.col = columnOf(pl); pl.mc = m; continue; }
      if (pl.mc < m) {
        const c = Math.cos(pl.th), s = Math.sin(pl.th);
        for (let ri = pl.mc; ri < m; ri++) for (const [x, y] of rows[ri].pts) {
          if (Math.abs(pl.cx - x) > RAD || Math.abs(pl.cy - y) > RAD) continue;
          if (inSq(x, y, pl.cx, pl.cy, c, s, H)) pl.col.set(ri, (pl.col.get(ri) || 0) + 1);
        }
        pl.mc = m;
      }
    }
    const cols = placements.map(pl => colArrays(pl.col));
    const empty = cols.findIndex(cl => cl.idx.length === 0);
    if (empty >= 0) { const pl = placements[empty]; addRow(Math.round(pl.cx * NLAT), Math.round(pl.cy * NLAT)); log('empty column -> added centre row'); continue; }
    const cPert = placements.map((p, j) => 1 + 1e-7 * ((j * 0.6180339887498949) % 1));
    let opts = { bpert: BPERT, devex: true };
    if (prevBasis && !COLD) {
      const hint = prevBasis.slice();
      for (let ri = prevBasis.length; ri < m; ri++) hint.push(-(ri + 1));
      const newCols = new Set(); for (let j = prevN; j < n; j++) newCols.add(j);
      opts = { basisHint: hint, newCols, bpert: BPERT, devex: true };
    }
    const t0 = Date.now();
    const res = solveLP(m, cols, cPert, rows.map(r => r.n), opts);
    const obj = res.x.reduce((a, v) => a + v, 0);
    if (res.status !== 'optimal') { log(`r${round}: LP ${res.status}; retry cold`); prevBasis = null; prevN = n; continue; }
    prevBasis = res.basis; prevN = n;
    rows.forEach((r, i) => { r.u = res.y[i]; });
    const ro = NOROWS ? { chosen: [], maxc: 0, ncand: 0 } : rowOracle(res.x);
    prevBasis = pruneRows(prevBasis, res.x);
    let msg = `r${round}: m=${m} n=${n} obj=${obj.toFixed(7)} it=${res.iters}${res.hintUsed ? ' warm' : ''}${res.dualFailed ? ' dualFailed=' + res.dualFailed : ''}${res.hintStats || ''} (${Date.now() - t0}ms) | maxcov=${ro.maxc.toFixed(7)} over=${ro.ncand} addq=${ro.chosen.length}`;
    const support = []; placements.forEach((p, j) => { if (res.x[j] > 1e-13) support.push([p.cx, p.cy, p.th, res.x[j]]); });
    let addp = 0;
    const feas = ro.chosen.length === 0;
    if (feas && (!bestFeas || obj > bestFeas.obj)) {
      bestFeas = { obj, maxcov: ro.maxc, round };
      fs.writeFileSync(OUT.replace(/\.json$/, '_feas.json'), JSON.stringify({ L, Lstr: args.L, nlat: NLAT, h: H, obj, maxcov: ro.maxc, round, support }));
      msg += ' FEAS';
    }
    // column generation every PEVERY rounds, and always when row-feasible
    if (!NOCOLS && (feas || round % PEVERY === 0)) {
      const po = VMARGIN !== null ? (() => { const r = vOracle(rows.filter(o => o.u > 1e-13).flatMap(o => o.pts.map(q => [q[0], q[1], o.u])), L, 1 / (1 + VMARGIN), 2e-5, MAXADDP); return { chosen: r.chosen, nviol: r.nfail, minw: r.minw }; })() : placementOracle(1 - TOLP, hmin, MAXADDP);
      for (const r of po.chosen) if (addPlacement(r[1], r[2], r[3]) >= 0) addp++;
      msg += ` | viol=${po.nviol} minw=${po.minw && po.minw.toFixed(5)} addp=${addp}`;
    }
    for (const [v, X, Y] of ro.chosen) addRow(X, Y);
    if (feas && NOCOLS) { log(msg); log('row-feasible (no column generation)'); break; }
    if (feas && addp === 0) {
      if (hmin > 0.0011) { hmin /= 2; msg += ` hmin->${hmin}`; }
      else { log(msg); log('converged'); break; }
    }
    log(msg);
    fs.writeFileSync(OUT, JSON.stringify({ L, Lstr: args.L, nlat: NLAT, h: H, fpts: true, round, obj, lpObj: obj, coverVal: rows.reduce((a, r) => a + r.n * r.u, 0), maxcov: ro.maxc,
      rowsXY: rows.map(r => [r.X, r.Y]), orbits: rows.map(r => [r.X / NLAT, r.Y / NLAT, r.n, r.u]),
      placements: placements.map(p => [p.cx, p.cy, p.th]), support, basis: prevBasis, basisN: prevN }));
    if (Date.now() - T_START > TIMELIMIT) { log('time limit'); break; }
    if (round + 1 >= MAXROUNDS) { log('max rounds'); break; }
  }
}
main();
