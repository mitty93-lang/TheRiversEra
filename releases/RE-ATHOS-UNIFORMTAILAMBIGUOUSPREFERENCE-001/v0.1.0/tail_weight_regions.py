"""Exact three-tail preference regions for a finite policy menu."""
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



SIMPLEX=((F(0),F(0)),(F(1),F(0)),(F(0),F(1)))

def forms(losses, masses, bounds, groups):
    lines=set()
    for cuts in combinations_with_replacement(sorted(set(losses)),3):
        extra=[]
        for t,b in zip(cuts,masses):
            gt=tuple(i for i,x in enumerate(losses) if x>t)
            ge=tuple(i for i,x in enumerate(losses) if x>=t)
            if gt:extra.append((gt,0,b))
            extra.append((ge,b,1))
        try: laws=vertices(bounds,groups+tuple(dict.fromkeys(extra)))
        except ValueError:continue
        for p in laws:
            a,b,c=(t+sum(w*max(0,x-t) for w,x in zip(p,losses))/m
                   for t,m in zip(cuts,masses))
            lines.add((a,b-a,c-a))
    if not lines:raise ValueError("no feasible probability distribution")
    corner={l:tuple(at(l,p) for p in SIMPLEX) for l in lines}
    # Pointwise dominance on the three simplex corners implies dominance everywhere.
    return frozenset(l for l,a in corner.items() if not any(l!=m and all(u<=v for u,v in zip(a,b)) for m,b in corner.items()))

def at(line,pt):
    a,b,c=line;x,y=pt
    return a+b*x+c*y

def polygon_area(poly):
    return abs(sum(x*v-y*u for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1])))/2

def clip(poly,line,sign):
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        va=sign*at(line,a);vb=sign*at(line,b)
        if va>=0 and (not out or a!=out[-1]):out.append(a)
        if va*vb<0:
            t=va/(va-vb)
            x=tuple(u+t*(v-u) for u,v in zip(a,b))
            if not out or x!=out[-1]:out.append(x)
    if len(out)>1 and out[0]==out[-1]:out.pop()
    return tuple(out)

def compile_map(menu,masses,bounds,groups=()):
    masses=tuple(map(F,masses));bounds=tuple((F(a),F(b)) for a,b in bounds)
    groups=tuple((tuple(ix),F(a),F(b)) for ix,a,b in groups)
    if len(masses)!=3 or not 0<masses[2]<masses[1]<masses[0]<=1 or not menu or not bounds:
        raise ValueError("three strictly decreasing positive masses and nonempty menu required")
    if any(len(v)!=len(bounds) or any(x<0 for x in v) for v in menu.values()):
        raise ValueError("nonnegative loss for every profile required")
    if any(not 0<=a<=b<=1 for a,b in bounds) or any(not 0<=a<=b<=1 or len(ix)!=len(set(ix)) or any(i<0 or i>=len(bounds) for i in ix) for ix,a,b in groups):
        raise ValueError("invalid probability constraints")
    m={k:forms(tuple(map(F,v)),masses,bounds,groups) for k,v in sorted(menu.items())}
    choices=set().union(*m.values())
    lines=set()
    for a,b in combinations(choices,2):
        diff=tuple(x-y for x,y in zip(a,b))
        norm=next((x for x in diff[1:] if x),None)
        if norm is not None:
            line=tuple(x/norm for x in diff)
            if min(at(line,p) for p in SIMPLEX)<0<max(at(line,p) for p in SIMPLEX):
                lines.add(line)
    cells=[SIMPLEX]
    for line in sorted(lines):
        new=[]
        for g in cells:
            sides=[at(line,p) for p in g]
            if min(sides)<0<max(sides):
                new.extend(clip(g,line,side) for side in (1,-1))
            else:new.append(g)
        cells=new
    def rank(point):
        x,y=map(F,point)
        if min(x,y,1-x-y)<0:raise ValueError("weights outside simplex")
        scores={k:max(at(a,(x,y)) for a in ls) for k,ls in m.items()}
        low=min(scores.values())
        return tuple(k for k,v in scores.items() if v==low),low
    regions=tuple((g,rank(tuple(sum(p[i] for p in g)/len(g) for i in (0,1)))[0]) for g in cells)
    return rank,regions

def fixture():
    return compile_map({"steady":(5,5,5),"spiky":(1,1,7)},(1,F(1,2),F(1,5)),((0,1),(0,1),(0,F(3,10))))

if __name__=="__main__":
    import json
    rank,regions=fixture()
    print(json.dumps({"regions":[{"polygon":p,"interior_winners":w,"simplex_area_fraction":2*polygon_area(p)} for p,w in regions],
                      "ties":[(p,rank(p)) for p in ((F(5,6),F(1,6)),(0,F(11,21)))]},indent=2,default=str))
