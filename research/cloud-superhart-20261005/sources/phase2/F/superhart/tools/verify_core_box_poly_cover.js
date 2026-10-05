const fs=require('fs'),crypto=require('crypto'),cp=require('child_process');
const {R}=require('./poly_math.js'),core=require('./verify_tilt_core_cavity.js'),prop=require('./verify_core_box_propagation.js');
function assert(v,m){if(!v)throw Error(m)}
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
function verify(path){
 let raw=fs.readFileSync(path),d=JSON.parse(raw);
 assert(d.type==='core_box_poly_cover_v1'&&d.T==='4675530093604551/1000000000000000'&&JSON.stringify(d.labels)===JSON.stringify(Array.from({length:d.n},(_,i)=>i)),'scope');
 for(let key of ['box_certificate','polynomial_certificate'])assert(sha(d[key])===d[key+'_sha256'],'part binding');
 let c=JSON.parse(fs.readFileSync(d.box_certificate)),r=prop.verify(d.box_certificate),parent=core.boxes(d),B=core.boxes(c);
 assert(c.n===d.n&&B.every((box,i)=>box.every((axis,k)=>axis.every((v,j)=>v.cmp(parent[i][k][j])===0)))&&!r.chart_closed,'parent geometry');
 let remaining=c.remaining_boxes.map(b=>b.map(axis=>axis.map(v=>new R(v)))),p=JSON.parse(fs.readFileSync(d.polynomial_certificate));
 assert(!p.class_pose_cover&&p.n===d.n&&JSON.stringify(p.labels)===JSON.stringify(d.labels)&&JSON.stringify(p.wall_contacts||[])===JSON.stringify(d.wall_contacts||[])&&JSON.stringify(c.wall_contacts||[])===JSON.stringify(d.wall_contacts||[]),'polynomial hypotheses');
 let inner=core.boxes(p);
 assert(remaining.every((box,i)=>box.every((axis,k)=>inner[i][k][0].cmp(axis[0])<=0&&axis[1].cmp(inner[i][k][1])<=0)),'complete residual containment');
 let q=cp.spawnSync('/opt/homebrew/bin/node',['tools/verify_poly_chart.js',d.polynomial_certificate],{encoding:'utf8',maxBuffer:1024*1024});assert(q.status===0,q.stderr);
 let pv=JSON.parse(q.stdout);assert(pv.certificate_sha256===d.polynomial_certificate_sha256&&pv.chart_closed&&pv.open_leaves===0&&d.chart_closed&&d.open_leaves===0,'residual closure');
 return {status:'PASS_EXACT_CLOSED_CORE_BOX_POLY_COVER',certificate_sha256:crypto.createHash('sha256').update(raw).digest('hex'),n:d.n,chart_closed:true,open_leaves:0,closed_leaves:pv.closed_leaves,contact_restricted:!!(d.wall_contacts||[]).length,full_test_node_closed:false};
}
module.exports={verify};
if(require.main===module){let path=process.argv[2],out=verify(path);fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out))}
