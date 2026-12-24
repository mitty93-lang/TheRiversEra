"""SwitchDraft Text Studio: explicit local two-switch text drafting."""
import argparse,hashlib,json,os,re,sys,tempfile
from pathlib import Path
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC | The Rivers Era"
MAX_TEXT=2048; MAX_HISTORY=64; MAX_REVISION=1000000
MAIN=("letters a-i","letters j-r","letters s-z","digits","punctuation","space","newline","move","selection","delete backward","undo","redo","uppercase next","review","save draft","quit")
GROUPS={"letters a-i":tuple("abcdefghi"),"letters j-r":tuple("jklmnopqr"),"letters s-z":tuple("stuvwxyz"),"digits":tuple("0123456789"),"punctuation":tuple(".,?!:;-'()[]_/+*=<>#@")}
GROUPS={k:v+("cancel",) for k,v in GROUPS.items()}
MOVE=("left","right","line start","line end","line up","line down","document start","document end","return")
SELECT=("set anchor","clear anchor","select all","delete selected","return")
REVIEW=("return to editing","approve visible text","cancel draft")
def sha(b):return hashlib.sha256(b).hexdigest()
def text_ok(t):
    return type(t) is str and len(t)<=MAX_TEXT and all(c in "\n\t" or (ord(c)>=32 and not 0x7f<=ord(c)<=0x9f and not 0xd800<=ord(c)<=0xdfff and ord(c) not in (0x202a,0x202b,0x202c,0x202d,0x202e,0x2066,0x2067,0x2068,0x2069)) for c in t)
def canonical(v):return (json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(",",":"))+"\n").encode("ascii")
def exact_json(raw):
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise ValueError("duplicate checkpoint field")
            d[k]=v
        return d
    return json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=lambda s:(_ for _ in ()).throw(ValueError("invalid number")))
def snapshot_ok(s):
    return type(s) is list and len(s)==3 and text_ok(s[0]) and type(s[1]) is int and 0<=s[1]<=len(s[0]) and (s[2] is None or type(s[2]) is int and 0<=s[2]<=len(s[0]))
class Session:
    def __init__(self,text=""):
        if not text_ok(text):raise ValueError("invalid local text")
        self.text=text;self.cursor=len(text);self.anchor=None;self.upper=False;self.undo=[];self.redo=[];self.revision=0;self.mode="main";self.index=0;self.result=None;self.review_pin=None;self.notice=""
    def snap(self):return [self.text,self.cursor,self.anchor]
    def restore(self,s):self.text,self.cursor,self.anchor=s
    def options(self):
        return MAIN if self.mode=="main" else GROUPS.get(self.mode,MOVE if self.mode=="move" else SELECT if self.mode=="selection" else REVIEW if self.mode=="review" else ())
    def span(self):return (self.cursor,self.cursor) if self.anchor is None else tuple(sorted((self.cursor,self.anchor)))
    def goto(self,mode="main",item=None):self.mode=mode;self.index=self.options().index(item) if item in self.options() else 0
    def replace(self,value,back=False):
        if self.revision>=MAX_REVISION:self.notice="Revision limit reached";return
        a,b=self.span()
        if back and a==b:a=max(0,a-1)
        new=self.text[:a]+value+self.text[b:]
        if not text_ok(new):self.notice="Document limit reached";return
        if new==self.text:self.anchor=None;return
        self.undo=(self.undo+[self.snap()])[-MAX_HISTORY:];self.redo=[];self.text=new;self.cursor=a+len(value);self.anchor=None;self.revision+=1
    def move(self,item):
        t,p=self.text,self.cursor;start=t.rfind("\n",0,p)+1;end=t.find("\n",p);end=len(t) if end<0 else end
        if item=="left":p-=1
        elif item=="right":p+=1
        elif item=="line start":p=start
        elif item=="line end":p=end
        elif item=="document start":p=0
        elif item=="document end":p=len(t)
        elif item=="line up" and start>0:
            prev=t.rfind("\n",0,start-1)+1;p=min(start-1,prev+p-start)
        elif item=="line down" and end<len(t):
            nxt=t.find("\n",end+1);nxt=len(t) if nxt<0 else nxt;p=min(nxt,end+1+p-start)
        self.cursor=max(0,min(len(t),p))
    def event(self,advance):
        self.notice="";opts=self.options()
        if not opts:return None
        if advance:self.index=(self.index+1)%len(opts);return None
        item=opts[self.index]
        if self.mode=="main":
            if item in GROUPS or item in ("move","selection"):self.goto(item)
            elif item=="space":self.replace(" ")
            elif item=="newline":self.replace("\n")
            elif item=="delete backward":self.replace("",True)
            elif item=="uppercase next":self.upper=not self.upper
            elif item in ("undo","redo") and self.revision>=MAX_REVISION:self.notice="Revision limit reached"
            elif item=="undo" and self.undo:self.redo=(self.redo+[self.snap()])[-MAX_HISTORY:];self.restore(self.undo.pop());self.revision+=1
            elif item=="redo" and self.redo:self.undo=(self.undo+[self.snap()])[-MAX_HISTORY:];self.restore(self.redo.pop());self.revision+=1
            elif item=="review":self.review_pin=sha(self.text.encode("utf-8"));self.goto("review")
            elif item=="save draft":return "save"
            elif item=="quit":self.goto("closed")
        elif self.mode in GROUPS:
            mode=self.mode
            if item!="cancel":
                value=item.upper() if self.upper else item
                self.replace(value)
                if item.isalpha():self.upper=False
            self.goto("main",mode)
        elif self.mode=="move":
            if item=="return":self.goto("main","move")
            else:self.move(item)
        elif self.mode=="selection":
            if item=="set anchor":self.anchor=self.cursor
            elif item=="clear anchor":self.anchor=None
            elif item=="select all":self.anchor=0;self.cursor=len(self.text)
            elif item=="delete selected":
                if self.anchor is not None and self.anchor!=self.cursor:self.replace("")
            else:self.goto("main","selection")
        elif self.mode=="review":
            if item=="return to editing":self.review_pin=None;self.goto("main","review")
            elif item=="cancel draft":self.review_pin=None;self.goto("closed")
            elif self.review_pin==sha(self.text.encode("utf-8")):self.result=self.text;self.goto("approved");return "approved"
            else:raise ValueError("review text changed")
        return None
    def checkpoint(self):
        return {"schema":"switchdraft.text.v1","draft":self.snap(),"upper":self.upper,"revision":self.revision,"undo":self.undo,"redo":self.redo}
    @classmethod
    def from_checkpoint(cls,raw,pin):
        if len(raw)>2*1024*1024 or not re.fullmatch("[0-9a-f]{64}",pin or "") or sha(raw)!=pin:raise ValueError("checkpoint pin mismatch")
        v=exact_json(raw)
        if canonical(v)!=raw:raise ValueError("noncanonical checkpoint")
        if type(v) is not dict or set(v)!={"schema","draft","upper","revision","undo","redo"} or v["schema"]!="switchdraft.text.v1" or not snapshot_ok(v["draft"]) or type(v["upper"]) is not bool or type(v["revision"]) is not int or not 0<=v["revision"]<=MAX_REVISION:raise ValueError("invalid checkpoint")
        for k in ("undo","redo"):
            if type(v[k]) is not list or len(v[k])>MAX_HISTORY or not all(snapshot_ok(s) for s in v[k]):raise ValueError("invalid history")
        if len(v["undo"])+len(v["redo"])>MAX_HISTORY:raise ValueError("invalid combined history")
        obj=cls();obj.restore(v["draft"]);obj.upper=v["upper"];obj.revision=v["revision"];obj.undo=v["undo"];obj.redo=v["redo"];return obj
    def display(self):
        a,b=self.span();return {"draft":self.text,"cursor":self.cursor,"selection":[a,b],"revision":self.revision,"uppercase":self.upper,"mode":self.mode,"choice":self.options()[self.index] if self.options() else None,"undo":len(self.undo),"redo":len(self.redo),"review_sha256":self.review_pin,"notice":self.notice}
