// Unabhängige rationale Posegruppen-Komposition; unabhängiger Integer-Minima-Replay.
const fs=require('fs'),crypto=require('crypto'),cp=require('child_process'),path=require('path'),{R}=require('./poly_math.js'),{checkCover,deriveOuter}=require('./class_pose_math.js');
const need=(v,m)=>{if(!v)throw Error(m)},sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'),file=process.argv[2],d=JSON.parse(fs.readFileSync(file));
need(['charge_pose_group_exclusion_v1','charge_pose_pattern_exclusion_v1','charge_pose_band_pattern_exclusion_v1'].includes(d.type)&&d.T==='4675530093604551/1000000000000000'&&d.slot_count===17&&d.whole_test_node_closed===false,'group semantics');
const free=d.free_labels||[];need(free.every(i=>Number.isInteger(i)&&i>=0&&i<17)&&new Set(free).size===free.length,'free labels');
if(d.type==='charge_pose_group_exclusion_v1')need(free.length===0,'whole group');else need(free.length>0&&free.length<17&&d.fixed_slot_count===17-free.length,'pattern size');need(d.cut_upper===16-free.length,'pattern upper');
need(sha(d.class_cover)===d.class_cover_sha256&&sha(d.weight_certificate)===d.weight_certificate_sha256,'bound components');
const cover=JSON.parse(fs.readFileSync(d.class_cover)),cert=JSON.parse(fs.readFileSync(d.weight_certificate)),bounds=checkCover(cover).bounds.map(a=>a.map(x=>new R(x.str()))),T=new R(d.T),N=d.grid;
need(JSON.stringify(d.classes)===JSON.stringify(cover.classes)&&d.slots.length===17&&new R(cert.target).cmp(T)===0,'classes');
need(Number.isInteger(N)&&N>=2&&d.angle_bounds.length===18,'grid');const angles=d.angle_bounds.map(a=>a.map(x=>new R(x)));for(const a of angles)need(a.length===2&&a[0].cmp(a[1])<0,'angle interval');
need(cert.profile.length===cert.classes.length&&cert.profile.every(x=>x===0),'minima-only component profile');
const seen=new Set(),counts=d.classes.map(()=>0),seenpieces=new Map();
for(let i=0;i<17;i++){
 const slot=d.slots[i],ci=slot.class;need(Number.isInteger(ci)&&ci>=0&&ci<counts.length&&slot.label===i&&ci===cover.slots[i].class,'slot class');counts[ci]++;
 const tile=cover.slots[i].tile_bounds.map(a=>a.map(x=>new R(x))),dx=tile[0][1].add(tile[0][0].neg()),dy=tile[1][1].add(tile[1][0].neg()),diam=dx.pow(2).add(dy.pow(2));if(!free.includes(i))need(diam.cmp(1)<0&&diam.str()===slot.centre_diameter_squared&&slot.pose_options.length>0,'capacity one');else need(slot.pose_options.length===0,'free selector');
 const local=new Set();for(const pose of slot.pose_options){need(pose.length===4&&pose.every(Number.isInteger),'pose');const[c,ab,x,y]=pose;need(c===ci&&ab>=0&&ab<18&&x>=0&&x<N&&y>=0&&y<N,'pose domain');const key=JSON.stringify(pose);need(!seen.has(key)&&!local.has(key),'disjoint selectors');local.add(key);
  const b=[[T.mul(new R(x,N)),T.mul(new R(x+1,N))],[T.mul(new R(y,N)),T.mul(new R(y+1,N))],angles[ab]];for(let k=0;k<3;k++)need(tile[k][0].cmp(b[k][0])<=0&&b[k][1].cmp(tile[k][1])<=0,'pose enclosure');}
 for(const key of local)seen.add(key);
 const [[x0,x1],[y0,y1],[a,b]]=bounds.slice(3*i,3*i+3),expected=[];
 function appendPositive(bounds){const [[xx0,xx1],[yy0,yy1],[lo,hi]]=bounds;if(hi.cmp(0)>0)expected.push([[xx0,xx1,yy0,yy1],lo.cmp(0)>0?lo:new R(0),hi]);if(lo.cmp(0)<0)expected.push([[T.add(xx1.neg()),T.add(xx0.neg()),yy0,yy1],hi.cmp(0)<0?hi.neg():new R(0),lo.neg()]);}
 if(free.includes(i))expected.push([cover.classes[ci].box.map(x=>new R(x)),new R(0),new R('20711/50000')]);
 else if(d.type==='charge_pose_band_pattern_exclusion_v1'){
  const bands=[...new Set(slot.pose_options.map(p=>p[1]))].sort((a,b)=>a-b);for(const ab of bands){const sub=slot.pose_options.filter(p=>p[1]===ab),xs=sub.map(p=>p[2]),ys=sub.map(p=>p[3]);const raw=[[T.mul(new R(Math.min(...xs),N)),T.mul(new R(Math.max(...xs)+1,N))],[T.mul(new R(Math.min(...ys),N)),T.mul(new R(Math.max(...ys)+1,N))],angles[ab]];appendPositive(deriveOuter(cover.classes[ci],raw));}
 }else appendPositive([[x0,x1],[y0,y1],[a,b]]);
 need(expected.length>0&&slot.piece_class_indices.length===expected.length,'piece coverage');
 for(let k=0;k<expected.length;k++){const[box,lo,hi]=expected[k],key=JSON.stringify([...box,lo,hi].map(x=>x.str()));if(!seenpieces.has(key))seenpieces.set(key,seenpieces.size);const j=seenpieces.get(key);need(slot.piece_class_indices[k]===j&&j<cert.classes.length,'piece indexing');const cl=cert.classes[j];need(cl.box.length===4&&cl.box.every((v,h)=>new R(v).cmp(box[h])===0)&&new R(cl.chain_start).cmp(lo)===0&&new R(cl.chain_end).cmp(hi)===0,'derived D4 piece');}
}
need(seenpieces.size===cert.classes.length&&counts.every((v,i)=>v===d.classes[i].n),'class counts');
const componentOut=file.replace('.json','_js_component.json');
const replay=cp.spawnSync(process.execPath,[path.join(__dirname,'../code/verify_box.js'),d.weight_certificate,componentOut,'0','1000000000','audit','--minima-only'],{encoding:'utf8'});need(replay.status===0,'independent charge replay');const report=JSON.parse(replay.stdout.trim().split('\n').at(-1));need(report.status==='PASS_EXACT_CLASS_MINIMA'&&report.certificate_sha256===d.weight_certificate_sha256,'minima report');
const g=report.class_minima.map(x=>{need(x!==null,'nonempty piece');return BigInt(x)}),minima=d.slots.map(s=>s.piece_class_indices.map(j=>g[j]).reduce((a,b)=>a<b?a:b)),total=minima.reduce((a,b)=>a+b,0n),budget=BigInt(report.budget_units);need(total>budget,'group charge does not exclude');
const out={status:d.type==='charge_pose_band_pattern_exclusion_v1'?'PASS_EXACT_POSE_CHARGE_BAND_PATTERN_EXCLUSION':(d.type==='charge_pose_pattern_exclusion_v1'?'PASS_EXACT_POSE_CHARGE_PATTERN_EXCLUSION':'PASS_EXACT_POSE_CHARGE_GROUP_EXCLUSION'),sha256:sha(file),weight_certificate_sha256:d.weight_certificate_sha256,slot_minima:minima.map(String),sum_slot_minima:String(total),budget_units:String(budget),surplus_units:String(total-budget),slots:17,fixed_slot_count:17-free.length,listed_pose_options:seen.size,cut_upper:d.cut_upper,whole_test_node_closed:false,component:report};fs.writeFileSync(file.replace('.json','_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
