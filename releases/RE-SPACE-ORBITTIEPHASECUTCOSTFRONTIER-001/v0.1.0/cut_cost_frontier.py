"""Exact capital/reading cost frontier for a circular monitoring menu."""
import json,sys
def solve(prices,fees,K):
 n=len(prices)
 if not 1<=n<=24 or len(fees)!=n or any(type(x)is not int or x<1 for x in prices) or any(x is not None and (type(x)is not int or x<0) for x in fees):raise ValueError("invalid price or fee")
 C=[i for i,x in enumerate(fees) if x is not None]
 if type(K)is not int or not 1<=K<=len(C):raise ValueError("invalid template cap")
 Q=[0]
 for p in list(prices)*2:Q.append(Q[-1]+p)
 Open=[[a]+sorted(t if t>a else t+n for t in C if t!=a)+[a+n] for a in C]
 peaks=sorted({Q[v]-Q[u] for E in Open for i,u in enumerate(E) for v in E[i+1:]})
 out=[];record=None
 for cap in peaks:
  options=[]
  for E in Open:
   m=len(E)-1; a=E[0]; state={(0,0):(fees[a],(a,))}
   for j in range(m):
    for k in range(K):
     if (j,k) not in state:continue
     fee,cuts=state[j,k]
     for l in range(j+1,m+1):
      if Q[E[l]]-Q[E[j]]>cap:break
      if l==m:options.append((fee,k,tuple(sorted(cuts))));continue
      if k+1==K:continue
      d=(fee+fees[E[l]%n],cuts+(E[l]%n,))
      if (l,k+1) not in state or d<state[l,k+1]:state[l,k+1]=d
  if options:
   fee,k,c=min(options)
   if record is None or fee<record:
    out.append(dict(installation_fee=fee,worst_reading_cost=cap,cuts=list(c)));record=fee
 return out
if __name__=="__main__":
 with open(sys.argv[1]) as f:print(json.dumps({k:solve(**v) for k,v in json.load(f).items()},sort_keys=True))
