"""Abstract classroom stored-tone arrays: distribution versus arrangement."""
from fractions import Fraction
from pathlib import Path
import argparse,base64,hashlib,json,re,struct,sys
from upstream.grayledger import audit
ROOT=Path(__file__).resolve().parent
SCHEMA="rivers.tonegrid.lesson.v1"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(o):return (json.dumps(o,sort_keys=True,ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
def unique(pairs):
    o={}
    for k,v in pairs:
        if k in o:raise ValueError("duplicate field")
        o[k]=v
    return o
def fields(o,keys):
    if type(o) is not dict or set(o)!=set(keys):raise ValueError("unexpected fields")
def grid(g,m):
    if type(g) is not list or not 1<=len(g)<=8 or type(g[0]) is not list or not 1<=len(g[0])<=8:raise ValueError("abstract grid 1–8 rows/columns")
    w=len(g[0])
    if any(type(row) is not list or len(row)!=w or any(type(x) is not int or not 0<=x<=m for x in row) for row in g):raise ValueError("grid must be rectangular bounded integers")
    return g
def describe(g,m):
    h=len(g);w=len(g[0]);v=[x for row in g for x in row];counts={}
    for x in v:counts[str(x)]=counts.get(str(x),0)+1
    # Encode this invented number table only as an in-memory native fixture.
    raster=bytes(v) if m<256 else struct.pack(">"+str(len(v))+"H",*v)
    raw=f"P5\n{w} {h}\n{m}\n".encode("ascii")+raster
    native=audit(raw)
    horizontal=sum(abs(row[j]-row[j+1]) for row in g for j in range(w-1))
    vertical=sum(abs(g[i][j]-g[i+1][j]) for i in range(h-1) for j in range(w))
    if native["mean_sample_exact"]!=str(Fraction(sum(v),len(v))) or sum(native["histogram_16"])!=len(v):raise ValueError("native checksum mismatch")
    return {"grid":g,"exact_frequencies":counts,"row_sums":list(map(sum,g)),"column_sums":[sum(row[j] for row in g) for j in range(w)],"horizontal_neighbor_absolute_sum":horizontal,"vertical_neighbor_absolute_sum":vertical,"native_fixture_sha256":sha(raw),"native":native}
def analyze(raw):
    if len(raw)>32768:raise ValueError("lesson exceeds 32 KiB")
    o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("invalid number")))
    fields(o,("schema","cases"))
    if o["schema"]!=SCHEMA or type(o["cases"]) is not list or not 1<=len(o["cases"])<=8:raise ValueError("bad lesson")
    rows=[];seen=set()
    for c in o["cases"]:
        fields(c,("id","maxval","left","right"))
        i=c["id"];m=c["maxval"]
        if type(i) is not str or not re.fullmatch("case-[a-z][a-z0-9-]{0,29}",i) or i in seen:raise ValueError("invalid/duplicate case id")
        seen.add(i)
        if type(m) is not int or not 1<=m<=65535:raise ValueError("maxval outside 1–65535")
        a,b=grid(c["left"],m),grid(c["right"],m)
        if (len(a),len(a[0]))!=(len(b),len(b[0])):raise ValueError("matching grid dimensions required")
        left,right=describe(a,m),describe(b,m)
        changed=[{"row":r+1,"column":j+1,"left":x,"right":b[r][j],"difference":b[r][j]-x} for r,row in enumerate(a) for j,x in enumerate(row) if x!=b[r][j]]
        rows.append({"id":i,"maxval":m,"left":left,"right":right,"comparison":{"coarse_histogram_equal":left["native"]["histogram_16"]==right["native"]["histogram_16"],"exact_frequency_equal":left["exact_frequencies"]==right["exact_frequencies"],"identical_arrangement":not changed,"changed_cells":changed,"changed_count":len(changed),"absolute_difference_sum":sum(abs(x["difference"]) for x in changed)}})
    return {"schema":"rivers.tonegrid.report.v1","source_base64":base64.b64encode(raw).decode(),"source_sha256":sha(raw),"engine_sha256":sha(Path(__file__).read_bytes()),"grayledger_sha256":sha((ROOT/"upstream/grayledger.py").read_bytes()),"credit":"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC","cases":rows}
def read(path,limit):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:r=f.read(limit+1)
    if len(r)>limit:raise ValueError("file too large")
    return r
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="action",required=True)
    q=s.add_parser("study");q.add_argument("lesson");q.add_argument("report")
    q=s.add_parser("verify");q.add_argument("report");q.add_argument("pin")
    a=p.parse_args()
    try:
        if a.action=="study":
            raw=canonical(analyze(read(a.lesson,32768)))
            with Path(a.report).open("xb") as f:f.write(raw)
            print(sha(raw));return 0
        raw=read(a.report,1048576)
        if sha(raw)!=a.pin:raise ValueError("report pin mismatch")
        o=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
        if raw!=canonical(analyze(base64.b64decode(o["source_base64"],validate=True))):raise ValueError("report replay mismatch")
        print("Verified",a.pin);return 0
    except (ValueError,OSError,KeyError,TypeError,RecursionError) as e:
        print("ToneGrid Studio:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
