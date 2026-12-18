"""Exact common circular monitoring schedule under joint price scenarios."""
import json,sys


def solve(profiles,cuts,templates):
    if not isinstance(profiles,(list,tuple)) or not 1<=len(profiles)<=32 or not isinstance(profiles[0],(list,tuple)):
        raise ValueError("invalid price scenario menu")
    n=len(profiles[0])
    if not 1<=n<=32 or any(not isinstance(p,(list,tuple)) or len(p)!=n or any(type(x) is not int or not 1<=x<=10**9 for x in p) for p in profiles):raise ValueError("invalid positive price vectors")
    if not isinstance(cuts,(list,tuple)) or not cuts or any(type(i) is not int or not 0<=i<n for i in cuts):raise ValueError("invalid permitted cuts")
    C=sorted(set(cuts))
    if type(templates) is not int or not 1<=templates<=len(C):raise ValueError("invalid template count")
    def opt(P):
        sums=[]
        for p in P:
            q=[0]
            for x in list(p)*2:q.append(q[-1]+x)
            sums.append(q)
        options=[]
        for a in C:
            E=[a]+sorted(i if i>a else i+n for i in C if i!=a)+[a+n]
            m=len(E)-1
            dp={(0,0):(0,(a,))}
            for t in range(1,templates+1):
                for j in range(t,m+1):
                    choices=[]
                    for k in range(t-1,j):
                        if (t-1,k) not in dp:continue
                        cost,used=dp[t-1,k]
                        z=max(v[E[j]]-v[E[k]] for v in sums)
                        choices.append((max(cost,z),used+((E[j]%n,) if j!=m else ())))
                    if choices:dp[t,j]=min(choices)
            options.append(dp[templates,m])
        price,C2=min(options)
        C2=sorted(C2)
        arcs=[[i%n for i in range(a,b)] for a,b in zip(C2,C2[1:]+[C2[0]+n])]
        return {"peak":price,"cuts":C2,"arcs":arcs,"scenario_bills":[[sum(p[j] for j in a) for a in arcs] for p in P]}
    envelope=[max(p[i] for p in profiles) for i in range(n)]
    return {"joint":opt(profiles),"rectangular":opt([envelope]),"rectangular_envelope":envelope}


if __name__=="__main__":
    with open(sys.argv[1]) as f:print(json.dumps({k:solve(**x) for k,x in json.load(f).items()},sort_keys=True))
