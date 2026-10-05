// Rationale Konstantenkontrolle; Trennachsen-/Monotoniebeweis steht gesondert.
const fs=require('fs'),crypto=require('crypto'),{R,ONE}=require('./poly_math.js');
function check(x,m){if(!x)throw Error(m)}
const p=process.argv[2]||'data/steep_capacity.json',d=JSON.parse(fs.readFileSync(p)),lo=new R('193/500'),T=new R('4675530093604551/1000000000000000'),D=new R('4/5'),radius=new R('8529/5000');
function div(a,b){return new R(a.n*b.d,a.d*b.n)}
const c=div(ONE.add(lo.pow(2).neg()),ONE.add(lo.pow(2))),s=div(lo.mul(2),ONE.add(lo.pow(2))),h=c.add(s).mul(new R('1/2')),X=T.add(radius.mul(-2)),Y=D.add(h.neg()),u=c.mul(X).add(s.mul(Y)),v=new R('707107/1000000').mul(X).add(c.mul(Y));
for(const [key,value]of Object.entries({T,D,half_angle_lo:lo,corner_radius:radius,cos_lo:c,sin_lo:s,halfwidth_lo:h,horizontal_span:X,vertical_span:Y,u_projection_upper:u,v_projection_upper:v}))check(new R(d[key]).cmp(value)===0,'wrong constant '+key);
check(Y.cmp(0)>0&&X.cmp(Y)>0&&s.cmp(c)<0&&u.cmp(ONE)<0&&v.cmp(ONE)<0&&s.mul(X).cmp(c.mul(Y))>0&&new R('707107/1000000').pow(2).mul(2).cmp(ONE)>0,'projection/monotonicity');
const band='data/corner_band_steep.json',raw=fs.readFileSync(band),sha=crypto.createHash('sha256').update(raw).digest('hex'),bv=JSON.parse(fs.readFileSync(band.replace('.json','_js_verify.json'))),bd=JSON.parse(raw);
check(sha===d.corner_band_sha256&&sha===bv.sha256&&bv.status==='PASS_EXACT_FULL_CORNER_BAND'&&bd.radius===d.corner_radius&&bd.lo===d.half_angle_lo,'corner band binding');
check(d.type==='steep_central_wall_capacity_v1'&&d.central_capacity_per_physical_wall===1&&d.global_mid_steep_count_bound==='4+2*(4-c)-h'&&d.whole_test_node_closed===false,'semantics');
const out={status:'PASS_EXACT_STEEP_CAPACITY_CONSTANTS',sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'),u_upper:u.str(),v_upper:v.str(),whole_test_node_closed:false};fs.writeFileSync(p.replace('.json','_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
