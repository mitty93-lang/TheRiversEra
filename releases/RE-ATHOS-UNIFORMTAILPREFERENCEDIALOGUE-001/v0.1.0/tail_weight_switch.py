"""Exact sensitivity of robust tail-policy rankings to preference weight."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement

def vertices(bounds,groups):
 from fractions import Fraction as F
 from itertools import combinations
 n=len(bounds);limits=[]
 for ids,lo,hi in [((i,),a,b) for i,(a,b) in enumerate(bounds)]+list(groups):
  e=tuple(F(j in ids) for j in range(n))
  limits.extend(((e,F(hi)),(tuple(-v for v in e),-F(lo))))
 def linear(eq):
  a=[list(row)+[v] for row,v in eq]
  for j in range(n):
   k=next((k for k in range(j,n) if a[k][j]),None)
   if k is None:return None
   a[j],a[k]=a[k],a[j];t=a[j][j];a[j]=[x/t for x in a[j]]
   for k in range(n):
    if k!=j:
     t=a[k][j];a[k]=[x-t*y for x,y in zip(a[k],a[j])]
  return tuple(row[-1] for row in a)
 vertices=set();total=(tuple(F(1) for _ in bounds),F(1))
 for selected in combinations(limits,n-1):
  x=linear((total,*selected))
  if x is not None and all(sum(a*b for a,b in zip(row,x))<=v for row,v in limits):vertices.add(x)
 if not vertices:raise ValueError("infeasible probability constraints")
 return tuple(sorted(vertices))


def support_lines(losses, wide, rare, bounds, groups):
    """Each pair is intercept and slope for a shared-law tail blend."""
    lines=set()
    for cuts in combinations_with_replacement(sorted(set(losses)),2):
        extra=[]
        for t,beta in zip(cuts,(wide,rare)):
            g=tuple(i for i,v in enumerate(losses) if v>t)
            ge=tuple(i for i,v in enumerate(losses) if v>=t)
            if g: extra.append((g,0,beta))
            extra.append((ge,beta,1))
        try:
            laws=vertices(bounds,groups+tuple(extra))
        except ValueError:
            continue
        for law in laws:
            ta,tb=(t+sum(p*max(0,x-t) for p,x in zip(law,losses))/beta
                   for t,beta in zip(cuts,(wide,rare)))
            lines.add((ta,tb-ta))
    if not lines:raise ValueError("no feasible probability distribution")
    return tuple(sorted(lines))

def rank_policies(policies, wide, rare, bounds, groups=()):
    """Return exact sensitivity segments and breakpoint ties for minimum robust loss."""
    wide,rare=F(wide),F(rare)
    if not 0<rare<wide<=1 or not policies or not bounds:
        raise ValueError("require a nonempty finite menu and ordered tail masses")
    if any(len(v)!=len(bounds) or any(x<0 for x in v) for v in policies.values()):
        raise ValueError("one nonnegative loss per profile")
    bounds=tuple((F(a),F(b)) for a,b in bounds)
    groups=tuple((tuple(x),F(a),F(b)) for x,a,b in groups)
    if any(not 0<=a<=b<=1 for a,b in bounds) or any(not 0<=a<=b<=1 or len(set(x))!=len(x) or any(i<0 or i>=len(bounds) for i in x) for x,a,b in groups):
        raise ValueError("invalid probability bounds")
    fixed=tuple(sorted((k,support_lines(tuple(map(F,v)),wide,rare,bounds,groups)) for k,v in policies.items()))
    lines=set(line for _,ls in fixed for line in ls)
    crossings={F(0),F(1)}
    for (a,b),(c,d) in combinations(lines,2):
        if b!=d:
            q=(c-a)/(b-d)
            if 0<q<1:crossings.add(q)
    def best_at(q):
        qualifying=[(max(a+b*q for a,b in ls),k) for k,ls in fixed]
        val=min(v for v,_ in qualifying)
        return tuple(k for v,k in qualifying if v==val),val
    def active(q):
        winners,score=best_at(q)
        slopes=tuple((k,tuple((a,b) for a,b in ls if a+b*q==score))
                     for k,ls in fixed if k in winners)
        return winners,slopes
    cuts=sorted(crossings)
    pieces=[]
    for a,b in zip(cuts,cuts[1:]):
        f=active((a+b)/2)
        if pieces and pieces[-1][2]==f and best_at(a)[0]==f[0]:
            pieces[-1]=(pieces[-1][0],b,f)
        else:
            pieces.append((a,b,f))
    points=tuple((q,*best_at(q)) for q in (pieces[0][0],*(b for _,b,_ in pieces)))
    return tuple(pieces),points

def simple_fixture():
    bounds=((F(0),F(1)),(F(0),F(1)),(F(0),F(3,10)))
    return rank_policies({"steady":(5,5,5),"spiky":(1,1,7)},F(1,2),F(1,5),bounds)

if __name__=="__main__":
    import json
    p,t=simple_fixture()
    print(json.dumps({"segments":p,"breakpoints":t},default=str,indent=2))
