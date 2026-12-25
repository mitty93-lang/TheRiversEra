"""ATHOS TreeSubset Cards: abstract enumeration of tiny labelled tree subsets."""
import argparse,hashlib,io,itertools,json,os,sys,tempfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PIN="eef5eb9d692f970a0191b0f89e411f4cae1e16f59e3782913656066bf76319b0"
CREDIT="Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC"
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,indent=2)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:
  if k in d:raise ValueError("duplicate JSON field")
  d[k]=v
 return d
def dec(b):return json.loads(b.decode("utf-8"),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("nonfinite value")))
def fields(x,keys):
 if type(x)is not dict or set(x)!=set(keys.split()):raise ValueError("unexpected fields")
def source():
 d=ROOT/"upstream";m=d/"SHA256SUMS"
 if d.is_symlink() or m.is_symlink() or not m.is_file() or sha(m.read_bytes())!=PIN:raise ValueError("native excerpt manifest mismatch")
 for row in m.read_text().splitlines():
  h,n=row.split("  ",1);p=d/n
  if Path(n).name!=n or p.is_symlink() or not p.is_file() or sha(p.read_bytes())!=h:raise ValueError("native excerpt mismatch")
source();sys.path.insert(0,str(ROOT/"upstream"));from determinant import det
def components(n,edges):
 # Merge finite groups; no operational traversal or route output.
 groups=[{i}for i in range(n)]
 for a,b in edges:
  u=next(g for g in groups if a in g);v=next(g for g in groups if b in g)
  if u is not v:groups.remove(u);groups.remove(v);groups.append(u|v)
 return len(groups)
def cofactor_counts(n,edges):
 a=[[0]*n for _ in range(n)]
 for u,v in edges:
  a[u][u]+=1;a[v][v]+=1;a[u][v]-=1;a[v][u]-=1
 return [det([[x for j,x in enumerate(row)if j!=r]for i,row in enumerate(a)if i!=r])for r in range(n)]
def analyze(raw):
 source();x=dec(raw);fields(x,"title vertices edges");title=x["title"]
 if type(title)is not str or not 1<=len(title)<=100 or title!=title.strip() or not title.isprintable():raise ValueError("invalid abstract title")
 n=x["vertices"]
 if type(n)is not int or not 2<=n<=5:raise ValueError("2–5 abstract numbered vertices")
 if type(x["edges"])is not list or not 0<=len(x["edges"])<=10:raise ValueError("0–10 abstract unordered links")
 edges=[];seen=set()
 for row in x["edges"]:
  if type(row)is not list or len(row)!=2 or any(type(k)is not int or not 0<=k<n for k in row)or row[0]==row[1]:raise ValueError("invalid abstract edge pair")
  p=tuple(sorted(row))
  if p in seen:raise ValueError("duplicate unordered edge")
  edges.append(p);seen.add(p)
 rows=[];count=0;profile={}
 for ix in itertools.combinations(range(len(edges)),n-1):
  pairs=[edges[i]for i in ix];c=components(n,pairs);tree=c==1;count+=tree;profile[c]=profile.get(c,0)+1
  rows.append({"edge_ids":[i+1 for i in ix],"component_count":c,"is_tree":tree})
 co=cofactor_counts(n,edges)
 if any(v!=count for v in co):raise ArithmeticError("native determinant count disagreement")
 return {"schema":"treesubset.v1","credit":CREDIT,"title":title,"source_sha256":sha(raw),"excerpt_manifest":PIN,"vertices":n,"edges":[{"id":i+1,"pair":list(v)}for i,v in enumerate(edges)],"subset_size":n-1,"candidate_count":len(rows),"tree_count":count,"nontree_count":len(rows)-count,"component_count_profile":{str(k):v for k,v in sorted(profile.items())},"cofactor_counts":co,"subsets":rows}
def evaluate(raw):
 r=analyze(raw);q=["# "+r["title"],CREDIT,"","Invented numbered vertices: "+str(r["vertices"]),"Consider every edge ID subset of size "+str(r["subset_size"])+". Count components and whether it is a spanning tree. This is elementary symbolic combinatorics only.",""]
 for e in r["edges"]:q.append(str(e["id"])+": "+json.dumps(e["pair"]))
 q += ["","Candidate subsets:"]
 for row in r["subsets"]:q.append(json.dumps(row["edge_ids"])+": components ____; tree ____")
 q.append("Total tree count ____; non-tree count ____")
 a=["# Answer key: "+r["title"],CREDIT,"","Candidate count "+str(r["candidate_count"])+"; trees "+str(r["tree_count"])+"; non-trees "+str(r["nontree_count"]),"Component-count profile "+json.dumps(r["component_count_profile"],sort_keys=True),"Independent determinant counts by deleted row/column "+json.dumps(r["cofactor_counts"])]
 a.extend(json.dumps(row,sort_keys=True)for row in r["subsets"])
 return {"source.json":raw,"report.json":enc(r),"worksheet.txt":("\n".join(q)+"\n").encode(),"answer-key.txt":("\n".join(a)+"\n").encode()}
def packet(raw):
 out=evaluate(raw);out["manifest.json"]=enc({"schema":"treesubset.files.v1","files":{k:sha(v)for k,v in sorted(out.items())}})
 zbuf=io.BytesIO()
 with zipfile.ZipFile(zbuf,"w")as z:
  for k,v in sorted(out.items()):
   i=zipfile.ZipInfo(k,(2020,1,1,0,0,0));i.create_system=3;i.external_attr=0o100600<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 return zbuf.getvalue()
def read(p,limit):
 p=Path(p)
 if p.is_symlink() or not p.is_file():raise ValueError("regular local source required")
 with p.open("rb")as f:b=f.read(limit+1)
 if len(b)>limit:raise ValueError("input bound")
 return b
def write(p,b):
 p=Path(p)
 if p.exists() or p.is_symlink() or not p.parent.is_dir():raise ValueError("fresh output required")
 with tempfile.TemporaryDirectory(dir=p.parent)as d:
  t=Path(d)/"packet";t.write_bytes(b);t.chmod(0o600);os.link(t,p)
def main():
 a=argparse.ArgumentParser(description=__doc__);s=a.add_subparsers(dest="cmd",required=True)
 for k,ns in [("review",["source"]),("build",["source","output"]),("verify",["source","packet"])]:
  p=s.add_parser(k)
  for n in ns:p.add_argument(n)
 z=a.parse_args()
 try:
  raw=read(z.source,16000)
  if z.cmd=="review":print(enc(analyze(raw)).decode(),end="")
  else:
   b=packet(raw)
   if z.cmd=="build":write(z.output,b)
   elif b!=read(z.packet,1000000):raise ValueError("packet differs from source replay")
   print(enc({"sha256":sha(b),"bytes":len(b)}).decode(),end="")
  return 0
 except (ValueError,TypeError,KeyError,ArithmeticError,OSError,RecursionError)as e:a.exit(2,"Held: "+str(e)+"\n")
if __name__=="__main__":raise SystemExit(main())
