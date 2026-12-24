"""Complete local two-switch text drafting, saved draft and approved export."""
import argparse,sys,io,os,tempfile,json,hashlib
from pathlib import Path
from switch_resume import ResumeSession
from switch_digits import run
from switchcode import CREDIT,EXPR
def sha(b):return hashlib.sha256(b).hexdigest()
def export(dest,body):
    if dest.suffix.lower()!=".txt" or dest.exists() or dest.is_symlink() or not dest.parent.is_dir():raise ValueError("fresh .txt output destination required")
    with tempfile.TemporaryDirectory(dir=dest.parent) as td:
        p=Path(td)/"approved.txt"
        with p.open("xb") as f:f.write(body);f.flush();os.fsync(f.fileno())
        p.chmod(0o600)
        if p.read_bytes()!=body:raise ValueError("staged export mismatch")
        os.link(p,dest)
    return sha(body)
def verified_text(p,pin):
    if p.is_symlink() or not p.is_file():raise ValueError("regular approved text file required")
    with p.open("rb") as f:b=f.read(81)
    if len(b)>80 or sha(b)!=pin or not b.endswith(b"\n"):raise ValueError("approved text pin mismatch")
    s=b.decode("ascii").rstrip("\n")
    if not EXPR.fullmatch(s) or not s==s.strip() or "\n" in s:raise ValueError("invalid approved text")
    return {"schema":"switchdraft.approved-text.v2","sha256":pin,"bytes":len(b),"expression":s,"credit":CREDIT}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--save",type=Path);p.add_argument("--resume",type=Path);p.add_argument("--pin");p.add_argument("--output",type=Path);p.add_argument("--verify",type=Path);a=p.parse_args()
    try:
        if a.verify is not None:
            if not a.pin or any(x is not None for x in (a.save,a.resume,a.output)):raise ValueError("use --verify with exact --pin only")
            print(json.dumps(verified_text(a.verify,a.pin),sort_keys=True,indent=2));return 0
        if (a.resume is None)!=(a.pin is None):raise ValueError("resume and pin required together")
        if a.output is not None and (a.output.exists() or a.output.is_symlink() or a.output.suffix.lower()!=".txt" or not a.output.parent.is_dir()):raise ValueError("fresh .txt destination required")
        if a.output is not None and a.save is not None and a.output.resolve()==a.save.resolve():raise ValueError("draft and approved output must be separate")
        s=ResumeSession(a.save,a.resume,a.pin);buffer=io.StringIO()
        ret=run(sys.stdin,buffer,sys.stderr,lambda:s)
        if ret!=0:return ret
        body=buffer.getvalue().encode("ascii")
        if a.output is not None:
            pin=export(a.output,body)
            verified_text(a.output,pin)
            print("Approved text SHA-256: "+pin,file=sys.stderr)
        sys.stdout.write(body.decode("ascii"));sys.stdout.flush();return 0
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
