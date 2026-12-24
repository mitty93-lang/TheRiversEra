"""Explicitly save and resume a switch-only unapproved arithmetic draft."""
import argparse,json,os,sys,tempfile
from pathlib import Path
from dataclasses import asdict
from hashlib import sha256
from switchcode import Expression
from switch_history import HistorySession
from switch_digits import run
LIMIT=12_000
def encode(s):
    return (json.dumps({"schema":"switchdraft.checkpoint.v1","draft":asdict(s.expression),"undo":[asdict(x) for x in s.undo],"redo":[asdict(x) for x in s.redo]},sort_keys=True,indent=2)+"\n").encode()
def unique(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate field")
        d[k]=v
    return d
def expression(d):
    if type(d)is not dict or set(d)!={"left","operator","right"}:raise ValueError("invalid expression")
    return Expression(**d)
def restore(path,pin,s):
    if path.is_symlink() or not path.is_file():raise ValueError("existing regular checkpoint required")
    with path.open("rb") as h:b=h.read(LIMIT+1)
    if len(b)>LIMIT or sha256(b).hexdigest()!=pin:raise ValueError("checkpoint pin mismatch")
    d=json.loads(b,object_pairs_hook=unique)
    if type(d)is not dict or set(d)!={"schema","draft","undo","redo"} or d["schema"]!="switchdraft.checkpoint.v1":raise ValueError("invalid checkpoint")
    u,r=d["undo"],d["redo"]
    if type(u)is not list or type(r)is not list or len(u)+len(r)>64:raise ValueError("history exceeds bound")
    s.expression=expression(d["draft"]);s.undo=list(map(expression,u));s.redo=list(map(expression,r));s.mode="main";s.index=0;s.field=None
def save(s,path):
    if path.exists() or path.is_symlink():raise ValueError("new checkpoint destination required")
    b=encode(s);fd,tmp=tempfile.mkstemp(prefix=".switchdraft-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as h:h.write(b);h.flush();os.fsync(h.fileno())
        if Path(tmp).read_bytes()!=b:raise ValueError("checkpoint staging mismatch")
        os.link(tmp,path)
    finally:os.unlink(tmp)
    return sha256(b).hexdigest()
class ResumeSession(HistorySession):
    def __init__(self,dest=None,source=None,pin=None):
        super().__init__();self.dest=dest;self.notice=""
        if source is not None:restore(source,pin,self)
    def items(self):
        return super().items()+("save draft",) if self.mode=="main" and self.dest is not None else super().items()
    def event(self,advance):
        self.notice=""
        if self.mode=="main" and not advance and self.items()[self.index]=="save draft":
            try:self.notice="Saved unapproved draft SHA-256: "+save(self,self.dest)
            except (OSError,ValueError) as e:self.notice="Draft not saved: "+str(e)
            return
        super().event(advance)
    def prompt(self):
        return super().prompt()+(" | "+self.notice if self.notice else "")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--save",type=Path);p.add_argument("--resume",type=Path);p.add_argument("--pin");a=p.parse_args()
    if (a.resume is None)!=(a.pin is None):p.error("resume and pin required together")
    try:s=ResumeSession(a.save,a.resume,a.pin)
    except (OSError,ValueError,KeyError,TypeError,RecursionError) as e:p.exit(2,str(e)+"\n")
    return run(sys.stdin,sys.stdout,sys.stderr,lambda:s)
if __name__=="__main__":raise SystemExit(main())