def bounded(path,limit):
    if not path.is_file() or path.is_symlink():raise ValueError("regular input required")
    with path.open("rb") as f:raw=f.read(limit+1)
    if len(raw)>limit:raise ValueError("input exceeds limit")
    return raw
def fresh_file(path,raw,suffix):
    if path.suffix.lower()!=suffix or path.exists() or path.is_symlink() or not path.parent.is_dir():raise ValueError("fresh "+suffix+" destination required")
    with tempfile.TemporaryDirectory(dir=path.parent) as td:
        p=Path(td)/"staged"
        with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
        p.chmod(0o600);os.link(p,path)
    return sha(raw)
def main(argv=None,inp=None,out=None,err=None):
    inp=sys.stdin if inp is None else inp;out=sys.stdout if out is None else out;err=sys.stderr if err is None else err
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group();g.add_argument("--input",type=Path);g.add_argument("--resume",type=Path);g.add_argument("--verify",type=Path);p.add_argument("--pin");p.add_argument("--checkpoint",type=Path);p.add_argument("--output",type=Path);a=p.parse_args(argv)
    try:
        if a.verify:
            if a.checkpoint or a.output or not re.fullmatch("[0-9a-f]{64}",a.pin or ""):raise ValueError("verify requires exact pin only")
            body=bounded(a.verify,MAX_TEXT*4)
            if sha(body)!=a.pin or not text_ok(body.decode("utf-8")):raise ValueError("approved text pin mismatch")
            print(json.dumps({"sha256":a.pin,"bytes":len(body),"credit":CREDIT}),file=out);return 0
        if bool(a.resume)!=bool(a.pin):raise ValueError("resume requires exact pin")
        if a.checkpoint and a.output and a.checkpoint.resolve()==a.output.resolve():raise ValueError("separate draft and output paths")
        for dest,suffix in ((a.checkpoint,".json"),(a.output,".txt")):
            if dest and (dest.exists() or dest.is_symlink() or dest.suffix.lower()!=suffix or not dest.parent.is_dir()):raise ValueError("fresh "+suffix+" destination required")
        s=Session.from_checkpoint(bounded(a.resume,2*1024*1024),a.pin) if a.resume else Session(bounded(a.input,MAX_TEXT*4).decode("utf-8") if a.input else "")
        print(CREDIT,file=err);print("Enter advances; Space then Enter selects. Text is escaped on display; never executed.",file=err)
        print(json.dumps(s.display(),ensure_ascii=True),file=err)
        for line in inp:
            if line not in ("\n"," \n"):print("Use only Enter or Space then Enter",file=err);continue
            action=s.event(line=="\n");print(json.dumps(s.display(),ensure_ascii=True),file=err)
            if action=="save":
                if not a.checkpoint:print("No checkpoint destination selected",file=err)
                else:
                    try:print("Checkpoint SHA-256: "+fresh_file(a.checkpoint,canonical(s.checkpoint()),".json"),file=err)
                    except (ValueError,OSError) as e:print("Checkpoint unchanged: "+str(e),file=err)
            if s.mode=="closed":return 1
            if action=="approved":
                body=s.result.encode("utf-8")
                if a.output:print("Approved SHA-256: "+fresh_file(a.output,body,".txt"),file=err)
                out.write(s.result);return 0
        return 1
    except (ValueError,OSError,UnicodeError,RecursionError) as e:print(str(e),file=err);return 2
if __name__=="__main__":raise SystemExit(main())
