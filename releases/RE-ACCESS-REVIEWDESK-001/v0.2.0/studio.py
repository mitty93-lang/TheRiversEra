"""Local multi-document review studio; text only, with explicit approvals."""
import argparse, hashlib, json, re, sqlite3, sys
from pathlib import Path
from contextlib import closing
from reviewdesk import execute, preview
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def ident(s):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}",s): raise ValueError("invalid document or proposal identifier")
    return s
def textfile(p):
    p=Path(p)
    if p.is_symlink() or not p.is_file():raise ValueError("regular text input required")
    with p.open("rb") as f:b=f.read(16385)
    s=b.decode("utf-8")
    if len(b)>16384 or len(s)>4096:raise ValueError("input exceeds text size")
    return s
def workspace(root,create=False):
    root=Path(root)
    if root.is_symlink():raise ValueError("workspace cannot be a symlink")
    if create:
        root.mkdir(mode=0o700)
        (root/"documents").mkdir(mode=0o700);(root/"exports").mkdir(mode=0o700)
        (root/"STUDIO.json").write_text('{"schema":"reviewdesk.studio.v2"}\n')
    if not root.is_dir() or not (root/"STUDIO.json").is_file() or (root/"STUDIO.json").is_symlink():raise ValueError("initialize a new studio workspace")
    if json.loads((root/"STUDIO.json").read_text())!={"schema":"reviewdesk.studio.v2"}:raise ValueError("wrong workspace format")
    for n in ("documents","exports"):
        if (root/n).is_symlink() or not (root/n).is_dir():raise ValueError("invalid workspace directory")
    return root
def doc(root,name,existing=True):
    p=root/"documents"/(ident(name)+".sqlite")
    if p.is_symlink() or (existing and not p.is_file()):raise ValueError("document missing or unsafe")
    return p
def read(p):return execute(p,{"op":"read"})
def listdocs(root):
    out=[]
    for p in sorted((root/"documents").glob("*.sqlite")):
        d=read(doc(root,p.stem))
        out.append({"name":p.stem,"revision":d["revision"],"characters":len(d["text"])})
    return out
def history(p):
    with closing(sqlite3.connect(p)) as db:
        return [{"id":x[0],"base":x[1],"applied":x[2],"undone":x[3]} for x in db.execute("SELECT id,base,applied,undone FROM proposals ORDER BY rowid")]
def bound_preview(p,name,proposal):
    v=preview(p,ident(proposal))
    v["confirmation"]=hashlib.sha256(json.dumps([name,v["confirmation"]],ensure_ascii=True,separators=(",",":")).encode()).hexdigest()
    return v
def approve(p,name,proposal,revision,confirmation):
    v=bound_preview(p,name,proposal)
    if revision!=v["revision"] or confirmation!=v["confirmation"]:raise ValueError("approval does not match document-bound preview")
    original=preview(p,ident(proposal))
    return execute(p,dict(op="approve",id=ident(proposal),revision=revision,confirmation=original["confirmation"]))
def stage(p,proposal,text,revision):
    return execute(p,dict(op="stage",id=ident(proposal),revision=revision,text=text))
def export(root,name,revision,pin):
    p=doc(root,name)
    d=read(p)
    b=d["text"].encode("utf-8")
    if revision!=d["revision"] or hashlib.sha256(b).hexdigest()!=pin:raise ValueError("export revision or digest changed")
    dest=root/"exports"/f"{ident(name)}-r{revision}.txt"
    with dest.open("xb") as f:f.write(b)
    return {"file":dest.name,"revision":revision,"sha256":pin,"bytes":len(b)}
def snapshot(p):
    d=read(p);return {**d,"sha256":hashlib.sha256(d["text"].encode()).hexdigest()}
def command(a):
    if a.action=="init":workspace(a.workspace,True);return {"workspace":"created"}
    root=workspace(a.workspace)
    if a.action=="list":return listdocs(root)
    if a.action=="guided":return guided(root)
    p=doc(root,a.name,a.action!="create")
    if a.action=="create":
        if p.exists():raise ValueError("document already exists")
        # atomically claim new pathname; no overwrite
        with p.open("xb"):pass
        try:return execute(p,dict(op="init",text=textfile(a.file)))
        except Exception:p.unlink(missing_ok=True);raise
    if a.action=="read":return snapshot(p)
    if a.action=="history":return history(p)
    if a.action=="stage":return stage(p,a.proposal,textfile(a.file),a.revision)
    if a.action=="preview":return bound_preview(p,a.name,a.proposal)
    if a.action=="approve":return approve(p,a.name,a.proposal,a.revision,a.confirmation)
    if a.action=="undo":return execute(p,dict(op="undo",id=ident(a.proposal),revision=a.revision))
    if a.action=="export":return export(root,a.name,a.revision,a.pin)
    raise ValueError("unknown action")
def scan(labels,source=sys.stdin):
    i=0
    while True:
        print("Selected: "+labels[i]+" (Enter next, Space+Enter select)",file=sys.stderr)
        line=source.readline()
        if line=="":return None
        if line=="\n":i=(i+1)%len(labels)
        elif line==" \n":return i
        else:raise ValueError("only Enter and Space+Enter accepted")
def guided(root):
    items=listdocs(root)
    n=scan(["Quit"]+[x["name"] for x in items])
    if n is None or n==0:return {"status":"cancelled"}
    name=items[n-1]["name"];p=doc(root,name);d=read(p)
    print(json.dumps(d,ensure_ascii=True),file=sys.stderr)
    avail=[x for x in history(p) if x["base"]==d["revision"] and x["applied"] is None]
    n=scan(["Cancel"]+[x["id"] for x in avail])
    if n is None or n==0:return {"status":"cancelled"}
    proposal=avail[n-1]["id"];v=bound_preview(p,name,proposal)
    print(json.dumps(v,ensure_ascii=True,indent=2),file=sys.stderr)
    n=scan(["Cancel","Approve displayed revision"])
    if n!=1:return {"status":"cancelled"}
    return approve(p,name,proposal,v["revision"],v["confirmation"])
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("workspace",type=Path)
    q=p.add_subparsers(dest="action",required=True)
    for k in ("init","list","guided"):q.add_parser(k)
    for k in ("create","read","history","stage","preview","approve","undo","export"):
        s=q.add_parser(k);s.add_argument("name")
        if k in ("stage","preview","approve","undo"):s.add_argument("proposal")
        if k in ("create","stage"):s.add_argument("file",type=Path)
        if k in ("stage","approve","undo","export"):s.add_argument("revision",type=int)
        if k=="approve":s.add_argument("confirmation")
        if k=="export":s.add_argument("pin")
    try:print(json.dumps(command(p.parse_args()),ensure_ascii=True,indent=2,sort_keys=True))
    except (OSError,ValueError,TypeError,UnicodeError,sqlite3.Error,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
