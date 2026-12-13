"""PageNest: plan or audit booklet page placement without contacting a printer."""
import argparse,csv,io,json,re,sys
from pathlib import Path
FIELDS=("signature","sheet","side","left","right")
SIDES=("front","back")
MAX_PAGES=10000
MAX_LABEL=999999

def positive(n,limit,name):
    if type(n) is not int or not 1<=n<=limit:raise ValueError(f"{name} must be an integer from 1 to {limit}")
    return n

def plan(pages,first,signature_pages,binding,tail):
    positive(pages,MAX_PAGES,"page count")
    positive(first,MAX_LABEL,"start page")
    if first+pages-1>MAX_LABEL:raise ValueError("last page label must not exceed 999999")
    if signature_pages is not None:
        positive(signature_pages,128,"signature pages")
        if signature_pages%4:raise ValueError("signature pages must be divisible by four")
    if binding not in ("left","right") or tail not in ("minimal","full"):
        raise ValueError("invalid binding or tail")
    if tail=="full" and signature_pages is None:raise ValueError("full tail needs --signature-pages")
    chunk=signature_pages or pages
    output=[];sigs=[]
    for i,base in enumerate(range(0,pages,chunk),1):
        length=min(chunk,pages-base)
        padded=chunk if tail=="full" else 4*((length+3)//4)
        positions=list(range(first+base,first+base+length))+[None]*(padded-length)
        for j in range(padded//4):
            pairs=((positions[-1-2*j],positions[2*j]),(positions[2*j+1],positions[-2-2*j]))
            for side,pair in zip(SIDES,pairs,strict=True):
                left,right=pair if binding=="left" else pair[::-1]
                output.append({"signature":i,"sheet":j+1,"side":side,"left":left,"right":right})
        sigs.append({"signature":i,"first_logical_page":positions[0],"last_logical_page":positions[length-1],
                     "logical_pages":length,"blank_positions":padded-length,"sheets":padded//4})
    return {"schema":"pagenest.plan.v1","binding":binding,"tail":tail,"logical_pages":pages,
            "first_logical_page":first,"sheets":len(output)//2,"blank_positions":sum(s["blank_positions"] for s in sigs),
            "signature_pages":signature_pages,"signatures":sigs,"placements":output}

def csv_data(report):
    s=io.StringIO(newline="")
    w=csv.DictWriter(s,fieldnames=FIELDS,lineterminator="\n")
    w.writeheader();w.writerows(report["placements"])
    return s.getvalue()

DIGITS=re.compile(r"[1-9][0-9]{0,5}")
def measured_int(x,name):
    if not DIGITS.fullmatch(x):raise ValueError(f"invalid {name} value")
    return int(x)

def load_layout(raw):
    reader=csv.reader(io.StringIO(raw,newline=""),strict=True)
    if next(reader,[])!=list(FIELDS):raise ValueError("CSV header must be signature,sheet,side,left,right")
    data={}
    for row in reader:
        if len(data)>=25000:raise ValueError("too many placement rows")
        if len(row)!=5 or row[2] not in SIDES:
            raise ValueError(f"invalid placement on CSV line {reader.line_num}")
        k=(measured_int(row[0],"signature"),measured_int(row[1],"sheet"),row[2])
        if k in data:raise ValueError(f"duplicate placement on CSV line {reader.line_num}")
        data[k]=tuple(measured_int(x,"page label") if x else None for x in row[3:])
    return data

def audit(report,actual):
    model={(r["signature"],r["sheet"],r["side"]):(r["left"],r["right"]) for r in report["placements"]}
    differences=[]
    for k in sorted(set(model)|set(actual),key=lambda k:(k[0],k[1],SIDES.index(k[2]))):
        want=model.get(k)
        got=actual.get(k)
        if want!=got:
            differences.append({"signature":k[0],"sheet":k[1],"side":k[2],
                                "expected":want,"actual":got,
                                "issue":"missing_side" if got is None else "extra_side" if want is None else "wrong_page_placement"})
    return {"schema":"pagenest.audit.v1","passes":not differences,"expected_sides":len(model),
            "actual_sides":len(actual),"differences":differences}

def text(report):
    lines=[f"{report['logical_pages']} pages, {report['sheets']} sheets, {report['blank_positions']} blanks, {report['binding']}-side binding."]
    for r in report["placements"]:
        l="blank" if r["left"] is None else str(r["left"])
        q="blank" if r["right"] is None else str(r["right"])
        lines.append(f"Signature {r['signature']}, sheet {r['sheet']}, {r['side']}: left {l}; right {q}")
    return "\n".join(lines)+"\n"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    subs=p.add_subparsers(dest="command",required=True)
    for command in ("plan","audit"):
        d=subs.add_parser(command)
        d.add_argument("pages",type=int)
        d.add_argument("--start-page",type=int,default=1)
        d.add_argument("--signature-pages",type=int)
        d.add_argument("--binding",choices=("left","right"),default="left")
        d.add_argument("--tail",choices=("minimal","full"),default="minimal")
        if command=="plan":d.add_argument("--format",choices=("text","json","csv"),default="text")
        else:d.add_argument("--layout",type=Path,required=True)
    a=p.parse_args()
    try:
        expected=plan(a.pages,a.start_page,a.signature_pages,a.binding,a.tail)
        if a.command=="audit":
            with a.layout.open("rb") as f:raw=f.read(1_000_001)
            if len(raw)>1_000_000:raise ValueError("layout exceeds 1 MB")
            result=audit(expected,load_layout(raw.decode("utf-8-sig")))
            print(json.dumps(result,indent=2,sort_keys=True))
            return 0 if result["passes"] else 1
        if a.format=="json":print(json.dumps(expected,indent=2,sort_keys=True))
        else:print(csv_data(expected) if a.format=="csv" else text(expected),end="")
    except (OSError,ValueError,csv.Error) as exc:
        p.exit(2,f"pagenest: {exc}\n")
    return 0

if __name__=="__main__":sys.exit(main())

