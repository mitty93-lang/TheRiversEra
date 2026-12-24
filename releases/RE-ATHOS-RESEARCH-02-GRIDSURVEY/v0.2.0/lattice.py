"""Count interior grid points in a simple strictly convex lattice polygon."""
import json,sys
from pathlib import Path
from math import gcd

def solve(p):
 if type(p) is not list or not 3<=len(p)<=128 or any(type(x) is not list or len(x)!=2 or any(type(v) is not int or abs(v)>10**6 for v in x) for x in p):raise ValueError("invalid points")
 n=len(p)
 edges=list(zip(p,p[1:]+p[:1]))
 twice=sum(a[0]*b[1]-a[1]*b[0] for a,b in edges)
 if not twice or len({tuple(x) for x in p})!=n:raise ValueError("degenerate polygon")
 sign=1 if twice>0 else -1
 for j,(a,b) in enumerate(edges):
  for k,c in enumerate(p):
   if k not in (j,(j+1)%n) and sign*((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))<=0:raise ValueError("expected strictly convex boundary order")
 boundary=sum(gcd(abs(a[0]-b[0]),abs(a[1]-b[1])) for a,b in edges)
 return {"twice_area":abs(twice),"boundary":boundary,"interior":(abs(twice)-boundary+2)//2}
if __name__=="__main__":
 try:
  with Path(sys.argv[1]).open("rb") as f: print(json.dumps(solve(json.loads(f.read(16385)))))
 except (OSError,ValueError,IndexError): sys.exit("invalid lattice worksheet")
