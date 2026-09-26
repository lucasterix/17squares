// slotcombi.mjs -- a3 part (d), combinatorial replay of a4b's SLOT certificate stages 2-4 with own code (exact integers):
// stage 2 capacity (4-region / pocket split), stage 3 pocket cover graph, triangles, exactly 3 components, no inner
// edge, labels 2/9/13 by component order, candidate bins; stage 4 arc-consistency bookkeeping: removed bins current,
// witness node ranges pairwise disjoint (Morton) and covering all current bins of the other label; final bin sets.
// The geometric (bin,node) overlap claims themselves are verified separately in slotcheck.mjs (all pairs).
import fs from 'node:fs';
const [tag] = process.argv.slice(2);
const DIR = new URL(`./a4b_npz/${tag}/`, import.meta.url).pathname;
const t00 = Date.now(); const el = () => ((Date.now() - t00) / 1000).toFixed(1) + 's';
let nChecks = 0, nFail = 0; const fails = [];
const check = (n, ok, info = '') => { nChecks++; if (!ok) { nFail++; fails.push(n + ' ' + info); console.log('FAIL', n, info); } return ok; };
function npy(path) {
  const b = fs.readFileSync(path); const hl = b.readUInt16LE(8); const hdr = b.slice(10, 10 + hl).toString('latin1');
  const descr = /'descr':\s*'([^']+)'/.exec(hdr)[1]; const shape = /'shape':\s*\(([^)]*)\)/.exec(hdr)[1].split(',').filter((s) => s.trim()).map(Number);
  const off = 10 + hl; const data = b.buffer.slice(b.byteOffset + off, b.byteOffset + b.length);
  if (descr === '<i8') return { arr: new BigInt64Array(data), shape }; if (descr === '<i2') return { arr: new Int16Array(data), shape }; if (descr === '|i1') return { arr: new Int8Array(data), shape };
  if (descr.startsWith('<U')) { const n = +descr.slice(2); let s = ''; for (let i = 0; i < n; i++) { const c = b.readUInt32LE(off + 4 * i); if (c) s += String.fromCharCode(c); } return { str: s }; }
  throw new Error(descr);
}
const SU = 65536;
// kept cells (numbers; all coordinates are small integers)
const maxlev = Number(npy(DIR + 'bb/maxlev.npy').arr[0]);
const kept = [];
for (let lev = 0; lev <= maxlev; lev++) {
  const C = npy(DIR + `bb/cells${lev}.npy`).arr, st = npy(DIR + `bb/st${lev}.npy`).arr;
  for (let i = 0; i < st.length; i++) if (st[i] === 1 || st[i] === 3) kept.push([0, 1, 2, 3, 4, 5].map((q) => Number(C[6 * i + q])));
}
// stage 2
const K4 = kept.filter((c) => (c[0] + c[1]) * 2 > 10 * SU && (c[2] + c[3]) * 20 > 54 * SU), KP = kept.filter((c) => !((c[0] + c[1]) * 2 > 10 * SU && (c[2] + c[3]) * 20 > 54 * SU));
{ let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const c of K4) { x0 = Math.min(x0, c[0]); x1 = Math.max(x1, c[1]); y0 = Math.min(y0, c[2]); y1 = Math.max(y1, c[3]); }
  const dx = BigInt(x1 - x0), dy = BigInt(y1 - y0); check('stage2: 4-region diameter < 1', dx * dx + dy * dy < BigInt(SU) * BigInt(SU)); }
