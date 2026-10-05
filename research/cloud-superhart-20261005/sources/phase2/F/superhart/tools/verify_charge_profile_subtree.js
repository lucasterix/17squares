const fs=require('fs'),crypto=require('crypto');const {R}=require('./poly_math.js');
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
function check(v,m){if(!v)throw Error(m)}
function verify(path){
 let tree=JSON.parse(fs.readFileSync(path)),n=tree.nodes.r,b=n.certificate;
 check(tree.type==='tied_partial_subtree_v1'&&tree.root==='r'&&tree.whole_original_node_closed===true&&Object.keys(tree.nodes).length===1&&n.id==='r'&&n.status==='excluded_lp','one closed leaf');
 check(sha(tree.original_source_snapshot)===tree.original_source_sha256,'source SHA');let src=JSON.parse(fs.readFileSync(tree.original_source_snapshot));check(JSON.stringify(src.nodes[tree.original_node_id].classes)===JSON.stringify(n.classes),'source classes');
 check(sha(b.file)===b.sha256,'certificate SHA');let c=JSON.parse(fs.readFileSync(b.file)),p=JSON.parse(fs.readFileSync(b.python_report)),j=JSON.parse(fs.readFileSync(b.js_report)),ji=JSON.parse(fs.readFileSync(b.js_input));
 if(['python_report','js_report','js_input'].some(k=>k+'_sha256' in b))for(let k of ['python_report','js_report','js_input'])check(sha(b[k])===b[k+'_sha256'],'native report/input SHA binding');
 check(p.status==='PASS'&&j.status==='PASS'&&p.certificate_sha256===b.sha256&&j.certificate_sha256===sha(b.js_input),'exact reports SHA');check(ji.normalized_target===c.target,'normalized target');delete ji.normalized_target;check(JSON.stringify(ji)===JSON.stringify(c),'same orbit certificate');
 let T=new R('4675530093604551/1000000000000000'),H=new R('20711/50000');check(new R(c.target).cmp(T)===0,'target');
 let want=n.classes.map(c=>{let h=new R(c.k1,6000);if(h.cmp(H)>0)h=H;return JSON.stringify([c.box.map(v=>new R(v).str()),new R(c.k0,6000).str(),h.str(),c.n])}).sort();let got=c.classes.map((k,i)=>JSON.stringify([k.box.map(v=>new R(v).str()),new R(k.chain_start).str(),new R(k.chain_end).str(),c.profile[i]])).sort();
 check(JSON.stringify(want)===JSON.stringify(got)&&c.profile.reduce((s,v)=>s+v,0)===17,'profile binding');check(p.classes.length===j.class_minima.length&&p.classes.every((v,i)=>BigInt(v.gamma)===BigInt(j.class_minima[i])),'independent minima equality');
 let sum=c.profile.reduce((s,v,i)=>s+BigInt(v)*BigInt(j.class_minima[i]),0n),M=BigInt(c.budget_units);check(sum===BigInt(p.sum_n_gamma)&&sum===BigInt(j.sum_n_gamma)&&M===BigInt(p.budget_units)&&M===BigInt(j.budget_units)&&sum-M===BigInt(p.surplus)&&sum-M===BigInt(j.surplus)&&sum>M,'strict exclusion');
 return {status:'PASS_BOUND_ORDINARY_EXACT_CHARGE_SUBTREE',tree_sha256:sha(path),original_node_id:tree.original_node_id,whole_original_node_closed:true,whole_root_closed:false,certificate_sha256:b.sha256,python_report_sha256:sha(b.python_report),js_report_sha256:sha(b.js_report),surplus:String(sum-M),structure_replay:'independent JavaScript ordinary one-leaf replay PASS',verification_mode:'Bindung zuvor unabhängig exakt berechneter Klassenminima; keine erneute Minima-Berechnung'};
}
module.exports={verify};if(require.main===module){let path=process.argv[2],r=verify(path);fs.writeFileSync(path.replace(/\.json$/,'_js_replay.json'),JSON.stringify(r,null,2));console.log(JSON.stringify(r))}
