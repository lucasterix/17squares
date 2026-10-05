// Unabhängige vollständige Aufzählung gemeinsamer Wandzahlprofile.
const fs=require('fs'),crypto=require('crypto');
function check(x,m){if(!x)throw Error(m)}
const path=process.argv[2],raw=fs.readFileSync(path),d=JSON.parse(raw);
check(d.type==='physical_c4_mid5_wall_counts_v1'&&d.whole_test_node_closed===false,'Semantik');
const key=v=>v.join(','),sort=vs=>vs.map(key).sort();
let all=[];for(let a=0;a<=2;a++)for(let b=0;b<=2;b++)for(let c=0;c<=2;c++)for(let e=0;e<=2;e++)if(a+b+c+e===5)all.push([a,b,c,e]);
check(JSON.stringify(sort(all))===JSON.stringify(sort(d.profiles)),'Grundmenge');
check(all.length===16&&d.count===16&&d.representatives.length===3&&d.images.length===3,'Anzahlen');
let cover=new Set();
for(let k=0;k<3;k++){
 const v=d.representatives[k];check(v.length===4&&v.every(n=>Number.isInteger(n)&&n>=0&&n<=2)&&v.reduce((a,b)=>a+b,0)===5,'Vertreter');
 let orbit=new Set();for(let refl=0;refl<2;refl++)for(let rot=0;rot<4;rot++){let w=[];for(let j=0;j<4;j++)w.push(v[(rot+(refl?-j:j)+8)%4]);orbit.add(key(w))}
 check(JSON.stringify([...orbit].sort())===JSON.stringify(sort(d.images[k])),'D4-Bahn');
 for(const id of orbit){check(!cover.has(id),'Doppelte Bahn');cover.add(id)}
}
check(JSON.stringify([...cover].sort())===JSON.stringify(sort(all)),'Überdeckung');
// Rationaler Inkreis-/Wandkonstantentest ohne Gleitkommazahlen.
check(19n*19n*100n+3n*3n*400n===397n*100n&&397n<400n,'397/400');
const Tn=4675530093604551n,Td=1000000000000000n;
check(5n*(Tn-Td)<19n*Td,'T-1<19/5');
check(2n*3n*3n<10n*10n,'Eckzonendurchmesser<1');
const out={status:'PASS_EXACT_PHYSICAL_WALL_COUNT_COVER',sha256:crypto.createHash('sha256').update(raw).digest('hex'),count:all.length,orbits:3,whole_test_node_closed:false};
fs.writeFileSync(path.replace('.json','_js_verify.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out));
