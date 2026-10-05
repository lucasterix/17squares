const fs=require('fs'),crypto=require('crypto'),{checkCover}=require('./class_pose_math.js');
function assert(x,m){if(!x)throw Error(m)}
const file=process.argv[2],bytes=fs.readFileSync(file),d=JSON.parse(bytes);const {centers,radii}=checkCover(d);
let out={status:'PASS_EXACT_CLASS_POSE_OUTER_COVER',sha256:crypto.createHash('sha256').update(bytes).digest('hex'),slots:17,whole_test_node_closed:false};
if(process.argv[3]){let cb=fs.readFileSync(process.argv[3]),c=JSON.parse(cb);assert(JSON.stringify(c.labels)==='[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16]'&&c.source.class_cover_sha256===out.sha256&&JSON.stringify(c.center)===JSON.stringify(centers)&&JSON.stringify(c.radii)===JSON.stringify(radii),'chart composition');out.status='PASS_EXACT_CLASS_POSE_CHART_COMPOSITION';out.chart_sha256=crypto.createHash('sha256').update(cb).digest('hex')}
fs.writeFileSync(file.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
