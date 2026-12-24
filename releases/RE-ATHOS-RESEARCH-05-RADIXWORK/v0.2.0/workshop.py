"""Classroom positional fractions: cross-base exercises and exact answer feedback."""
import argparse,hashlib,html,json,re
from fractions import Fraction as F
from pathlib import Path
from radixwork import expand
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
ID=re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}")
NOTATION=re.compile(r"(-?)([0-9A-Z]+)(?:\.([0-9A-Z]*)(?:\(([0-9A-Z]+)\))?)?")
def unique(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate JSON key")
        d[k]=v
    return d
def read(path):
    with path.open("rb") as f:b=f.read(100001)
    if len(b)>100000:raise ValueError("JSON exceeds 100000 bytes")
    return b,json.loads(b,object_pairs_hook=unique)
def text_value(s,b):
    if type(s)is not str or len(s)>180:raise ValueError("answer must be bounded positional notation")
    m=NOTATION.fullmatch(s)
    if not m:raise ValueError("invalid positional notation")
    sign,i,p,r=m.groups();p=p or "";r=r or ""
    v=F(int(i,b))+F(int(p or "0",b),b**len(p))
    if r:v+=F(int(r,b),b**len(p)*(b**len(r)-1))
    return -v if sign else v
def reference(e):
    b=e["base"];p=e["prefix"];r=e["repeat"];sign=-1 if e["sign"]=="-" else 1
    integer=sign*F(int(e["integer"],b));prefix=sign*F(int(p or "0",b),b**len(p))
    repeat=sign*F(int(r,b),b**len(p)*(b**len(r)-1)) if r else F(0)
    tail=sign*F(e["tail_remainder"],e["tail_denominator"]*b**len(p)) if e["status"]=="truncated" else F(0)
    result=integer+prefix+repeat+tail
    if result!=F(e["fraction"]):raise ValueError("native arithmetic reconstruction failed")
    notation=("-" if sign<0 else "")+e["integer"]+("."+p+("("+r+")" if r else "") if p or r else "")
    return {"native":e,"display":notation,"integer_value":str(integer),"prefix_value":str(prefix),"repeat_value":str(repeat),"unshown_tail":str(tail),"reconstructed":str(result)}
def load_cases(doc):
    if type(doc)is not dict or set(doc)!={"cases"} or type(doc["cases"])is not list or not 1<=len(doc["cases"])<=40:raise ValueError("expected 1–40 cases")
    keys=set();rows=[]
    for x in doc["cases"]:
        if type(x)is not dict or set(x)!={"id","fraction","base","max_digits"} or type(x["id"])is not str or not ID.fullmatch(x["id"]) or x["id"] in keys:raise ValueError("invalid case")
        if type(x["max_digits"])is not int or not 0<=x["max_digits"]<=128:raise ValueError("digit budget 0–128")
        if type(x["base"])is not int or not 2<=x["base"]<=16:raise ValueError("classroom base 2–16")
        z=x["fraction"]
        if type(z)is not str or not re.fullmatch(r"[+-]?[0-9]{1,5}(?:/[1-9][0-9]{0,3})?",z):raise ValueError("classroom numerator ≤5 digits, denominator ≤4 digits")
        e=expand({k:v for k,v in x.items() if k!="id"})
        keys.add(x["id"]);rows.append({"id":x["id"],"request":x,"reference":reference(e)})
    return rows
def evaluate(cases,answers):
    if type(answers)is not dict or set(answers)!={x["id"] for x in cases}:raise ValueError("answer object must contain each case ID")
    result=[]
    for c in cases:
        r=c["reference"];s=answers[c["id"]]
        if type(s)is not str:raise ValueError("answer must be string")
        v=text_value(s,c["request"]["base"]);expected=F(r["reconstructed"])
        if v==expected:status="exact"
        elif r["native"]["status"]=="truncated" and s==r["display"]:status="correct_display_with_unshown_tail"
        else:status="different"
        result.append({"id":c["id"],"answer":s,"answer_value":str(v),"target_value":str(expected),"difference":str(v-expected),"status":status})
    return result
def wire(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def page(title,body):
    esc=html.escape
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+esc(title)+'</title><style>body{font:17px system-ui;max-width:900px;margin:auto;padding:1rem;color:#17364e}table{border-collapse:collapse;width:100%}td,th{padding:.5rem;border:1px solid #a8bac7;text-align:left;overflow-wrap:anywhere}section{break-inside:avoid;margin-bottom:1rem}code{overflow-wrap:anywhere}</style><h1>'+esc(title)+'</h1>'+body+'<p>'+CREDIT+'</p></html>').encode()
def handout(cases):
    b='<p>Write the fraction in the requested base. Parentheses mark digits that repeat. If the digit budget ends first, write the available prefix and explain the omitted tail.</p>'
    for c in cases:
        z=c["request"];b+='<section><h2>'+html.escape(c["id"])+'</h2><p>Fraction '+html.escape(z["fraction"])+'; base '+str(z["base"])+'; budget '+str(z["max_digits"])+' fractional digits.</p><p>Answer: __________________________</p><p>Working: __________________________</p></section>'
    return page("RadixWork classroom exercise",b)
def feedback(cases,result):
    b='<p>Each reference is reconstructed as integer + finite prefix + repeating contribution + unshown tail. Parentheses indicate repetition; a truncated display alone is not the exact fraction.</p>'
    for c,f in zip(cases,result):
        r=c["reference"];b+='<section><h2>'+html.escape(c["id"])+'</h2><p>Answer: <code>'+html.escape(f["answer"])+'</code>; status: '+f["status"]+'</p><p>Native display: <code>'+html.escape(r["display"])+'</code> ('+r["native"]["status"]+')</p><table><tbody>'
        for k in ("integer_value","prefix_value","repeat_value","unshown_tail","reconstructed"):
            b+='<tr><th>'+k.replace("_"," ")+'</th><td>'+html.escape(r[k])+'</td></tr>'
        b+='<tr><th>Answer value</th><td>'+f["answer_value"]+'</td></tr><tr><th>Signed difference</th><td>'+f["difference"]+'</td></tr></tbody></table></section>'
    return page("RadixWork exact feedback",b)
def main():
    p=argparse.ArgumentParser(description=__doc__);q=p.add_subparsers(dest="cmd",required=True)
    h=q.add_parser("handout");h.add_argument("lesson",type=Path);h.add_argument("output",type=Path)
    for cmd in ("check","verify"):
        z=q.add_parser(cmd);z.add_argument("lesson",type=Path);z.add_argument("answers",type=Path);z.add_argument("folder",type=Path)
    a=p.parse_args()
    try:
        raw,doc=read(a.lesson);cases=load_cases(doc)
        if a.cmd=="handout":
            with a.output.open("xb") as f:f.write(handout(cases))
            print(json.dumps({"cases":len(cases),"created":a.output.name}));return
        ar,answers=read(a.answers);result=evaluate(cases,answers)
        receipt={"schema":"athos.radixwork.lesson.v1","lesson_sha256":hashlib.sha256(raw).hexdigest(),"answers_sha256":hashlib.sha256(ar).hexdigest(),"cases":cases,"feedback":result}
        files={"result.json":wire(receipt),"feedback.html":feedback(cases,result)}
        if a.cmd=="check":
            a.folder.mkdir()
            for n,b in files.items():
                with (a.folder/n).open("xb") as f:f.write(b)
        elif any((a.folder/n).read_bytes()!=b for n,b in files.items()):raise ValueError("saved feedback differs")
        print(json.dumps({"action":a.cmd,"counts":{k:sum(x["status"]==k for x in result) for k in ("exact","correct_display_with_unshown_tail","different")}},sort_keys=True))
    except (OSError,ValueError,TypeError,KeyError,ZeroDivisionError,RecursionError) as e:p.exit(2,str(e)+"\n")
if __name__=="__main__":main()