// stage 3: cover by grid squares of side 1/64
const g = SU / 64; const cover = new Map();
KP.forEach((c, n) => { for (let i = Math.floor(c[0] / g); i <= Math.floor(c[1] / g); i++) for (let j = Math.floor(c[2] / g); j <= Math.floor(c[3] / g); j++) { const k = i * 4096 + j; if (!cover.has(k)) cover.set(k, []); cover.get(k).push(n); } });
const keys = [...cover.keys()]; const M = keys.length; const I = keys.map((k) => Math.floor(k / 4096)), Jj = keys.map((k) => k % 4096);
const adj = Array.from({ length: M }, () => []);
const G2 = 64 * 64;
for (let a = 0; a < M; a++) for (let b = a + 1; b < M; b++) { const di = Math.abs(I[a] - I[b]) + 1, dj = Math.abs(Jj[a] - Jj[b]) + 1; if (di * di + dj * dj >= G2) { adj[a].push(b); adj[b].push(a); } }
const adjSet = adj.map((l) => new Set(l));
const intri = new Array(M).fill(false);
for (let a = 0; a < M; a++) { const l = adj[a]; outer: for (let x = 0; x < l.length; x++) for (let y = x + 1; y < l.length; y++) if (adjSet[l[x]].has(l[y])) { intri[a] = true; break outer; } }
const idx = new Map(keys.map((k, n) => [k, n])); const comp = new Array(M).fill(-1); const comps = [];
for (let a = 0; a < M; a++) if (intri[a] && comp[a] < 0) { const q = [a]; comp[a] = comps.length; const list = [a]; while (q.length) { const u = q.pop(); for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) { const v = idx.get((I[u] + di) * 4096 + (Jj[u] + dj)); if (v !== undefined && intri[v] && comp[v] < 0) { comp[v] = comps.length; q.push(v); list.push(v); } } } comps.push(list); }
check('stage3: exactly 3 components of in-triangle grid squares', comps.length === 3, `${comps.length}`);
let inner = false; for (const list of comps) { const s = new Set(list); for (const a of list) for (const b of adj[a]) if (s.has(b)) inner = true; }
check('stage3: no A-edge inside a component', !inner);
comps.sort((p, q) => { const mp = Math.min(...p.map((a) => I[a])), mq = Math.min(...q.map((a) => I[a])); if (mp !== mq) return mp - mq; return Math.min(...p.map((a) => Jj[a])) - Math.min(...q.map((a) => Jj[a])); });
const cand = {}; ['2', '9', '13'].forEach((lab, n) => { const cells = new Set(); for (const a of comps[n]) for (const c of cover.get(keys[a])) cells.add(c); cand[lab] = [...cells].map((c) => KP[c]); }); cand['4'] = K4;
const RES = { '2': 512, '13': 512, '4': 512, '9': 1024 };
const binKey = (i, j, k) => (i * 8192 + j) * 8192 + k; // i,j < 8192, k < 8192
function binsOf(cells, b) { const out = new Set(); for (const [x0, x1, y0, y1, t0, t1] of cells) for (let i = Math.floor(x0 / b); i <= Math.floor((x1 - 1) / b); i++) for (let j = Math.floor(y0 / b); j <= Math.floor((y1 - 1) / b); j++) for (let k = Math.floor((t0 + SU) / b); k <= Math.floor((t1 + SU - 1) / b); k++) out.add(binKey(i, j, k)); return out; }
const cur = {}; for (const s of ['2', '9', '13', '4']) cur[s] = binsOf(cand[s], RES[s]);
const rep = { tag, kept: kept.length, cells4: K4.length, cover: M, in_triangles: intri.filter(Boolean).length, comps: comps.map((c) => c.length), candidate_bins: Object.fromEntries(Object.entries(cur).map(([k, v]) => [k, v.size])) };
console.log('stage2/3', JSON.stringify(rep), el());
// stage 4
function morton(i, j, k) { let r = 0n; for (let bit = 0; bit < 12; bit++) r |= (BigInt((i >> bit) & 1) << BigInt(3 * bit + 2)) | (BigInt((j >> bit) & 1) << BigInt(3 * bit + 1)) | (BigInt((k >> bit) & 1) << BigInt(3 * bit)); return r; }
const unkey = (key) => [Math.floor(key / (8192 * 8192)), Math.floor(key / 8192) % 8192, key % 8192];
const S = npy(DIR + 'slot/nsteps.npy'); const nsteps = Number(S.arr[0]); const steps = [];
for (let st = 0; st < nsteps; st++) {
  const a = npy(DIR + `slot/a${st}.npy`).str, b = npy(DIR + `slot/b${st}.npy`).str;
  const rem = npy(DIR + `slot/rem${st}.npy`).arr, wa = npy(DIR + `slot/wa${st}.npy`).arr, wl = npy(DIR + `slot/wl${st}.npy`).arr, wk = npy(DIR + `slot/wk${st}.npy`).arr;
  const nrem = rem.length / 3; const remKeys = []; let allCur = true;
  for (let r = 0; r < nrem; r++) { const k = binKey(Number(rem[3 * r]), Number(rem[3 * r + 1]), Number(rem[3 * r + 2])); remKeys.push(k); if (!cur[a].has(k)) allCur = false; }
  check(`stage4 step ${st} ${a}<-${b}: removed bins are current and distinct`, allCur && new Set(remKeys).size === nrem);
  // Morton codes of current b bins, sorted
  const mb = [...cur[b]].map((k) => { const [i, j, kk] = unkey(k); return morton(i, j, kk); }).sort((x, y) => (x < y ? -1 : x > y ? 1 : 0));
  const countIn = (lo, hi) => { let l = 0, h = mb.length; while (l < h) { const m = (l + h) >> 1; if (mb[m] < lo) l = m + 1; else h = m; } const s = l; l = s; h = mb.length; while (l < h) { const m = (l + h) >> 1; if (mb[m] <= hi) l = m + 1; else h = m; } return l - s; };
  const perRem = Array.from({ length: nrem }, () => []);
  for (let w = 0; w < wa.length; w++) { const lvl = Number(wl[w]); const lo = morton(Number(wk[3 * w]) << lvl, Number(wk[3 * w + 1]) << lvl, Number(wk[3 * w + 2]) << lvl); const hi = lo + (1n << BigInt(3 * lvl)) - 1n; perRem[Number(wa[w])].push([lo, hi]); }
  let covOK = true, disjOK = true;
  for (let r = 0; r < nrem; r++) {
    const rs = perRem[r].sort((x, y) => (x[0] < y[0] ? -1 : x[0] > y[0] ? 1 : 0)); let tot = 0;
    for (let q = 0; q < rs.length; q++) { if (q > 0 && rs[q][0] <= rs[q - 1][1]) disjOK = false; tot += countIn(rs[q][0], rs[q][1]); }
    if (tot !== mb.length) covOK = false;
  }
  check(`stage4 step ${st}: witness ranges pairwise disjoint`, disjOK); check(`stage4 step ${st}: witnesses cover all ${mb.length} current bins of ${b} for each of ${nrem} removed bins`, covOK);
  for (const k of remKeys) cur[a].delete(k);
  steps.push({ st, a, b, removed: nrem, witnesses: wa.length, cover_b: mb.length });
}
for (const s of ['2', '9', '13', '4']) { const F = npy(DIR + `slot/final_${s}.npy`).arr; const fs2 = new Set(); for (let r = 0; r < F.length / 3; r++) fs2.add(binKey(Number(F[3 * r]), Number(F[3 * r + 1]), Number(F[3 * r + 2]))); check(`stage4: final bins of ${s} == replayed current set`, fs2.size === cur[s].size && [...fs2].every((k) => cur[s].has(k)), `${fs2.size} vs ${cur[s].size}`); }
rep.steps = steps; rep.final = Object.fromEntries(Object.entries(cur).map(([k, v]) => [k, v.size])); rep.nChecks = nChecks; rep.nFail = nFail; rep.fails = fails; rep.time = el();
fs.writeFileSync(new URL(`./out/slotcombi_${tag}.json`, import.meta.url), JSON.stringify(rep, null, 1));
console.log('stage4', JSON.stringify(steps), 'final', JSON.stringify(rep.final));
console.log(`slotcombi ${tag}: ${nChecks} checks, ${nFail} failures, ${el()}`);
process.exit(nFail ? 1 : 0);
