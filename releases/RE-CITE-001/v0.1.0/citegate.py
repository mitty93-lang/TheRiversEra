"""Review citation claims against saved DOI registry metadata without network access."""
import argparse,hashlib,json,re,unicodedata
from pathlib import Path

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError("duplicate JSON key "+k)
        out[k]=v
    return out

def read(p):
    with Path(p).open("rb") as f: raw=f.read(2_000_001)
    if len(raw)>2_000_000: raise ValueError("input exceeds 2 MB")
    return json.loads(raw,object_pairs_hook=unique),hashlib.sha256(raw).hexdigest()

def doi(value):
    if not isinstance(value,str): raise ValueError("DOI must be text")
    s=re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)","",value.strip(),flags=re.I)
    if not re.fullmatch(r"10\.[0-9]{4,9}/[^\s\u0000-\u001f]{1,220}",s):
        raise ValueError("invalid DOI")
    return s.lower()

def normalized(s):
    if not isinstance(s,str): raise ValueError("expected text")
    return " ".join(unicodedata.normalize("NFC",s).split()).casefold()

def metadata(obj):
    if obj.get("status")=="ok" and obj.get("message-type")=="work":
        x=obj["message"]
        y=x.get("published",{}).get("date-parts",[])
        title=x.get("title",[])
        return doi(x["DOI"]),"crossref",title[0] if title else None,y[0][0] if y and y[0] else None,x.get("type"),x.get("publisher")
    data=obj.get("data",{})
    if isinstance(data,dict) and data.get("type")=="dois":
        x=data["attributes"]
        d=doi(x["doi"])
        if doi(data["id"])!=d: raise ValueError("DataCite payload has conflicting DOIs")
        t=[e["title"] for e in x.get("titles",[]) if not e.get("titleType")]
        pub=x.get("publisher")
        if isinstance(pub,dict): pub=pub.get("name")
        return d,"datacite",t[0] if t else None,x.get("publicationYear"),x.get("types",{}).get("resourceTypeGeneral"),pub
    raise ValueError("expected Crossref work or DataCite DOI payload")

def review(claim_file,snapshots):
    claims,digest=read(claim_file)
    if not isinstance(claims,list) or not 1<=len(claims)<=500 or not 1<=len(snapshots)<=500:
        raise ValueError("expected 1–500 citations and 1–500 snapshots")
    registry={}
    for f in snapshots:
        obj,sha=read(f)
        d,provider,title,year,kind,pub=metadata(obj)
        if d in registry: raise ValueError("multiple snapshots for "+d)
        registry[d]=(provider,sha,{"title":title,"year":year,"type":kind,"publisher":pub})
    items=[]
    seen=set()
    for c in claims:
        if not isinstance(c,dict) or set(c)!={"doi","title","year","type","publisher"}: raise ValueError("invalid citation fields")
        d=doi(c["doi"])
        if d in seen: raise ValueError("duplicate citation DOI "+d)
        seen.add(d)
        if any(not normalized(c[k]) for k in ("title","type","publisher")) or type(c["year"]) is not int or not 1000<=c["year"]<=9999:
            raise ValueError("citation title, type, publisher and four-digit year are required")
        if d not in registry:
            items.append({"doi":d,"status":"missing-snapshot"})
            continue
        provider,sha,v=registry[d]
        fields={}
        for k,value in v.items():
            if value is None:
                outcome="missing-registry-field"
            elif k=="year":
                if type(value) is not int: raise ValueError("registry year must be numeric")
                outcome="match" if c[k]==value else "difference"
            else:
                outcome="match" if normalized(c[k])==normalized(value) else "difference"
            fields[k]={"status":outcome,"claim":c[k],"registry":value}
        items.append({"doi":d,"status":"matched" if all(x["status"]=="match" for x in fields.values()) else "review",
                      "agency":provider,"snapshot_sha256":sha,"fields":fields})
    return {"schema":"citegate/1","claims_sha256":digest,"results":sorted(items,key=lambda x:x["doi"]),
            "unused_snapshots":sorted(set(registry)-seen)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("claims");p.add_argument("snapshots",nargs="+");p.add_argument("--strict",action="store_true")
    a=p.parse_args()
    try: result=review(a.claims,a.snapshots)
    except (ValueError,KeyError,IndexError,TypeError,AttributeError,OSError) as e: p.error(str(e))
    print(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2))
    return 1 if a.strict and (result["unused_snapshots"] or any(i["status"]!="matched" for i in result["results"])) else 0

if __name__=="__main__": raise SystemExit(main())
