const fs=require('fs'),crypto=require('crypto'),{R,Z,ONE}=require('./poly_math.js');
function assert(x,m){if(!x)throw Error(m)}
function sub(a,b){return a.add(b.neg())}function div(a,b){return a.mul(new R(b.d,b.n))}
function verify(d){
 assert(d.type==='wall_two_corner_high_tilt_capacity_v1'&&d.conditional===true&&d.whole_root_closed===false&&d.high_middle_capacity===1,'scope');
 let T=new R('4675530093604551/1000000000000000'),a=new R(2,5),b=new R(20711,50000),f=new R(1,100),m=new R(21,29),h=new R(41,58),D=new R(4,5);
 assert(d.T===T.str()&&d.frame_halfangle_max===f.str()&&JSON.stringify(d.high_halfangle)===JSON.stringify([a.str(),b.str()]),'angle/target binding');
 function height(t){return div(ONE.add(t.pow(2).neg()).add(t.mul(2)),ONE.add(t.pow(2)).mul(2))}
 assert(height(a).cmp(h)===0&&height(b).cmp(h)>0&&d.height_min===h.str(),'concave height numerator endpoints');
 assert(div(ONE.add(a.pow(2).neg()),ONE.add(a.pow(2))).cmp(m)===0&&div(b.mul(2),ONE.add(b.pow(2))).cmp(m)<0&&d.normal_component_max===m.str(),'normal components');
 let rlo=div(sub(a,f),ONE.add(a.mul(f))),rhi=div(b.add(f),sub(ONE,b.mul(f)));assert(rlo.cmp(new R(1,3))>0&&rhi.cmp(new R(1,2))<0&&JSON.stringify(d.relative_halfangle)===JSON.stringify([rlo.str(),rhi.str()]),'relative halfangle bounds');
 let dy=sub(D,h),cross=sub(new R(6,5),new R(1,50).mul(new R(3,10))),high=sub(div(ONE,m),dy),margin=sub(cross.mul(2).add(high),sub(T,ONE));
 assert(d.high_vertical_delta_max===dy.str()&&d.cross_horizontal_min===cross.str()&&d.high_horizontal_min===high.str()&&d.contradiction_margin===margin.str()&&margin.cmp(Z)>0,'positive span contradiction');
 assert(sub(div(new R(6,5),m),new R(3,10)).cmp(cross)>0,'other normal cannot weaken cross bound');
 return {status:'PASS_EXACT_WALL_HIGH_TILT_CAPACITY',contradiction_margin:margin.str(),conditional:true,whole_root_closed:false};
}
let path=process.argv[2],d=JSON.parse(fs.readFileSync(path)),start=process.cpuUsage(),out=verify(d);let controls=[];
for(let field of ['height_min','normal_component_max','high_horizontal_min','contradiction_margin']){let q=JSON.parse(JSON.stringify(d));q[field]='0';let rejected=false;try{verify(q)}catch{rejected=true}assert(rejected,'negative control');controls.push(field)}
let cpu=process.cpuUsage(start);out={...out,certificate_sha256:crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex'),negative_controls:controls,cpu_seconds:(cpu.user+cpu.system)/1e6};fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
