"""Offline fictional classroom table navigation and comparison."""
from upstream.chartteller import dataset,dec
from upstream.textdraft import exact_json,canonical,sha,text_ok
from decimal import localcontext
from fractions import Fraction
from pathlib import Path
import argparse,base64,csv,json,sys
LIMIT=65536
MAX_ACTIONS=10000
OPTIONS=("next row","previous row","next series","previous series","mark or unmark cell","review marked cells","quit")
REVIEW=("return to table","approve marked cell record","cancel session")
def parse(raw,meta):
    if max(len(raw),len(meta))>LIMIT:raise ValueError("source exceeds 64 KiB")
    obj=exact_json(meta)
    title,units,cadence,dates,data,kind=dataset(raw.decode("utf-8"),obj)
    if len(dates)>20 or len(units)>6:raise ValueError("classroom table limit 20 rows and 6 series")
    if not all(text_ok(v) for v in [title,*units,*units.values()]):raise ValueError("unsafe display text")
    return title,units,dates,data
class Session:
    def __init__(self,raw,meta):
        self.raw=raw;self.meta=meta
        self.title,self.units,self.dates,self.data=parse(raw,meta)
        self.names=list(self.units);self.row=0;self.col=0;self.mode="table";self.index=0
        self.marks=[];self.events=[];self.result=None;self.review_pin=None
    def opts(self):
        return OPTIONS if self.mode=="table" else REVIEW if self.mode=="review" else ()
    def cell(self,r,c):
        name=self.names[c];v=self.data[name][r]
        return {"date":str(self.dates[r]),"series":name,"unit":self.units[name],"value":None if v is None else dec(v)}
    def body(self):
        cells=[self.cell(*x) for x in self.marks]
        pairs=[]
        for i,left in enumerate(cells):
            for j,right in enumerate(cells[i+1:],i+1):
                if left["unit"]!=right["unit"]:kind="different units";delta=None
                elif left["value"] is None or right["value"] is None:kind="missing value";delta=None
                else:
                    kind="comparable"
                    with localcontext() as ctx:
                        ctx.prec=60
                        from decimal import Decimal
                        delta=dec(Decimal(right["value"])-Decimal(left["value"]))
                pairs.append({"left":i,"right":j,"kind":kind,"right_minus_left":delta})
        return {"schema":"rivers.tabletrail.record.v1","table_sha256":sha(self.raw),"metadata_sha256":sha(self.meta),"table_base64":base64.b64encode(self.raw).decode(),"metadata_base64":base64.b64encode(self.meta).decode(),"events":self.events,"title":self.title,"marked_cells":cells,"comparisons":pairs,"credit":"Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"}
    def review_body(self):
        v=self.body();v.pop("events");return v
    def view(self):
        review=None
        if self.mode=="review":
            data=self.review_body();review={k:data[k] for k in ("title","marked_cells","comparisons")}
        return {"mode":self.mode,"row":self.row+1,"rows":len(self.dates),"series":self.col+1,"series_count":len(self.names),"title":self.title,"cell":self.cell(self.row,self.col),"marked":(self.row,self.col) in self.marks,"marks":len(self.marks),"option":self.opts()[self.index] if self.opts() else None,"review":review}
    def event(self,key):
        if key not in ("advance","select") or not self.opts() or len(self.events)>=MAX_ACTIONS:raise ValueError("invalid or excessive event")
        self.events.append(key)
        if key=="advance":self.index=(self.index+1)%len(self.opts());return
        i=self.index;self.index=0
        if self.mode=="table":
            if i==0:self.row=(self.row+1)%len(self.dates)
            elif i==1:self.row=(self.row-1)%len(self.dates)
            elif i==2:self.col=(self.col+1)%len(self.names)
            elif i==3:self.col=(self.col-1)%len(self.names)
            elif i==4:
                pos=(self.row,self.col)
                if pos in self.marks:self.marks.remove(pos)
                elif len(self.marks)>=8:raise ValueError("maximum 8 marked cells")
                else:self.marks.append(pos)
            elif i==5:self.mode="review";self.review_pin=sha(canonical(self.review_body()))
            else:self.mode="closed"
        elif i==0:self.mode="table";self.review_pin=None
        elif i==2:self.mode="closed";self.review_pin=None
        else:
            if sha(canonical(self.review_body()))!=self.review_pin:raise ValueError("review changed")
            self.result=canonical(self.body());self.mode="approved";return "approved"
def read(path,limit):
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("regular local file required")
    with p.open("rb") as f:r=f.read(limit+1)
    if len(r)>limit:raise ValueError("file too large")
    return r
def verify(raw,pin):
    if sha(raw)!=pin:raise ValueError("record pin mismatch")
    obj=exact_json(raw)
    if type(obj) is not dict or obj.get("schema")!="rivers.tabletrail.record.v1" or type(obj.get("events")) is not list:raise ValueError("invalid record")
    s=Session(base64.b64decode(obj["table_base64"],validate=True),base64.b64decode(obj["metadata_base64"],validate=True))
    for key in obj["events"]:s.event(key)
    if s.mode!="approved" or s.result!=raw:raise ValueError("record replay mismatch")
    return s
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="action",required=True)
    q=sub.add_parser("study");q.add_argument("table");q.add_argument("metadata");q.add_argument("output")
    q=sub.add_parser("verify");q.add_argument("record");q.add_argument("pin")
    a=p.parse_args()
    try:
        if a.action=="verify":
            verify(read(a.record,524288),a.pin);print("Verified",a.pin);return 0
        s=Session(read(a.table,LIMIT),read(a.metadata,LIMIT))
        for _ in range(MAX_ACTIONS+1):
            print(json.dumps(s.view(),ensure_ascii=True),file=sys.stderr,flush=True)
            line=sys.stdin.readline()
            if line=="":return 0
            if line not in ("\n"," \n"):raise ValueError("only Enter or Space then Enter")
            if s.event("advance" if line=="\n" else "select")=="approved":
                with Path(a.output).open("xb") as f:f.write(s.result)
                print(sha(s.result));return 0
            if s.mode=="closed":return 0
        raise ValueError("event limit")
    except (ValueError,OSError,KeyError,TypeError,RecursionError,csv.Error) as e:
        print("TableTrail:",e,file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
