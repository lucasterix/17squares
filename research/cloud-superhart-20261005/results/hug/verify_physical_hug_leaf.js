// Unabhängiger JS-Blattprüfer 'physisches Hug-Blatt' (Cloud-Lauf 06.10.2026; Beweis HUG_PHYSISCHES_BLATT_BEWEIS.md).
// Gleiche Prüfungen wie verify_physical_hug_leaf.py, eigene exakte Bruchrechnung (BigInt) und eigene Fallaufzählung:
//  Struktur des Knotens, vollständige Fallliste (Wandzahl-Matrizen ohne D4-Quotient), Profil P_m(N) je Zertifikat,
//  PASS und Abgleich der Profilprüfer-Berichte (Python, JS) samt SHA-256.
// usage: node verify_physical_hug_leaf.js NODE.json CHAIN.json MANIFEST.json OUT.json
const fs = require('fs'), path = require('path'), crypto = require('crypto')
const need = (v, s) => { if (!v) throw Error(s) }
const abs = a => a < 0n ? -a : a
function gcd(a, b) { a = abs(a); b = abs(b); while (b) [a, b] = [b, a % b]; return a }
function q(a, b = 1n) { a = BigInt(a); b = BigInt(b); need(b !== 0n, 'Nenner'); if (b < 0n) { a = -a; b = -b } const g = gcd(a, b) || 1n; return [a / g, b / g] }
function p(s) { const t = String(s).split('/'); return q(t[0], t[1] || 1) }
const sub = (a, b) => q(a[0] * b[1] - b[0] * a[1], a[1] * b[1])
const le = (a, b) => a[0] * b[1] <= b[0] * a[1]
const eq = (a, b) => a[0] === b[0] && a[1] === b[1]
const str = a => a[1] === 1n ? String(a[0]) : a[0] + '/' + a[1]
const T = q(4675530093604551n, 10n ** 15n), D = q(4, 5), W6 = q(6, 5), Z = q(0), F45 = q(4, 5)
const rot = b => [sub(T, b[3]), sub(T, b[2]), b[0], b[1]]
function eight(b) { const pos = []; let c = b; for (let i = 0; i < 4; i++) { pos.push(c); c = rot(c) } return pos.map(x => [x, 1]).concat(pos.map(x => [[sub(T, x[1]), sub(T, x[0]), x[2], x[3]], -1])) }
const canon = ps => ps.map(([b, s]) => b.map(str).join(',') + '|' + s).sort()
const [nodeF, chainF, manF, outF] = process.argv.slice(2, 6)
const node = JSON.parse(fs.readFileSync(nodeF, 'utf8')), chain = JSON.parse(fs.readFileSync(chainF, 'utf8')).full
const man = JSON.parse(fs.readFileSync(manF, 'utf8')), base = path.dirname(path.resolve(manF))
for (const c of node) need(JSON.stringify((c.signs || [1]).map(Number)) === '[1]', 'Vorzeichenmenge ' + c.name)
const corners = node.filter(c => c.name.startsWith('corner')), hugs = node.filter(c => c.name.startsWith('hug')), mids = node.filter(c => c.name.startsWith('mid'))
const ints = node.filter(c => !(c.name.startsWith('corner') || c.name.startsWith('hug') || c.name.startsWith('mid')))
need(corners.length === 1 && Number(corners[0].n) === 3, 'Eckklasse')
need(hugs.length === 1 && Number(hugs[0].n) === 1 && (hugs[0].name === 'hugL' || hugs[0].name === 'hugR'), 'Hug')
need(mids.length > 0 && new Set(mids.map(m => m.name)).size === mids.length, 'Mid-Klassen')
need(ints.every(c => c.name.startsWith('int')), 'int-Klassen')
need(node.reduce((z, c) => z + Number(c.n), 0) === 17, '17 Quadrate')
const corner = corners[0], hug = hugs[0]
const cb = corner.box.map(p); need(le(Z, cb[0]) && le(cb[0], cb[1]) && le(cb[1], D) && le(Z, cb[2]) && le(cb[2], cb[3]) && le(cb[3], D), 'Eck-Box')
const hb = hug.box.map(p); let X, cap
if (hug.name === 'hugL') { need(le(F45, hb[0]) && le(hb[0], hb[1]) && le(hb[1], W6) && le(Z, hb[2]) && le(hb[2], hb[3]) && le(hb[3], D), 'hugL-Box'); X = 0; cap = [2, 2, 2, 3] }
else { need(le(sub(T, W6), hb[0]) && le(hb[0], hb[1]) && le(hb[1], sub(T, F45)) && le(Z, hb[2]) && le(hb[2], hb[3]) && le(hb[3], D), 'hugR-Box'); X = 1; cap = [2, 3, 2, 2] }
for (const m of mids) { const b = m.box.map(p); need(eq(b[0], W6) && eq(b[1], sub(T, W6)) && eq(b[2], Z) && eq(b[3], D), 'Mid-Box ' + m.name) }
const crange = c => [str(p(chain[Number(c.k0)][0])), str(p(chain[Number(c.k1) - 1][1]))]
const zones = [[Z, D, Z, D], [sub(T, D), T, Z, D], [sub(T, D), T, sub(T, D), T], [Z, D, sub(T, D), T]]
const walls = [[W6, sub(T, W6), Z, D]]; for (let i = 0; i < 3; i++) walls.push(rot(walls[walls.length - 1]))
const names = mids.map(m => m.name)
// eigene Fallaufzählung: rekursiv über Mid-Klassen und Wände mit Restkapazität
const expected = new Set()
function rowVecs(n) { const out = []; for (let a = 0; a <= cap[0]; a++) for (let b = 0; b <= cap[1]; b++) for (let c = 0; c <= cap[2]; c++) for (let d = 0; d <= cap[3]; d++) if (a + b + c + d === n) out.push([a, b, c, d]); return out }
function rec(j, acc, used) {
  if (j === mids.length) { expected.add(JSON.stringify(acc)); return }
  for (const v of rowVecs(Number(mids[j].n))) { if (v.every((x, k) => used[k] + x <= cap[k])) rec(j + 1, acc.concat([v]), used.map((u, k) => u + v[k])) }
}
rec(0, [], [0, 0, 0, 0])
const seen = new Set(), res = []
for (const cs of man.cases) {
  need(JSON.stringify(Object.keys(cs.counts).sort()) === JSON.stringify([...names].sort()), 'Mid-Klassen im Fall')
  const key = JSON.stringify(names.map(nm => cs.counts[nm].map(Number)))
  need(!seen.has(key), 'doppelter Fall ' + key); seen.add(key)
  const raw = fs.readFileSync(path.join(base, cs.cert)), sha = crypto.createHash('sha256').update(raw).digest('hex')
  const cert = JSON.parse(raw.toString('utf8'))
  need(cert.type === 'physical_profile_v1', 'Typ')
  const wc = cert.source_node.wall_counts
  need(JSON.stringify(Object.keys(wc).sort()) === JSON.stringify([...names].sort()) && names.every(nm => wc[nm].map(Number).join(',') === cs.counts[nm].map(Number).join(',')), 'Wandzahlen des Zertifikats ' + key)
  const exp = []
  for (const c of ints) exp.push(JSON.stringify([canon(eight(c.box.map(p))), crange(c), Number(c.n)]))
  zones.forEach((z, k) => { if (k !== X) exp.push(JSON.stringify([canon([[z, 1], [z, -1]]), crange(corner), 1])) })
  exp.push(JSON.stringify([canon([[hb, 1]]), crange(hug), 1]))
  for (const m of mids) walls.forEach((w, k) => { const n = Number(cs.counts[m.name][k]); if (n) exp.push(JSON.stringify([canon([[w, 1], [w, -1]]), crange(m), n])) })
  need(cert.classes.length === cert.profile.length, 'Profil-Länge')
  const got = cert.classes.map((cl, j) => JSON.stringify([canon(cl.pieces.map(pc => [pc.box.map(p), Number(pc.sign)])), [str(p(cl.chain_start)), str(p(cl.chain_end))], Number(cert.profile[j])]))
  need(JSON.stringify(got.sort()) === JSON.stringify(exp.sort()), 'Profil weicht ab ' + key)
  const py = JSON.parse(fs.readFileSync(path.join(base, cs.py), 'utf8')), js = JSON.parse(fs.readFileSync(path.join(base, cs.js), 'utf8'))
  need(py.status === 'PASS' && js.status === 'PASS', 'Prüferstatus ' + key)
  need(py.certificate_sha256 === sha && js.certificate_sha256 === sha, 'SHA-256 ' + key)
  need(String(py.surplus) === String(js.surplus) && JSON.stringify(py.classes.map(c => String(c.gamma))) === JSON.stringify(js.class_minima.map(String)), 'PY/JS-Abgleich ' + key)
  res.push({ counts: cs.counts, certificate: cs.cert, sha256: sha, surplus: String(js.surplus) })
}
need(seen.size === expected.size && [...seen].every(k => expected.has(k)), 'Fallliste unvollständig/fremd: ' + seen.size + ' von ' + expected.size)
const out = { status: 'PASS', node_classes: nodeF, hug: hug.name, capacity: cap, mid_classes: names, cases: res.length, certificates: res }
fs.writeFileSync(outF, JSON.stringify(out, null, 2)); console.log(JSON.stringify({ status: out.status, cases: out.cases }))
