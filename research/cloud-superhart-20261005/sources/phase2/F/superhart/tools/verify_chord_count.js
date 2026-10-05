// Unabhängige BigInt-Nachrechnung: Erzeugendenpolynome statt NumPy-Zählvektoren.
const fs=require('fs'),crypto=require('crypto');
const base=process.argv[2],file=process.argv[3],out=process.argv[4];
const raw=fs.readFileSync(base),P=JSON.parse(raw).pilots,R=JSON.parse(fs.readFileSync(file));
function need(x,s){if(!x)throw Error(s)}
function f(s){const a=String(s).split('/');return [BigInt(a[0]),BigInt(a[1]||1)]}
function le(a,b){return a[0]*b[1]<=b[0]*a[1]}
function choose(n,k){let x=1n;for(let j=1;j<=k;j++)x=x*BigInt(n-k+j)/BigInt(j);return x}
const D=[4n,5n],T=[4675530093604551n,1000000000000000n],TD=[T[0]*5n-4n*T[1],5n*T[1]],zero=[0n,1n];
need(1949n**2n*1113n>=113n*6000n**2n,'band threshold');
need(1413n**2n<2n*1000n**2n,'sqrt bound');need(2339n*T[1]>500n*T[0],'strict length');
const results=[];
for(let i=0;i<P.length;i++){
 let poly=[1n],q=0,total=0;
 for(const c of P[i].classes){
  need(Number.isInteger(c.n)&&c.n>=0,'count');total+=c.n;const b=c.box.map(f);let mult;
  if(c.name.startsWith('corner')){need(le(zero,b[0])&&le(zero,b[2])&&le(b[1],D)&&le(b[3],D),'corner region');mult=2}
  else if(c.name.startsWith('int')){need(le(D,b[0])&&le(D,b[2])&&le(b[1],TD)&&le(b[3],TD),'interior region');mult=0}
  else {need(c.name==='mid'||c.name==='hugL'||c.name==='hugR','side label');need(le(zero,b[2])&&le(b[3],D),'side region');mult=1}
  q+=mult*c.n;const cp=Array(mult*c.n+1).fill(0n);
  if(mult===0)cp[0]=choose(c.n+3,3);else for(let h=0;h<=c.n;h++)cp[mult*h]=BigInt((h+1)*(c.n-h+1));
  const np=Array(poly.length+cp.length-1).fill(0n);for(let j=0;j<poly.length;j++)for(let k=0;k<cp.length;k++)np[j+k]+=poly[j]*cp[k];poly=np;
 }
 need(total===17,'profile sum');const limit=Math.min(q,12,24-q);let V=0n,bad=0n;for(let h=0;h<poly.length;h++){V+=poly[h];if(h>limit)bad+=poly[h];need(String(poly[h])===String(R[i].high_histogram[h]||0),'histogram')}
 need(q===R[i].frame_incidence&&limit===R[i].high_limit,'threshold');need(String(V)===String(R[i].V)&&String(bad)===String(R[i].geometrically_empty),'counts');results.push({index:i,V:String(V),geometrically_empty:String(bad)});
}
const report={status:'PASS_INDEPENDENT_INTEGER_COUNT',source_sha256:crypto.createHash('sha256').update(raw).digest('hex'),results,scope:'Zählung und rationale Konstanten; geometrisches Lemma in RESULT.md, kein vollständiger Testknotenabschluss.'};fs.writeFileSync(out,JSON.stringify(report,null,2));console.log(JSON.stringify(report));
