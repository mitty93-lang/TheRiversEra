'use strict';
function model(L, twisted) {
  if (!Number.isSafeInteger(L) || L < 1 || L > 1000000) throw Error("invalid segment count");
  const valid = (p,f) => Number.isSafeInteger(p) && p>=0 && p<L && (f===0||f===1);
  function slot(p,f) {if(!valid(p,f))throw Error("invalid address");return f*L+p}
  function decode(k) {if (!Number.isSafeInteger(k)||k<0||k>=2*L)throw Error("invalid slot");return [k%L,Math.floor(k/L)]}
  function next(k) {
    const [p,f]=decode(k);
    return p+1<L?slot(p+1,f):slot(0,twisted?1-f:f);
  }
  function resume(position, phase, expectedSlot) {
    if(!Number.isSafeInteger(position)||position<0||position>=L)return {status:"invalid-position"};
    if(phase===undefined||phase===null)return {status:"phase-required",candidates:[slot(position,0),slot(position,1)]};
    if(!valid(position,phase))return {status:"invalid-phase"};
    if(expectedSlot===undefined||expectedSlot===null)return {status:"slot-witness-required"};
    if(!Number.isSafeInteger(expectedSlot)||expectedSlot<0||expectedSlot>=2*L)return {status:"invalid-slot-witness"};
    const k=slot(position,phase);
    return k===expectedSlot?{status:"match",slot:k}:{status:"mismatch"};
  }
  return {slot,decode,next,resume};
}
function verify() {
 const counts={lengths:0,graphCycles:0,transitions:0,addresses:0,resumeChecks:0,invalidChecks:0};
 const assert=(x,label)=>{if(!x)throw Error(label)};
 for(let L=1;L<=160;L++){
  counts.lengths++;
  for(const twist of [false,true]){
   const api=model(L,twist), unseen=new Set(Array.from({length:2*L},(_,i)=>i)), cycles=[];
   while(unseen.size){
    const start=unseen.values().next().value;let cur=start,n=0;
    do{assert(unseen.delete(cur),"cycle must close at origin");n++;cur=api.next(cur)}while(cur!==start);
    cycles.push(n);counts.graphCycles++;
   }
   assert(cycles.join() === (twist?String(2*L):[L,L].join()),"cycle lengths");
   for(let f=0;f<2;f++)for(let p=0;p<L;p++){
    const k=api.slot(p,f);assert(k===f*L+p&&api.decode(k).join()===p+','+f,"address");counts.addresses++;
    // Literal orbit in physical position/phase, without using encoded successor.
    let a=p,b=f,tick=k;
    for(let n=0;n<=2*L;n++){
     assert(api.decode(tick).join()===a+','+b,"orbit");
     tick=api.next(tick);a++;if(a===L){a=0;if(twist)b=1-b}counts.transitions++;
    }
    for(const [position,phase,expected,status] of [[p,f,k,"match"],[p,1-f,k,"mismatch"],[p,null,k,"phase-required"],[p,f,null,"slot-witness-required"],[p,2,k,"invalid-phase"],[p,f,2*L,"invalid-slot-witness"],[null,f,k,"invalid-position"]]){
     const r=api.resume(position,phase,expected);assert(r.status===status,"resume");
     if(phase===null)assert(r.candidates.join()===[p,p+L].join(),"ambiguous aliases");
     counts.resumeChecks++;
    }
   }
  }
 }
 for(const [fn,items] of [[model,[0,-1,1.5]], [model(3,true).decode,[-1,6,2.2]]])
  for(const x of items){let threw=false;try{fn(x)}catch{threw=true}assert(threw,"invalid value");counts.invalidChecks++}
 return counts;
}
if (typeof module!=="undefined") module.exports={model,verify};
if (typeof require!=="undefined" && (require.main===module || (process.argv[1]==='-' && require.main===undefined))) console.log(JSON.stringify(verify()));
