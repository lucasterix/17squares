// Unabhängige rein endliche Mengenprüfung; geometrische Komponenten separat geprüft.
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const need=(b,m)=>{if(!b)throw Error(m)},sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const file=process.argv[2],d=JSON.parse(fs.readFileSync(file));
need(d.type==='listed_pose_selector_pool_v1'&&d.scope==='ONLY_THE_EXPLICIT_FINITE_CATALOGUE'&&d.whole_test_node_closed===false&&d.complete_global_pose_enumeration===false,'scope');
for(const k of ['source_catalogue','source_guide','source_domains'])need(sha(d[k])===d[k+'_sha256'],'source binding');
const catalog=JSON.parse(fs.readFileSync(d.source_catalogue)),guide=JSON.parse(fs.readFileSync(d.source_guide)),dom=JSON.parse(fs.readFileSync(d.source_domains));
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),key=p=>JSON.stringify(p);
need(eq(d.assignments[0],guide.selected_assignment)&&d.assignments.length===catalog.count+1,'catalogue size');
for(let i=0;i<catalog.count;i++){
 const r=catalog.neighbours[i],as=r.selected_variable_indices.map(j=>dom.pose_classes[j]);
 need(r.is_actual_packing===false&&eq(as,r.selected_assignment)&&eq(as,d.assignments[i+1]),'catalogue identity');
 need(as.every((p,j)=>j===r.changed_label||eq(p,guide.selected_assignment[j]))&&!eq(as[r.changed_label],guide.selected_assignment[r.changed_label]),'one-coordinate identity');
}
const sets=[];
for(const p of d.patterns){
 need(p.upper===9&&sha(p.certificate)===p.certificate_sha256,'pattern binding');
 const cert=JSON.parse(fs.readFileSync(p.certificate)),selectors=cert.slots.flatMap(s=>s.pose_options);
 need(eq(cert.classes,d.classes)&&cert.grid===d.grid&&cert.T===d.T&&eq(cert.angle_bounds,d.angle_bounds)&&cert.cut_upper===p.upper,'model binding');
 const a=selectors.map(key).sort(),b=p.selectors.map(key).sort();need(eq(a,b)&&new Set(a).size===a.length,'selector identity');
 for(const kind of ['python','js']){
  const dep=p.reports[kind];need(sha(dep.path)===dep.sha256,'dependency binding');const r=JSON.parse(fs.readFileSync(dep.path));
  const status=p.changed_label===null?'PASS_EXACT_POSE_CHARGE_PATTERN_EXCLUSION':'PASS_EXACT_POSE_CHARGE_BAND_PATTERN_EXCLUSION';
  need(r.status===status&&r.sha256===p.certificate_sha256&&BigInt(r.sum_slot_minima)>BigInt(r.budget_units),'prechecked component');
  need(r.weight_certificate_sha256===cert.weight_certificate_sha256&&sha(cert.weight_certificate)===cert.weight_certificate_sha256,'weight binding');
 }
 sets.push(new Set(a));
}
need(d.patterns.length===11,'pool size');const seen=new Set(),counts={};
for(let i=0;i<d.assignments.length;i++){
 const as=d.assignments[i];need(as.length===17&&as.every(p=>p.length===4&&p.every(Number.isInteger)),'assignment');
 need(d.classes.every((c,j)=>as.filter(p=>p[0]===j).length===c.n),'class counts');
 const keys=as.map(key);need(new Set(keys).size===17,'distinct occupied poses');
 const canonical=JSON.stringify([...keys].sort());need(!seen.has(canonical),'distinct assignments');seen.add(canonical);
 const hits=[];for(let j=0;j<sets.length;j++)if(keys.filter(k=>sets[j].has(k)).length>d.patterns[j].upper)hits.push(j);
 need(hits.length>0&&eq(hits,d.hits[i]),'listed selector cover');counts[hits[0]]=(counts[hits[0]]||0)+1;
}
const out={status:'PASS_EXACT_LISTED_SELECTOR_COVERAGE_COMPONENTS_PRECHECKED',sha256:sha(file),assignments:d.assignments.length,patterns:sets.length,assigned_cover_counts:counts,whole_test_node_closed:false};
fs.writeFileSync(file.replace('.json','_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
