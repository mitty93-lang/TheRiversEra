// Executes the exact embedded browser script against a minimal DOM fixture.
// This does not emulate layout, focus navigation or accessibility APIs.
const fs=require("fs"),vm=require("vm");
const html=fs.readFileSync(__dirname+"/switchdraft.html","utf8");
const code=html.match(/<script>([\s\S]+)<\/script>/)[1];
class Element{
 constructor(){this.handlers={};this.hidden=false;this.disabled=false;this.className="";this.textContent="";this.children=[]}
 addEventListener(k,f){this.handlers[k]=f}
 setAttribute(k,v){this[k]=v}
 replaceChildren(...nodes){this.children=nodes}
 focus(){}
 click(){if(!this.disabled)this.handlers.click?.()}
 key(key,repeat=false){this.handlers.keydown?.({target:this,key,repeat,preventDefault(){}})}
}
const ids=Object.fromEntries(["panel","draft","state","choices","history","advance","select","approved","result","restart"].map(i=>[i,new Element()]));
const ctx=vm.createContext({document:{getElementById:i=>ids[i],createElement:()=>new Element()}});
vm.runInContext(code,ctx);
const transcript=JSON.parse(fs.readFileSync(0,"utf8")),out=[];
function snapshot(){return {draft:ids.draft.textContent,state:ids.state.textContent,history:ids.history.textContent,approved:!ids.approved.hidden,result:ids.result.value,selected:ids.choices.children.find(x=>x.className==="current")?.textContent??null,switches_disabled:ids.advance.disabled&&ids.select.disabled}}
for(const cmd of transcript){
 if(cmd==="restart")ids.restart.click();
 else if(cmd==="advance")ids.panel.key("Enter");
 else if(cmd==="select")ids.panel.key(" ");
 else if(cmd==="advance-button")ids.advance.click();
 else if(cmd==="select-button")ids.select.click();
 else if(cmd==="held-key")ids.panel.key("Enter",true);
 else throw new Error("unexpected input");
 out.push(snapshot());
}
process.stdout.write(JSON.stringify(out));
