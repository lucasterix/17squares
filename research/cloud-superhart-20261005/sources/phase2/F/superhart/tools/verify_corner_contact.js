// Unabhängiger rationaler Konstantenreplay der fünf analytischen Facettenschranken.
const fs=require('fs'),crypto=require('crypto');const {R}=require('./poly_math.js');
function assert(x,m){if(!x)throw Error(m)}function sha(raw){return crypto.createHash('sha256').update(raw).digest('hex')}
let path=process.argv[2],raw=fs.readFileSync(path),d=JSON.parse(raw),a=new R('9/50'),D=new R('4/5'),cl=new R('7/10'),dl=new R('1/2'),hl=new R('1/2');
assert(d.type==='corner_wall_contact_normalform_constants_v1','type');let parentRaw=fs.readFileSync(d.high_angle_certificate),parent=JSON.parse(parentRaw),v=JSON.parse(fs.readFileSync(d.high_angle_certificate.replace(/\.json$/,'_js_verify.json')));
assert(sha(parentRaw)===d.high_angle_sha256&&v.sha256===d.high_angle_sha256&&v.status==='PASS_EXACT_HIGH_CORNER_STRAIGHTENING'&&new R(parent.lo).cmp(a)===0,'parent proof');
let m=new R(1).add(a.mul(-4)).add(a.pow(2).mul(-3));assert(m.cmp(0)>0&&d.cos_minus_sin_numerator_margin===m.str(),'cos-sin');let cm=new R('1/2').add(cl.pow(2).neg());assert(cm.cmp(0)>0&&d.other_cos_square_margin===cm.str(),'cos lower');
assert(d.low_half_angle_upper===a.str()&&d.corner_center_upper===D.str()&&d.cos_minus_sin_lower===dl.str()&&d.other_cos_lower===cl.str()&&d.half_width_lower===hl.str(),'constants');
let first=D.add(cl.neg()).add(dl.mul(new R('-1/2'))),second=D.add(hl.mul(-2)).add(dl.mul(new R('-1/2'))),last=D.add(cl.neg()).add(hl.neg()),margins=[first,second,first,last,last];
assert(margins.every(x=>x.cmp(0)<0)&&JSON.stringify(margins.map(x=>x.str()))===JSON.stringify(d.bad_mixed_face_coordinate_upper_margins),'mixed faces');assert(d.negative_quadrant_projection_upper==='9/20'&&d.support_lower==='1'&&new R('9/20').cmp(1)<0,'negative quadrant');
assert(d.whole_test_node_closed===false,'local lemma scope');
let out={status:'PASS_EXACT_CORNER_CONTACT_CONSTANTS',sha256:sha(raw),whole_test_node_closed:false};fs.writeFileSync(path.replace(/\.json$/,'_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
