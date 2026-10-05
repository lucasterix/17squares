// Rationale rohe Paarpolynome und unabhängige gemeinsame Linearkombination.
const fs=require('fs'),crypto=require('crypto');
const {R,Z,HALF}=require('./poly_math.js');
const {checkPair,ZV}=require('./verify_projection_chain.js');
function assert(x,m){if(!x)throw Error(m)}
function sha(p){return crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}
function verify(source,rec){
 const raw=source.pose_outer_bounds.map(b=>b.map(a=>a.map(v=>new R(v)))),seen=new Set(),linear=new Map();let rhs=Z;
 function put(i,axis,v){let key=i+':'+axis;linear.set(key,(linear.get(key)||Z).add(v));}
 function checkIndex(i){assert(Number.isInteger(i)&&i>=0&&i<raw.length,'pose');seen.add(i);let b=raw[i];assert(b.length===3&&b.every(a=>a.length===2&&a[0].cmp(a[1])<=0)&&b[2].every(t=>t.abs().cmp(HALF)<0)&&(b[2][0].cmp(Z)>=0||b[2][1].cmp(Z)<=0),'whole pose bounds');}
 assert(rec.rows.length>0,'nonempty combination');
 for(let row of rec.rows){let w=new R(row.weight),b=new R(row.lower);assert(w.cmp(Z)>0,'positive multiplier');rhs=rhs.add(w.mul(b));
  if(row.kind==='box'){checkIndex(row.pose);assert(Number.isInteger(row.axis)&&[0,1].includes(row.axis)&&[1,-1].includes(row.sign),'box axis/sign');assert(b.cmp(raw[row.pose][row.axis][row.sign<0?1:0].mul(row.sign))===0,'box lower');put(row.pose,row.axis,w.mul(row.sign));}
  else{assert(row.kind==='pair'&&row.poses.length===2&&row.poses[0]!==row.poses[1]&&Number.isInteger(row.projection)&&row.projection>=0&&row.projection<ZV.length,'pair row');let [i,j]=row.poses;checkIndex(i);checkIndex(j);checkPair(raw[i],raw[j],row.projection,b,row.proof);for(let axis=0;axis<2;axis++){let a=w.mul(ZV[row.projection][axis]);put(i,axis,a.neg());put(j,axis,a);}}
 }
 let maximum=Z;for(let [key,a]of linear){let [i,axis]=key.split(':').map(Number);maximum=maximum.add(a.mul(raw[i][axis][a.cmp(Z)>=0?1:0]));}
 let margin=rhs.add(maximum.neg());assert(margin.cmp(Z)>0&&margin.str()===rec.contradiction_margin,'strict rational contradiction');assert([...seen].sort((a,b)=>a-b).join(',')===rec.poses.join(','),'used poses');
 return margin;
}
function verifyGroup(source,d){
 let seen=new Set(),outer=[];assert(d.groups.length>0,'nonempty groups');
 for(let g of d.groups){assert(g.poses.length>0&&new Set(g.poses).size===g.poses.length,'group members');let box=null;
  for(let i of g.poses){assert(Number.isInteger(i)&&i>=0&&i<source.pose_outer_bounds.length&&!seen.has(i),'disjoint pose groups');seen.add(i);let b=source.pose_outer_bounds[i].map(a=>a.map(v=>new R(v)));if(box===null)box=b;else box=box.map((a,k)=>[a[0].cmp(b[k][0])<=0?a[0]:b[k][0],a[1].cmp(b[k][1])>=0?a[1]:b[k][1]]);assert(source.pose_pieces[i].length>0,'nonempty whole pose');for(let part of source.pose_pieces[i])for(let k=0;k<3;k++){let lo=new R(part[k][0]),hi=new R(part[k][1]);assert(b[k][0].cmp(lo)<=0&&lo.cmp(hi)<=0&&hi.cmp(b[k][1])<=0,'whole pose pieces');}}
  assert(JSON.stringify(box.map(a=>a.map(v=>v.str())))===JSON.stringify(g.outer_bounds),'exact joint group hull');outer.push(g.outer_bounds);
 }
 verify({pose_outer_bounds:outer},d.proof);let combinations=1n;for(let i of d.proof.poses)combinations*=BigInt(d.groups[i].poses.length);assert(Number.isSafeInteger(d.forbidden_combinations)&&combinations===BigInt(d.forbidden_combinations),'joint group combinations');
}
if(require.main===module){
 let start=process.cpuUsage(),path=process.argv[2],d=JSON.parse(fs.readFileSync(path));assert(d.whole_test_node_closed===false&&sha(d.domains)===d.domains_sha256,'scope/source binding');let source=JSON.parse(fs.readFileSync(d.domains)),status,cards;
 if(d.type==='joint_rational_projection_farkas_collection_v1'){for(let rec of d.cards)verify(source,rec);status='PASS_EXACT_LOCAL_JOINT_PROJECTION_FARKAS';cards=d.cards.length;}
 else{assert(d.type==='grouped_joint_rational_projection_farkas_v1','joint certificate type');verifyGroup(source,d);status='PASS_EXACT_GROUPED_JOINT_PROJECTION_FARKAS';cards=1;}
 let cpu=process.cpuUsage(start),out={status,certificate_sha256:sha(path),cards,cpu_seconds:(cpu.user+cpu.system)/1e6,whole_test_node_closed:false};fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
}
module.exports={verify,verifyGroup};
