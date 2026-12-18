"""Exact minimax absolute and relative-regret schedules on circular phase bands."""
from itertools import product
import json,sys


def solve(profiles,cuts,templates):
 if not 1<=len(profiles)<=24 or not 1<=len(profiles[0])<=24:raise ValueError("scenario limits")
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
 A=[[a]+sorted(t if t>a else t+n for t in C if t!=a)+[a+n] for a in C]
 def optimize(metric,allowed):
  options=[]
  for E in A:
   m=len(E)-1; D={(0,0):(float('-inf'),(E[0],))}
   for t in range(1,templates+1):
    for j in range(t,m+1):
     cand=[]
     for i in range(t-1,j):
      if (t-1,i) not in D:continue
      b=[q[E[j]]-q[E[i]] for q in Q]
      if not allowed(b):continue
      v,path=D[t-1,i]
      cand.append((max(v,metric(b)),path+((E[j]%n,) if j!=m else ())))
     if cand:D[t,j]=min(cand)
   if (templates,m) in D:options.append(D[templates,m])
  return min(options)
 baseline=[optimize(lambda b,i=i:b[i],lambda b:True)[0] for i in range(len(Q))]
 peak=max
 regret=lambda b:max(x-y for x,y in zip(b,baseline))
 pstar=optimize(peak,lambda b:True)[0]
 r,c=optimize(regret,lambda b:peak(b)<=pstar)
 rstar=optimize(regret,lambda b:True)[0]
 p,d=optimize(peak,lambda b:regret(b)<=rstar)
 return {'scenario_optima':baseline,'minimax_peak':{'worst_bill':pstar,'regret':r,'cuts':sorted(c)},
         'minimax_regret':{'worst_bill':p,'regret':rstar,'cuts':sorted(d)}}


if __name__=='__main__':
 with open(sys.argv[1]) as f:print(json.dumps({k:solve(**v) for k,v in json.load(f).items()},sort_keys=True))
