'use strict';
const {model}=require('./verify.js');
function plan(old,next,slot){
 const s={banks:[{data:old.slice(),sealed:true},{data:Array(next.length).fill(null),sealed:false}],w:0,slot};
 return {s,steps:[...next.map((v,i)=>()=>{s.banks[1].data[i]=v}),()=>{s.banks[1].sealed=true},()=>{s.w=1}]};
}
function read(s,api,p,f){
 const a=api.resume(p,f,s.slot);if(a.status!=="match")return a.status;
 if(s.w!==0&&s.w!==1)return "witness-unavailable";
 const b=s.banks[s.w];if(!b?.sealed||b.data.some(v=>v===null))return "payload-unavailable";
 return b.data.join("");
}
function verify(){
 let cuts=0,old=0,fresh=0,controls=0;
 const eq=(a,b)=>{if(a!==b)throw Error(JSON.stringify([a,b]))};
 for(let L=1;L<=24;L++)for(const twist of [false,true]){
  const api=model(L,twist);
  for(let slot=0;slot<2*L;slot++)for(let n=1;n<=4;n++)for(let before=0;before<1<<n;before++)for(let after=0;after<1<<n;after++){
   const a=Array.from({length:n},(_,i)=>before>>i&1),b=Array.from({length:n},(_,i)=>after>>i&1);
   const p=slot%L,f=Math.floor(slot/L),{s,steps}=plan(a,b,slot);
   for(let cut=0;cut<=n+2;cut++){
    eq(read(s,api,p,f),(cut===n+2?b:a).join(""));cuts++;
    if(cut===n+2)fresh++;else old++;
    eq(read(s,api,p,1-f),"mismatch");eq(read(s,api,p,null),"phase-required");eq(read(s,api,null,f),"invalid-position");controls+=3;
    const w=s.w;s.w=null;eq(read(s,api,p,f),"witness-unavailable");s.w=w;controls++;
    if(cut<n+1){s.w=1;eq(read(s,api,p,f),"payload-unavailable");s.w=w;controls++}
    if(cut<steps.length)steps[cut]();
   }
  }
 }
 return {cuts,old,fresh,controls};
}
if(require.main===module||(process.argv[1]==='-'&&require.main===undefined))console.log(JSON.stringify(verify()));
module.exports={plan,read,verify};
