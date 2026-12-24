"""Offline two-switch classroom reading and response workbook."""
from upstream.textdraft import text_ok, canonical, exact_json, sha
from pathlib import Path
import argparse,base64,json,re,sys
SCHEMA="rivers.readingchoice.lesson.v1"
MAX_EVENTS=10000
def fields(obj,keys):
    if type(obj) is not dict or set(obj)!=set(keys):raise ValueError("incorrect fields")
def label(t,n):
    if not text_ok(t) or not 1<=len(t)<=n or not t.strip():raise ValueError("invalid text")
    return t
def parse(raw):
    if len(raw)>65536:raise ValueError("lesson exceeds 64 KiB")
    obj=exact_json(raw);fields(obj,("schema","title","sections"))
    if obj["schema"]!=SCHEMA:raise ValueError("invalid lesson schema")
    label(obj["title"],100)
    if type(obj["sections"]) is not list or not 1<=len(obj["sections"])<=12:raise ValueError("1–12 sections required")
    ids=set()
    for sec in obj["sections"]:
        fields(sec,("id","heading","passage","question","choices"))
        ident=sec["id"]
        if type(ident) is not str or not re.fullmatch("section-[a-z][a-z0-9-]{0,25}",ident) or ident in ids:raise ValueError("bad section id")
        ids.add(ident)
        for k,n in (("heading",100),("passage",1200),("question",250)):label(sec[k],n)
        c=sec["choices"]
        if type(c) is not list or not 2<=len(c)<=6:raise ValueError("2–6 choices required")
        for x in c:label(x,200)
        if len(set(c))!=len(c):raise ValueError("duplicate choice")
    return obj
class Session:
    def __init__(self,raw):
        self.raw=raw;self.lesson=parse(raw);self.sections=self.lesson["sections"];self.answers=[None]*len(self.sections)
        self.section=0;self.mode="section";self.index=0;self.events=[];self.review_pin=None;self.result=None
    def options(self):
        if self.mode=="section":return ("choose response","next section","previous section","clear response","review all","save draft","quit")
        if self.mode=="choice":return tuple(self.sections[self.section]["choices"])+("return without change",)
        if self.mode=="review":return ("return to reading","approve visible responses","cancel session")
        return ()
    def goto(self,mode):
        self.mode=mode;self.index=0
    def body(self):
        return {"schema":"rivers.readingchoice.response.v1","lesson_sha256":sha(self.raw),"lesson_base64":base64.b64encode(self.raw).decode(),"responses":[{"id":s["id"],"choice_index":a,"response":None if a is None else s["choices"][a]} for s,a in zip(self.sections,self.answers)],"credit":"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"}
    def view(self):
        s=self.sections[self.section]
        return {"mode":self.mode,"section":self.section+1,"total":len(self.sections),"title":self.lesson["title"],"heading":s["heading"],"passage":s["passage"],"question":s["question"],"current":None if self.answers[self.section] is None else s["choices"][self.answers[self.section]],"option":self.options()[self.index] if self.options() else None,"review":self.body()["responses"] if self.mode=="review" else None}
    def event(self,key):
        if key not in ("advance","select") or not self.options():raise ValueError("invalid event")
        if len(self.events)>=MAX_EVENTS:raise ValueError("event limit reached")
        self.events.append(key)
        opts=self.options()
        if key=="advance":self.index=(self.index+1)%len(opts);return
        i=self.index
        if self.mode=="section":
            if i==0:self.goto("choice")
            elif i==1:self.section=(self.section+1)%len(self.sections);self.goto("section")
            elif i==2:self.section=(self.section-1)%len(self.sections);self.goto("section")
            elif i==3:self.answers[self.section]=None;self.goto("section")
            elif i==4:self.review_pin=sha(canonical(self.body()));self.goto("review")
            elif i==5:return "save"
            else:self.goto("closed")
        elif self.mode=="choice":
            if i<len(opts)-1:self.answers[self.section]=i
            self.goto("section")
        elif self.mode=="review":
            if i==0:self.review_pin=None;self.goto("section")
            elif i==2:self.review_pin=None;self.goto("closed")
            else:
                if sha(canonical(self.body()))!=self.review_pin:raise ValueError("review changed")
                self.result=canonical(self.body());self.goto("approved");return "approved"
    def checkpoint(self):
        if self.mode not in ("section","choice","review"):raise ValueError("closed session")
        return canonical({"schema":"rivers.readingchoice.checkpoint.v1","lesson_base64":base64.b64encode(self.raw).decode(),"lesson_sha256":sha(self.raw),"events":self.events})
    @classmethod
    def restore(cls,raw,pin):
        if sha(raw)!=pin:raise ValueError("checkpoint pin mismatch")
        obj=exact_json(raw);fields(obj,("schema","lesson_base64","lesson_sha256","events"))
        if obj["schema"]!="rivers.readingchoice.checkpoint.v1" or type(obj["events"]) is not list or len(obj["events"])>MAX_EVENTS:raise ValueError("invalid checkpoint")
        original=base64.b64decode(obj["lesson_base64"],validate=True)
        if sha(original)!=obj["lesson_sha256"]:raise ValueError("lesson pin mismatch")
        s=cls(original)
        for key in obj["events"]:
            if s.event(key)=="approved" or s.mode=="closed":raise ValueError("closed checkpoint")
        if s.checkpoint()!=raw:raise ValueError("noncanonical checkpoint")
        # Preserve auditable history while return to an unapproved section via a
        # recorded menu action, never silently change a reconstructed state.
        if s.mode=="review":
            while s.index:s.event("advance")
            s.event("select")
        if s.mode=="choice":
            while s.index!=len(s.options())-1:s.event("advance")
            s.event("select")
        return s
def read(path,limit):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:r=f.read(limit+1)
    if len(r)>limit:raise ValueError("file too large")
    return r
def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument("--lesson");g.add_argument("--resume");p.add_argument("--pin");p.add_argument("--output",required=True);p.add_argument("--checkpoint")
    a=p.parse_args()
    try:
        if bool(a.resume)!=bool(a.pin):raise ValueError("resume needs pin")
        s=Session(read(a.lesson,65536)) if a.lesson else Session.restore(read(a.resume,262144),a.pin)
        for _ in range(MAX_EVENTS+1):
            print(json.dumps(s.view(),ensure_ascii=True),file=sys.stderr,flush=True)
            line=sys.stdin.readline()
            if line=="":return 0
            if line not in ("\n"," \n"):raise ValueError("only Enter or Space then Enter")
            action=s.event("advance" if line=="\n" else "select")
            if action=="save":
                if not a.checkpoint:raise ValueError("checkpoint destination required")
                raw=s.checkpoint()
                with Path(a.checkpoint).open("xb") as f:f.write(raw)
                print("Checkpoint",sha(raw),file=sys.stderr)
                return 0
            if action=="approved":
                with Path(a.output).open("xb") as f:f.write(s.result)
                print(sha(s.result));return 0
            if s.mode=="closed":return 0
        raise ValueError("event limit reached")
    except (ValueError,OSError,TypeError,KeyError,RecursionError) as e:
        print("ReadingChoice:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
