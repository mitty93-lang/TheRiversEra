def minimum_cost(u,v,c,d,a,b,e):
    if any(type(x)!=int or x<0 for x in (u,v,a,b,e)) or any(type(x)!=int or x<=0 for x in (c,d)):
        raise ValueError("valid integer capacities, prices and fault budgets required")
    k=a+b
    N=k+e+1
    plan=[]
    if u>=N:plan.append((N,0))
    if v>=N:plan.append((0,N))
    total=2*k+e+1
    lo=max(k+1,total-v)
    hi=min(N-1,u)
    if lo<=hi:
        i=hi if c<d else lo
        plan.append((i,total-i))
    return min(((c*i+d*j,i+j,i,j) for i,j in plan),default=None)
