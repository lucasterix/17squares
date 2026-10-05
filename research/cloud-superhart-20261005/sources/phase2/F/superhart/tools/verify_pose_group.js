const fs=require('fs'),crypto=require('crypto'),cp=require('child_process'),path=require('path'),{R}=require('./poly_math.js'),{checkCover}=require('./class_pose_math.js');
function need(x,m){if(!x)throw Error(m)}const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'),file=process.argv[2],d=JSON.parse(fs.readFileSync(file));
need(d.type==='geometric_pose_group_exclusion_v1'&&d.T==='4675530093604551/1000000000000000'&&d.slot_count===17&&d.cut_upper===16&&d.whole_test_node_closed===false,'group semantics');
const T=new R(d.T),N=d.grid;need(Number.isInteger(N)&&N>=2&&d.angle_bounds.length===18,'grid');const angles=d.angle_bounds.map(a=>a.map(x=>new R(x)));for(const a of angles)need(a.length===2&&a[0].cmp(a[1])<0,'angle interval');
need(sha(d.class_cover)===d.class_cover_sha256&&sha(d.geometric_chart)===d.geometric_chart_sha256,'bound files');const cover=JSON.parse(fs.readFileSync(d.class_cover)),chart=JSON.parse(fs.readFileSync(d.geometric_chart)),outer=checkCover(cover).bounds.map(a=>a.map(x=>new R(x.str()))),raw=cover.slots.flatMap(s=>s.tile_bounds.map(a=>a.map(x=>new R(x))));
need(chart.n===17&&JSON.stringify(chart.labels)===JSON.stringify(Array.from({length:17},(_,i)=>i))&&d.slots.length===17&&JSON.stringify(d.classes)===JSON.stringify(cover.classes),'classes/labels');
const boxes=chart.center.map((c,i)=>[new R(c).add(new R(chart.radii[i]).neg()),new R(c).add(chart.radii[i])]);
function equalBoxes(a,b){need(a.length===b.length&&a.every((v,i)=>v.length===2&&v.every((x,j)=>x.cmp(b[i][j])===0)),'root enclosure composition')}
if(d.bound_mode==='embedded_class_cover'){need(JSON.stringify(chart.class_pose_cover)===JSON.stringify(cover),'embedded hypotheses');equalBoxes(boxes,raw)}
else if(d.bound_mode==='outer_box_composition'){need(!chart.class_pose_cover&&chart.source.class_cover_sha256===d.class_cover_sha256,'outer hypotheses');equalBoxes(boxes,outer)}
else throw Error('bound mode');
const seen=new Set(),count=d.classes.map(()=>0);
for(let i=0;i<17;i++){
 const slot=d.slots[i],ci=slot.class;need(slot.label===i&&Number.isInteger(ci)&&ci>=0&&ci<count.length&&ci===cover.slots[i].class&&slot.pose_options.length>0,'slot');count[ci]++;
 const box=raw.slice(3*i,3*i+3),dx=box[0][1].add(box[0][0].neg()),dy=box[1][1].add(box[1][0].neg()),diam=dx.pow(2).add(dy.pow(2));need(diam.cmp(1)<0&&diam.str()===slot.centre_diameter_squared,'slot capacity one');
 const local=new Set();for(const pose of slot.pose_options){need(pose.length===4&&pose.every(Number.isInteger),'pose');const [c,ab,x,y]=pose;need(c===ci&&ab>=0&&ab<18&&x>=0&&x<N&&y>=0&&y<N,'pose domain');const key=JSON.stringify(pose);need(!seen.has(key)&&!local.has(key),'disjoint selectors');local.add(key);
 const b=[[T.mul(new R(x,N)),T.mul(new R(x+1,N))],[T.mul(new R(y,N)),T.mul(new R(y+1,N))],angles[ab]];for(let k=0;k<3;k++)need(box[k][0].cmp(b[k][0])<=0&&b[k][1].cmp(box[k][1])<=0,'pose enclosure');}
 for(const x of local)seen.add(x);
}
need(count.every((x,i)=>x===d.classes[i].n),'class counts');const replay=cp.spawnSync(process.execPath,[path.join(__dirname,'verify_poly_chart.js'),d.geometric_chart],{encoding:'utf8'});need(replay.status===0,'geometric replay');const result=JSON.parse(replay.stdout.trim().split('\n').at(-1));need(result.chart_closed&&result.open_leaves===0&&result.certificate_sha256===d.geometric_chart_sha256,'closed geometric proof');
const out={status:'PASS_EXACT_POSE_GROUP_EXCLUSION',sha256:sha(file),geometric_chart_sha256:d.geometric_chart_sha256,slots:17,listed_pose_options:seen.size,cut_upper:16,whole_test_node_closed:false};fs.writeFileSync(file.replace('.json','_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
