/* SwitchDraft Text Studio, offline two-switch editor. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.SwitchText=api})(globalThis,()=>{
"use strict";
const MAX=2048,HIST=64,REV=1000000;
const MAIN=["letters a-i","letters j-r","letters s-z","digits","punctuation","space","newline","move","selection","delete backward","undo","redo","uppercase next","review","save draft","quit"];
const GROUPS=Object.fromEntries(Object.entries({"letters a-i":"abcdefghi","letters j-r":"jklmnopqr","letters s-z":"stuvwxyz",digits:"0123456789",punctuation:".,?!:;-'()[]_/+*=<>#@"}).map(([k,v])=>[k,[...v,"cancel"]]));
const MOVE=["left","right","line start","line end","line up","line down","document start","document end","return"],SEL=["set anchor","clear anchor","select all","delete selected","return"],REVIEW=["return to editing","approve visible text","cancel draft"];
const chars=s=>Array.from(s),size=s=>chars(s).length,clone=v=>structuredClone(v),own=(o,k)=>Object.hasOwn(o,k);
const textOk=t=>typeof t==="string"&&size(t)<=MAX&&chars(t).every(c=>{const n=c.codePointAt(0);return c==="\n"||c==="\t"||n>=32&&!(n>=127&&n<=159)&&!(n>=0xd800&&n<=0xdfff)&&![0x202a,0x202b,0x202c,0x202d,0x202e,0x2066,0x2067,0x2068,0x2069].includes(n)});
const int=n=>Number.isSafeInteger(n),snapOk=s=>Array.isArray(s)&&s.length===3&&textOk(s[0])&&int(s[1])&&s[1]>=0&&s[1]<=size(s[0])&&(s[2]===null||int(s[2])&&s[2]>=0&&s[2]<=size(s[0]));
function canonical(v){const sorted=x=>Array.isArray(x)?x.map(sorted):x!==null&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sorted(x[k])])):x;return JSON.stringify(sorted(v)).replace(/[\u0080-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"))+"\n"}
class Session{
 constructor(t=""){if(!textOk(t))throw Error("Invalid local text");this.text=t;this.cursor=size(t);this.anchor=null;this.upper=false;this.undo=[];this.redo=[];this.revision=0;this.mode="main";this.index=0;this.result=null;this.reviewText=null;this.notice=""}
 snap(){return [this.text,this.cursor,this.anchor]}
 restore(s){[this.text,this.cursor,this.anchor]=s}
 options(){return this.mode==="main"?MAIN:own(GROUPS,this.mode)?GROUPS[this.mode]:this.mode==="move"?MOVE:this.mode==="selection"?SEL:this.mode==="review"?REVIEW:[]}
 span(){return this.anchor===null?[this.cursor,this.cursor]:[Math.min(this.cursor,this.anchor),Math.max(this.cursor,this.anchor)]}
 goto(mode="main",item=null){this.mode=mode;this.index=Math.max(0,this.options().indexOf(item))}
 replace(value,back=false){if(this.revision>=REV){this.notice="Revision limit reached";return}let [a,b]=this.span();if(back&&a===b)a=Math.max(0,a-1);const t=chars(this.text),next=t.slice(0,a).join("")+value+t.slice(b).join("");if(!textOk(next)){this.notice="Document limit reached";return}if(next===this.text){this.anchor=null;return}this.undo=[...this.undo,this.snap()].slice(-HIST);this.redo=[];this.text=next;this.cursor=a+size(value);this.anchor=null;this.revision++}
 move(item){const t=chars(this.text);let p=this.cursor,start=t.slice(0,p).lastIndexOf("\n")+1,end=t.indexOf("\n",p);if(end<0)end=t.length;if(item==="left")p--;else if(item==="right")p++;else if(item==="line start")p=start;else if(item==="line end")p=end;else if(item==="document start")p=0;else if(item==="document end")p=t.length;else if(item==="line up"&&start>0){const prev=t.slice(0,start-1).lastIndexOf("\n")+1;p=Math.min(start-1,prev+p-start)}else if(item==="line down"&&end<t.length){let nxt=t.indexOf("\n",end+1);if(nxt<0)nxt=t.length;p=Math.min(nxt,end+1+p-start)}this.cursor=Math.max(0,Math.min(t.length,p))}
 event(advance){this.notice="";const opts=this.options();if(!opts.length)return null;if(advance){this.index=(this.index+1)%opts.length;return null}const item=opts[this.index];
  if(this.mode==="main"){if(own(GROUPS,item)||["move","selection"].includes(item))this.goto(item);else if(item==="space")this.replace(" ");else if(item==="newline")this.replace("\n");else if(item==="delete backward")this.replace("",true);else if(item==="uppercase next")this.upper=!this.upper;else if(["undo","redo"].includes(item)&&this.revision>=REV)this.notice="Revision limit reached";else if(item==="undo"&&this.undo.length){this.redo=[...this.redo,this.snap()].slice(-HIST);this.restore(this.undo.pop());this.revision++}else if(item==="redo"&&this.redo.length){this.undo=[...this.undo,this.snap()].slice(-HIST);this.restore(this.redo.pop());this.revision++}else if(item==="review"){this.reviewText=this.text;this.goto("review")}else if(item==="save draft")return "save";else if(item==="quit")this.goto("closed")}
  else if(own(GROUPS,this.mode)){const mode=this.mode;if(item!=="cancel"){this.replace(this.upper?item.toUpperCase():item);if(/^[a-z]$/.test(item))this.upper=false}this.goto("main",mode)}
  else if(this.mode==="move"){if(item==="return")this.goto("main","move");else this.move(item)}
  else if(this.mode==="selection"){if(item==="set anchor")this.anchor=this.cursor;else if(item==="clear anchor")this.anchor=null;else if(item==="select all"){this.anchor=0;this.cursor=size(this.text)}else if(item==="delete selected"){if(this.anchor!==null&&this.anchor!==this.cursor)this.replace("")}else this.goto("main","selection")}
  else if(this.mode==="review"){if(item==="return to editing"){this.reviewText=null;this.goto("main","review")}else if(item==="cancel draft"){this.reviewText=null;this.goto("closed")}else if(this.text===this.reviewText){this.result=this.text;this.goto("approved");return "approved"}else throw Error("Review text changed")}
  return null;
 }
 checkpoint(){return {schema:"switchdraft.text.v1",draft:this.snap(),upper:this.upper,revision:this.revision,undo:clone(this.undo),redo:clone(this.redo)}}
 static fromCheckpoint(raw){if(typeof raw!=="string"||raw.length>2*1024*1024)throw Error("Checkpoint too large");const v=JSON.parse(raw);if(!v||Object.keys(v).sort().join(",")!=="draft,redo,revision,schema,undo,upper"||v.schema!=="switchdraft.text.v1"||!snapOk(v.draft)||typeof v.upper!=="boolean"||!int(v.revision)||v.revision<0||v.revision>REV||!["undo","redo"].every(k=>Array.isArray(v[k])&&v[k].length<=HIST&&v[k].every(snapOk))||v.undo.length+v.redo.length>HIST||canonical(v)!==raw)throw Error("Invalid checkpoint");const s=new Session();s.restore(v.draft);s.upper=v.upper;s.revision=v.revision;s.undo=v.undo;s.redo=v.redo;return s}
 display(){return {draft:this.text,cursor:this.cursor,selection:this.span(),revision:this.revision,uppercase:this.upper,mode:this.mode,choice:this.options()[this.index]??null,undo:this.undo.length,redo:this.redo.length,notice:this.notice}}
}
return {Session,canonical,textOk,chars};
});
