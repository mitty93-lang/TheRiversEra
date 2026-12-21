'use strict';
const {model}=require('./verify.js');
function begin(s,value){
 if(!Number.isSafeInteger(s.serial)||s.serial<0||s.serial>=Number.MAX_SAFE_INTEGER)throw Error("invalid generation");
 const generation=s.serial+1, bank=1-s.selector.bank;
 return [()=>{s.banks[bank]={gen:generation,value:null,sealed:false}},()=>{s.banks[bank].value=value},()=>{s.banks[bank].sealed=true},
  ()=>{s.selector={bank,gen:generation};s.serial=generation}];
}
function read(s,api,p,f,selector,anchor){
 const x=api.resume(p,f,s.slot);if(x.status!=="match")return x.status;
 if(!Number.isSafeInteger(anchor)||anchor<0)return "anchor-required";
 if(!selector||selector.gen!==anchor||(selector.bank!==0&&selector.bank!==1))return "selector-rejected";
 const b=s.banks[selector.bank];
 if(!b?.sealed||b.gen!==anchor||b.value===null)return "record-rejected";
 return b.value;
}
function verify(){
 let cuts=0,committed=0,negative=0,stale=0,retries=0;
 const eq=(a,b)=>{if(a!==b)throw Error(JSON.stringify([a,b]))};
 for(let L=1;L<=20;L++)for(const twist of [false,true]){
 const api=model(L,twist);
 for(let slot=0;slot<2*L;slot++)for(let payload=0;payload<16;payload++){
  const bits=Array.from({length:4},(_,i)=>payload>>i&1),p=slot%L,f=Math.floor(slot/L);
  const s={slot,serial:0,selector:{gen:0,bank:0},banks:[{gen:0,value:bits[0],sealed:true},null]}, history=[];
  for(let tx=1;tx<=3;tx++){
   history.push({...s.selector});const ops=begin(s,bits[tx]);
   for(let cut=0;cut<=4;cut++){
    const prior=cut===4?tx:tx-1; // Externally supplied model oracle; not derived from the observed candidate.
    eq(read(s,api,p,f,s.selector,prior),bits[prior]);cuts++;if(cut===4)committed++;
    for(const witness of history.filter(w=>w.gen<prior)){
     eq(read(s,api,p,f,witness,prior),"selector-rejected");stale++;
    }
    eq(read(s,api,p,f,s.selector,null),"anchor-required");
    eq(read(s,api,p,1-f,s.selector,prior),"mismatch");
    eq(read(s,api,p,f,{gen:prior,bank:1-s.selector.bank},prior),"record-rejected");
    negative+=3;
    if(cut<4){
      const reboot=JSON.parse(JSON.stringify(s));
      for(const step of begin(reboot,bits[tx]))step();
      eq(read(reboot,api,p,f,reboot.selector,tx),bits[tx]);retries++;ops[cut]();
    }
   }
  }
 }
 }
 return {cuts,committed,negative,stale,retries};
}
if(require.main===module||(process.argv[1]==='-'&&require.main===undefined))console.log(JSON.stringify(verify()));
module.exports={begin,read,verify};
