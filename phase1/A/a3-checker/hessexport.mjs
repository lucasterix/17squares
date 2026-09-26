// export own Hessian enclosures (signed lo/hi, 2^-60 grid) at a given r for the float FD validation
import fs from 'node:fs';
import { parseQ } from './klib.mjs';
import { rowBounds, allRows } from './hessbound.mjs';
const r = parseQ(process.argv[2]); const out = {};
for (const id of allRows()) out[id] = rowBounds(id, r, 60).map((e) => ({ a: e.a, b: e.b, lo: Number(e.lo) / 2 ** 60, hi: Number(e.hi) / 2 ** 60, W: Number(e.W) / 2 ** 60 }));
fs.writeFileSync(new URL(`./out/hess_own_${process.argv[2].replace('/', '_')}.json`, import.meta.url), JSON.stringify(out));
console.log('rows', Object.keys(out).length);
