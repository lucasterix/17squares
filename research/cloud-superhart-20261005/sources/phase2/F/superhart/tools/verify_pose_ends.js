// Unabhängige BigInt-Komposition. Quellposegültigkeit ist eine explizite Voraussetzung.
const fs=require('fs'),crypto=require('crypto'),{R,choose}=require('./poly_math.js');
const need=(b,m)=>{if(!b)throw Error(m)},sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const min=(a,b)=>a.cmp(b)<=0?a:b,max=(a,b)=>a.cmp(b)>=0?a:b,sub=(a,b)=>a.add(b.neg());
const div=(a,b)=>new R(a.n*b.d,a.d*b.n),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const file=process.argv[2],d=JSON.parse(fs.readFileSync(file)),meta=d.end_refinement;
need(d.type==='fixed_hug_pose_assignment_end_refined_numerical_v1'&&d.whole_test_node_closed===false,'conditional scope');
need(sha(meta.source)===meta.source_sha256&&sha(meta.marker_certificate)===meta.marker_certificate_sha256,'source binding');
const source=JSON.parse(fs.readFileSync(meta.source));need(eq(source.pose_classes,d.pose_classes)&&eq(source.class_counts,[3,1,6,4,3]),'source inventory');
const tables=[];
for(const dep of meta.corner_certificates){
 need(sha(dep.certificate)===dep.sha256,'corner certificate binding');const cert=JSON.parse(fs.readFileSync(dep.certificate));
 for(const kind of ['python','js']){
  const p=dep.certificate.replace('.json','_'+kind+'_verify.json'),r=JSON.parse(fs.readFileSync(p));
  need(r.status==='PASS_EXACT_FULL_CORNER_BAND'&&r.sha256===dep.sha256&&['lo','hi','radius'].every(k=>r[k]===cert[k]),'prechecked corner component');
 }
 tables.push({lo:new R(cert.lo),hi:new R(cert.hi),radius:new R(cert.radius)});
}
function radius(lo,hi){
 if(lo.cmp(hi)===0)return tables.filter(t=>t.lo.cmp(lo)<=0&&hi.cmp(t.hi)<=0).map(t=>t.radius).reduce(max);
 const cuts=[lo,hi];for(const t of tables)for(const x of [t.lo,t.hi])if(lo.cmp(x)<0&&x.cmp(hi)<0)cuts.push(x);
 const unique=[...new Map(cuts.map(x=>[x.str(),x])).values()].sort((a,b)=>a.cmp(b)),values=[];
 for(let i=0;i+1<unique.length;i++){
  const active=tables.filter(t=>t.lo.cmp(unique[i])<=0&&unique[i+1].cmp(t.hi)<=0);need(active.length>0,'angle coverage');values.push(active.map(t=>t.radius).reduce(max));
 }
 return values.reduce(min);
}
function qlower(lo,hi){
 const co=[5,-7,20,-17,5].map(x=>new R(x)),delta=sub(hi,lo),shift=[];
 for(let j=0;j<=4;j++){
  let a=new R(0);for(let k=j;k<=4;k++)a=a.add(co[k].mul(choose(k,j)).mul(lo.pow(k-j)).mul(delta.pow(j)));shift.push(a);
 }
 const bern=[];for(let i=0;i<=4;i++){
  let a=new R(0);for(let j=0;j<=i;j++)a=a.add(shift[j].mul(new R(choose(i,j),choose(4,j))));bern.push(a);
 }
 const lower=div(bern.reduce(min),sub(new R(1),lo.pow(4)).mul(10)).add(new R(-1,1000000000000));
 need(lower.cmp(0)>0,'positive potential bound');return lower;
}
const T=new R('4675530093604551/1000000000000000'),SITE=new R('999999999/1000000000'),D=new R('4/5');
const allparts=[],outer=[],empty=[],changes=[];
for(let i=0;i<source.pose_classes.length;i++){
 const ci=source.pose_classes[i][0],parts=[];
 for(const encoded of source.pose_pieces[i]){
  const b=encoded.map(ax=>ax.map(x=>new R(x)));
  if(ci===2){
   const role=source.pose_roles[i],wallchecks=[b[1][1].cmp(D)<=0,b[0][0].cmp(sub(T,D))>=0,b[1][0].cmp(sub(T,D))>=0,b[0][1].cmp(D)<=0];
   need(role>=0&&role<4&&wallchecks[role]&&wallchecks.filter(Boolean).length===1,'physical wall binding');
   const [a,z]=b[2],lo=a.mul(z).cmp(0)>0?min(a.abs(),z.abs()):new R(0),hi=max(a.abs(),z.abs());
   const r=radius(lo,hi),end=SITE.add(qlower(lo,hi)),left=[0,3].includes(role)?end:max(r,end),right=max(r,end),axis=role%2;
   b[axis]=[max(b[axis][0],left),min(b[axis][1],sub(T,right))];
  }
  if(b.every(ax=>ax[0].cmp(ax[1])<=0))parts.push(b);
 }
 const encoded=parts.map(p=>p.map(ax=>ax.map(x=>x.str())));allparts.push(encoded);
 if(!parts.length){empty.push(i);outer.push(source.pose_outer_bounds[i]);continue;}
 const hull=[0,1,2].map(k=>[parts.map(p=>p[k][0]).reduce(min),parts.map(p=>p[k][1]).reduce(max)].map(x=>x.str()));outer.push(hull);
 if(!eq(hull,source.pose_outer_bounds[i]))changes.push(i);
}
need(eq(allparts,d.pose_pieces)&&eq(outer,d.pose_outer_bounds)&&eq(empty,d.empty_indices)&&eq(changes,meta.changed_outer_indices),'rational end reconstruction');
const out={status:'PASS_EXACT_END_REFINEMENT_GIVEN_SOURCE_DOMAINS',sha256:sha(file),empty_pose_variables:empty.length,changed_outer_boxes:changes.length,source_domains_validity_replayed:false,source_graph_verified_exact:false,whole_test_node_closed:false};
fs.writeFileSync(file.replace('.json','_end_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
