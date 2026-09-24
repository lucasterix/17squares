'use strict';
// smoke/positive control for capacity_v1: E1V (exact rational E1-derived packing at V, Team B lp-branch file)
// seven tilted squares as obstacles; the ten remaining ACTUAL axis squares must fit, so every bound must be >= 10.
const fs = require('fs'), path = require('path');
const CAP = require('../lib/capacity_v1.js');
const fr = s => { const [a, b] = String(s).split('/'); return b ? Number(a) / Number(b) : Number(a); };
const d = JSON.parse(fs.readFileSync(path.join(__dirname, '../../../20260922-01/lp-branch/e1_rational_at_V.json'), 'utf8'));
const L = fr(d.L);
const sq = d.squares.map(s => [fr(s.x), fr(s.y), Math.atan2(fr(s.sin), fr(s.cos))]);
const S = [0, 3, 4, 5, 7, 8, 13];
const obs = S.map(i => sq[i]);
const t0 = Date.now();
const out = {};
for (const b of [1, 64 / 65, 0.923]) out[b] = CAP.capacity(obs, L, b, 8);
// no obstacles at U: axis capacity of the empty container
out.empty = CAP.capacity([], 4.6755, 1, 8);
// the ten axis centres must lie in the available region (b = 1)
const R = obs.map(o => CAP.forbiddenRegion(o, 1, 0));
const inside = sq.filter((_, i) => !S.includes(i)).map(([x, y]) => R.every(r => !r.rows.every(([a, c, h]) => a * x + c * y < h)));
console.log(JSON.stringify({ L, results: Object.fromEntries(Object.entries(out).map(([k, v]) => [k, { xsum_min: v.xsum_min, ysum_min: v.ysum_min, flow_min: v.flow_min, xsums: v.xsums, ysums: v.ysums }])), axis_centres_available: inside, ms: Date.now() - t0 }));
