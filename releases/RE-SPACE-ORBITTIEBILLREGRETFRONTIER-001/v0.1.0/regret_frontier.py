"""Exact circular monitoring frontier of worst bill and worst regret."""
import json,sys
def solve(profiles,cuts,templates):
 if not 1<=len(profiles)<=12 or not 1<=len(profiles[0])<=20:raise ValueError("scenario limits")
 n=len(profiles[0])
 if any(len(p)!=n or any(type(x)is not int or not 1<=x<=10**9 for x in p) for p in profiles):raise ValueError("positive integer prices required")
 if not cuts or any(type(c)is not int or not 0<=c<n for c in cuts):raise ValueError("invalid cuts")
 C=sorted(set(cuts))
 if type(templates)is not int or not 1<=templates<=len(C):raise ValueError("invalid template count")
 Q=[]
 for p in profiles:
  v=[0]
  for x in list(p)*2:v.append(v[-1]+x)
  Q.append(v)
 A=[]
 for a in C:
  E=[a]+sorted(t if t>a else t+n for t in C if t!=a)+[a+n]
  A.append((E,{(i,j):tuple(q[E[j]]-q[E[i]] for q in Q) for j in range(len(E)) for i in range(j)}))
 def opt(metric,cap=None):
  options=[]
  for E,R in A:
   m=len(E)-1; D={(0,0):(float('-inf'),(E[0],))}
   for t in range(1,templates+1):
    for j in range(t,m+1):
     cand=[]
     for i in range(t-1,j):
      if (t-1,i) not in D:continue
      b=R[i,j]
      if cap is not None and max(b)>cap:continue
      v,path=D[t-1,i]
      cand.append((max(v,metric(b)),path+((E[j]%n,) if j!=m else ())))
     if cand:D[t,j]=min(cand)
   if (templates,m) in D:options.append(D[templates,m])
  return min(options) if options else None
 floor=[opt(lambda v,i=i:v[i])[0] for i in range(len(Q))]
 regret=lambda b:max(x-y for x,y in zip(b,floor))
 bounds=sorted({max(b) for E,R in A for b in R.values()})
 out=[]
 for cap in bounds:
  r=opt(regret,cap)
  if r is not None and (not out or r[0]<out[-1]['worst_regret']):
   z,c=r
   c=sorted(c)
   arcs=[[i%n for i in range(a,b)] for a,b in zip(c,c[1:]+[c[0]+n])]
   bill=[max(sum(p[j] for j in a) for a in arcs) for p in profiles]
   assert max(bill)==cap
   out.append(dict(worst_bill=cap,worst_regret=z,cuts=c,scenario_bills=bill))
 return {'scenario_floors':floor,'frontier':out}
if __name__=='__main__':
 with open(sys.argv[1]) as f:print(json.dumps({k:solve(**v) for k,v in json.load(f).items()},sort_keys=True))
