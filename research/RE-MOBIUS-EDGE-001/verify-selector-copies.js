'use strict';
function recover(banks,copies,g){
 if(!Number.isSafeInteger(g)||g<0)return "anchor-required";
 const ids=new Set(copies.filter(x=>x&&x.gen===g&&(x.bank===0||x.bank===1)).map(x=>x.bank));
 if(!ids.size)return "selector-unavailable";
 if(ids.size>1)return "selector-conflict";
 const b=banks[ids.values().next().value];
 return b?.complete&&b.gen===g?b.value:"record-rejected";
}
function verify(){
 let cases=0,stable=0,holds=0,negative=0;
 const eq=(a,b)=>{if(a!==b)throw Error(JSON.stringify([a,b]))};
 for(let gen=0;gen<513;gen++)for(let bank=0;bank<2;bank++)for(let old=0;old<4;old++)for(let next=0;next<4;next++){
 const other=1-bank,current={bank,gen},future={bank:other,gen:gen+1},banks=[];
 banks[bank]={gen,value:old,complete:true};banks[other]={gen:gen-1,value:3-old,complete:true};
 const copies=[current,current];let anchor=gen;
 const ops=[()=>{banks[other]={gen:gen+1,value:null,complete:false}},()=>{banks[other].value=next},
 ()=>{banks[other].complete=true},()=>{copies[0]=future},()=>{anchor=gen+1},()=>{copies[1]=future}];
 for(let k=0;k<=6;k++){
  const expected=k<5?old:next;
  eq(recover(banks,copies,anchor),expected);cases++;
  for(let lost=0;lost<=1;lost++){
   const observed=copies.slice();observed[lost]=null;
   const blocked=(k===4&&lost===1)||(k===5&&lost===0);
   eq(recover(banks,observed,anchor),blocked?"selector-unavailable":expected);
   if(blocked)holds++;else stable++;
  }
  eq(recover(banks,[{gen:anchor,bank:0},{gen:anchor,bank:1}],anchor),"selector-conflict");
  eq(recover(banks,copies,null),"anchor-required");
  eq(recover(banks,[{gen:anchor,bank:2},null],anchor),"selector-unavailable");
  eq(recover(banks,[{gen:anchor,bank:k<5?other:bank},null],anchor),"record-rejected");
  negative+=4;
  if(k<6)ops[k]();
 }
 }
 return {cases,stable,holds,negative};
}
if(require.main===module||(process.argv[1]==='-'&&require.main===undefined)) console.log(JSON.stringify(verify()));
module.exports={recover,verify};
