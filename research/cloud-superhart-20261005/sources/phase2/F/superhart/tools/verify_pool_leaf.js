// BigInt-Prüfung der gesamten virtuellen Bandzählung und der behaupteten Teilliste.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),S=process.env.S;
const f=process.argv[2],d=JSON.parse(fs.readFileSync(f));
function read(p){return JSON.parse(fs.readFileSync(path.join(S,p)))}
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(path.join(S,p))).digest('hex')}
function assert(c,m){if(!c)throw Error(m)}
function excludes(charge,budget){return charge>budget}
assert(!excludes(0n,0n)&&excludes(1n,0n),'non-strict exclusion');
function rat(s){let a=String(s).split('/');return [BigInt(a[0]),a.length===1?1n:BigInt(a[1])]}
function eq(a,b){a=rat(a);b=rat(b);return a[0]*b[1]===b[0]*a[1]}
function endpoint(k){return k===2486?'20711/50000':k+'/6000'}
assert(d.type==='partial_multi_profile_cover_v1','type');assert(sha(d.certificate)===d.certificate_sha256,'cert hash');assert(sha(d.js_input)===d.js_input_sha256,'JS input hash');const c=read(d.certificate),v=read(d.python),j=read(d.js),cj=read(d.js_input);
assert(sha(d.source_snapshot)===d.source_snapshot_sha256,'parent snapshot hash');const source=read(d.source_snapshot).pilots[d.pilot_index];assert(source.node===d.source_node&&source.fam===d.fam&&source.tree_sha256===d.source_tree_sha256,'parent identity');assert(JSON.stringify(source.classes)===JSON.stringify(d.parent_classes),'parent classes differ');
assert(v.status==='PASS'&&j.status==='PASS','geometric checks');assert(v.certificate_sha256===d.certificate_sha256&&j.certificate_sha256===d.js_input_sha256,'output binding');assert(eq(c.target,'4675530093604551/1000000000000000'),'target');assert(cj.normalized_target===c.target,'normalized target');delete cj.normalized_target;assert(JSON.stringify(cj)===JSON.stringify(c),'JS source differs');
const gamma=d.gamma.map(BigInt),M=BigInt(d.budget_units);assert(M===BigInt(c.budget_units)&&M===BigInt(v.budget_units),'budget');assert(gamma.length===c.classes.length,'gamma count');for(let i=0;i<gamma.length;i++)assert(gamma[i]===BigInt(v.classes[i].gamma)&&gamma[i]===BigInt(j.class_minima[i]),'gamma mismatch');
let seen=new Set();assert(d.parent_classes.reduce((s,c)=>s+c.n,0)===17,'parent total');
for(let k=0;k<d.groups.length;k++){
 const orig=d.parent_classes[k],g=d.groups[k];let cursor=orig.k0;
 for(const i of g){assert(!seen.has(i),'duplicate band');seen.add(i);const cl=d.band_classes[i],cc=c.classes[i];assert(cl.k0===cursor&&cl.k1>cl.k0,'gap or invalid chain');for(let b=0;b<4;b++)assert(eq(cl.box[b],orig.box[b])&&eq(cc.box[b],orig.box[b]),'box');assert(eq(cc.chain_start,endpoint(cl.k0))&&eq(cc.chain_end,endpoint(cl.k1)),'chain certificate');cursor=cl.k1}
 assert(cursor===orig.k1,'parent not covered');
}
assert(seen.size===gamma.length,'missing band');
function* comp(n,m,p=[]){if(m===1){yield p.concat([n]);return}for(let i=0;i<=n;i++)yield*comp(n-i,m-1,p.concat([i]))}
const per=d.groups.map((g,k)=>Array.from(comp(d.parent_classes[k].n,g.length),v=>v.reduce((s,n,i)=>s+BigInt(n)*gamma[g[i]],0n)));
let index=0,found=[],min=null;
function visit(k,charge){if(k===per.length){if(excludes(charge,M)){found.push(index);let x=charge-M;min=min===null||x<min?x:min}index++;return}for(const x of per[k])visit(k+1,charge+x)}
visit(0,0n);assert(index===d.V,'cardinality');assert(JSON.stringify(found)===JSON.stringify(d.covered_indices),'overcoverage or missing claimed vector');assert(found.length===d.covered&&index-found.length===d.remaining,'counts');assert(d.full_node_closed===(found.length===index),'false full closure');assert((min===null?null:min.toString())===(d.min_claimed_surplus===null?null:String(d.min_claimed_surplus)),'surplus');
const packageSha=crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const out={status:'PASS_BIGINT_PARTIAL_MULTI_PROFILE_COVER',package_sha256:packageSha,certificate_sha256:d.certificate_sha256,V:index,covered:found.length,remaining:index-found.length,full_node_closed:found.length===index,min_surplus:min===null?null:min.toString()};fs.writeFileSync(f.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
