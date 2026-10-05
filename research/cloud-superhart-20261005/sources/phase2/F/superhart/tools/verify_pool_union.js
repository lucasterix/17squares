// Unabhängige endliche Vereinigung; die Geometrie steckt in den einzelnen Prüfpaketen.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),S=process.env.S;
const file=process.argv[2],d=JSON.parse(fs.readFileSync(file));
function read(p){return JSON.parse(fs.readFileSync(path.join(S,p)))}
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(path.join(S,p))).digest('hex')}
function assert(ok,msg){if(!ok)throw Error(msg)}
assert(d.type==='diagnostic_union_of_exact_partial_lists_v1','type');
const union=new Set();
let reference=null;
for(const item of d.packages){
 assert(sha(item.path)===item.sha256&&sha(item.verifier)===item.verifier_sha256,'hash');
 const p=read(item.path),v=read(item.verifier);
 assert(v.status==='PASS_BIGINT_PARTIAL_MULTI_PROFILE_COVER'&&v.package_sha256===item.sha256,'unchecked package');
 assert(p.pilot_index===d.pilot_index&&p.source_node===d.source_node&&p.fam===d.fam&&p.V===d.V,'parent');
 const signature=JSON.stringify([p.parent_classes,p.enumeration,p.groups.map(g=>g.map(i=>[p.band_classes[i].box,p.band_classes[i].k0,p.band_classes[i].k1]))]);
 if(reference===null)reference=signature;else assert(reference===signature,'different index domains');
 for(const i of p.covered_indices)union.add(i);
}
const ids=Array.from(union).sort((a,b)=>a-b);
assert(JSON.stringify(ids)===JSON.stringify(d.covered_indices),'union');
assert(ids.length===d.covered&&d.V-ids.length===d.remaining&&d.full_node_closed===(ids.length===d.V),'counts');
const out={status:'PASS_EXACT_PARTIAL_LIST_UNION',union_sha256:crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex'),V:d.V,covered:ids.length,remaining:d.remaining,full_node_closed:d.full_node_closed};
fs.writeFileSync(file.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));
console.log(JSON.stringify(out));
