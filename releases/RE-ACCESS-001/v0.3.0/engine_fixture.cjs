const fs=require('fs'),{Session,canonical}=require('./textdraft.js');
const cases=JSON.parse(fs.readFileSync(0,'utf8'));const out=cases.map(c=>{let s=new Session(c.text),snap=[];for(const e of c.events){const what=s.event(e);snap.push([what,s.display(),s.result]);}return {snap,checkpoint:canonical(s.checkpoint())}});process.stdout.write(JSON.stringify(out));
