// Unabhängige rationale D4-Überdeckung und äußerer Klassen-/Kachelschnitt.
const {R,Z}=require('./poly_math.js');
function assert(x,m){if(!x)throw Error(m)}
function min(a,b){return a.cmp(b)<=0?a:b}function max(a,b){return a.cmp(b)>=0?a:b}
const T=new R('4675530093604551/1000000000000000'),H=new R('20711/50000');
const images=[[[[1,0],[0,1]],[0,0],1],[[[-1,0],[0,1]],[1,0],-1],[[[1,0],[0,-1]],[0,1],-1],[[[-1,0],[0,-1]],[1,1],1],[[[0,1],[1,0]],[0,0],-1],[[[0,-1],[1,0]],[1,0],1],[[[0,1],[-1,0]],[0,1],1],[[[0,-1],[-1,0]],[1,1],-1]];

function checkCover(d){assert(d.type==='class_pose_tile_outer_cover_v1'&&new R(d.T).cmp(T)===0&&new R(d.half_angle_padding).cmp(H)===0,'header');assert(d.classes.every(c=>JSON.stringify(c.signs)==='[1]'&&c.k0===0&&c.k1===2486),'class angle convention');
let counts=d.classes.map(c=>0),centers=[],radii=[];
for(let label=0;label<d.slots.length;label++){
 let rec=d.slots[label],ci=rec.class;assert(rec.label===label&&Number.isInteger(ci)&&ci>=0&&ci<d.classes.length,'slot');counts[ci]++;assert(rec.tile_bounds.length===3&&rec.tile_bounds.every(a=>a.length===2&&new R(a[0]).cmp(new R(a[1]))<=0),'tile bounds');let tile=rec.tile_bounds.map(a=>a.map(x=>new R(x))),cb=d.classes[ci].box.map(x=>new R(x));assert(cb.length===4&&cb[0].cmp(cb[1])<=0&&cb[2].cmp(cb[3])<=0,'canonical box');let parts=[];
 for(let image=0;image<images.length;image++){
  let [M,b,sg]=images[image],box=[];
  for(let axis=0;axis<2;axis++){let vals=[];for(let x of cb.slice(0,2))for(let y of cb.slice(2))vals.push(T.mul(b[axis]).add(x.mul(M[axis][0])).add(y.mul(M[axis][1])));box.push([vals.reduce(min),vals.reduce(max)])}
  box.push(sg===1?[Z,H]:[H.neg(),Z]);let cut=tile.map((a,k)=>[max(a[0],box[k][0]),min(a[1],box[k][1])]);if(cut.every(a=>a[0].cmp(a[1])<=0))parts.push({image,bounds:cut.map(a=>a.map(x=>x.str()))});
 }
 assert(parts.length>0&&JSON.stringify(parts)===JSON.stringify(rec.intersections),'incomplete D4 intersections');let outer=[];
 for(let axis=0;axis<3;axis++){let lo=parts.map(p=>new R(p.bounds[axis][0])).reduce(min),hi=parts.map(p=>new R(p.bounds[axis][1])).reduce(max);outer.push([lo.str(),hi.str()]);centers.push(lo.add(hi).mul(new R(1,2)).str());radii.push(hi.add(lo.neg()).mul(new R(1,2)).str())}
 assert(JSON.stringify(outer)===JSON.stringify(rec.outer_bounds),'outer cover');
}
assert(d.slots.length===17&&JSON.stringify(counts)===JSON.stringify(d.classes.map(c=>c.n)),'class counts');return {centers,radii,bounds:d.slots.flatMap(rec=>rec.outer_bounds.map(a=>a.map(x=>new R(x))))};}
// Für Bandstücke: dieselbe vollständige D4-Rechnung, ohne gespeicherte
// Zwischenwerte als Prämisse. Der Aufrufer validiert zuvor die Klassen.
function deriveOuter(cl,tile){const cb=cl.box.map(x=>new R(x)),parts=[];
 for(const [M,b,sg]of images){const box=[];for(let axis=0;axis<2;axis++){const vals=[];for(const x of cb.slice(0,2))for(const y of cb.slice(2))vals.push(T.mul(b[axis]).add(x.mul(M[axis][0])).add(y.mul(M[axis][1])));box.push([vals.reduce(min),vals.reduce(max)])}box.push(sg===1?[Z,H]:[H.neg(),Z]);const cut=tile.map((a,k)=>[max(a[0],box[k][0]),min(a[1],box[k][1])]);if(cut.every(a=>a[0].cmp(a[1])<=0))parts.push(cut)}
 assert(parts.length>0,'empty band class intersection');return [0,1,2].map(k=>[parts.map(p=>p[k][0]).reduce(min),parts.map(p=>p[k][1]).reduce(max)]);
}
module.exports={checkCover,deriveOuter};
