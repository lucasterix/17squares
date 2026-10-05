const fs=require('fs'),crypto=require('crypto'),cp=require('child_process');
const math=require('./tied_tree_math.js');
function assert(v,m){if(!v)throw Error(m)}
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
function verify(path,outerCache=new Map()){
 const raw=fs.readFileSync(path),d=JSON.parse(raw);
 assert(d.type==='tied_partial_subtree_v1'&&sha(d.original_source_snapshot)===d.original_source_sha256,'source binding');
 const original=JSON.parse(fs.readFileSync(d.original_source_snapshot));
 const classes=d.original_source_kind==='root_case'?math.rootCase(original,d.original_root_case_index):original.nodes[d.original_node_id].classes;
 assert(JSON.stringify(classes)===JSON.stringify(d.nodes.r.classes),'original node');
 let closed=[],opened=[],visited=new Set(),reports={};
 function walk(id){
  assert(!visited.has(id),'tree cycle');visited.add(id);
  const node=d.nodes[id];assert(node&&node.id===id&&node.classes.reduce((s,c)=>s+c.n,0)===17,'node');
  if(node.status==='pending'){opened.push(id);return}
  if(node.status==='split'){
   const children=math.split(node.classes,node.split);
   assert(JSON.stringify(node.children)===JSON.stringify(children.map((_,j)=>id+'.'+j)),'complete count children');
   for(let j=0;j<children.length;j++){let child=id+'.'+j;assert(d.nodes[child]&&math.equal(d.nodes[child].classes,children[j]),'child classes');walk(child)}return;
  }
  let report;
  if(node.status==='empty'){
   const proof=math.empty(node.classes);assert(proof!==null,'geometric empty class');
   report={status:'PASS_EXACT_WALL_EMPTY_CLASS',whole_node_closed:true,proof};
  }else if(node.status==='excluded_lp'){
   const t=node.verified_subtree;assert(sha(t.file)===t.sha256,'charge subtree SHA');
   const small=JSON.parse(fs.readFileSync(t.file));assert(math.equal(small.nodes.r.classes,node.classes),'charge leaf classes');
   report=require('./verify_charge_profile_subtree.js').verify(t.file);assert(report.whole_original_node_closed,'charge leaf');
  }else{
   assert(node.status==='closed_exact_geom'&&sha(node.certificate.file)===node.certificate.sha256,'geometric leaf');
   const cov=JSON.parse(fs.readFileSync(node.certificate.file));
   if(cov.type==='profile_monotone_cover_v1'){
    assert(math.equal(cov.classes,node.classes),'monotone leaf classes');
    report=require('./verify_profile_monotone_cover.js').verify(node.certificate.file,outerCache);
   }else{
    const src=JSON.parse(fs.readFileSync(cov.domains));assert(math.equal(src.original_classes||src.classes,node.classes),'leaf class permutation');
    const q=cp.spawnSync('/opt/homebrew/bin/node',['tools/verify_tied_projection_cover.js',node.certificate.file],{encoding:'utf8',maxBuffer:1024*1024});assert(q.status===0,q.stderr);report=JSON.parse(q.stdout);
   }
   assert(report.whole_node_closed&&report.certificate_sha256===node.certificate.sha256,'whole leaf cover');
  }
  closed.push(id);reports[id]=report;
 }
 walk('r');assert(visited.size===Object.keys(d.nodes).length&&d.whole_original_node_closed===(opened.length===0),'whole subtree claim');
 return {status:'PASS_EXACT_'+(opened.length?'PARTIAL':'CLOSED')+'_GEOMETRIC_SUBTREE',certificate_sha256:crypto.createHash('sha256').update(raw).digest('hex'),original_node_id:d.original_node_id,closed_leaves:closed,open_nodes:opened,whole_original_node_closed:opened.length===0,leaf_reports:reports,structure_replay:'independent JavaScript ordinary q/a/x/y/t replay PASS'};
}
module.exports={verify};if(require.main===module){let path=process.argv[2],r=verify(path);fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(r,null,2));console.log(JSON.stringify({status:r.status,certificate_sha256:r.certificate_sha256,closed_leaves:r.closed_leaves.length,open_nodes:r.open_nodes.length,whole_original_node_closed:r.whole_original_node_closed}))}
