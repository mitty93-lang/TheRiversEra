def minimum_cost(u,v,c,d,a,b,e):
    if any(type(x)!=int or x<0 for x in (u,v,a,b,e)) or any(type(x)!=int or x<=0 for x in (c,d)):
        raise ValueError("valid integer capacities, prices and fault budgets required")
    k=a+b
    best=None
    for i in range(u+1):
        deficit=e+1-max(0,i-k)
        j=0 if deficit<=0 else k+deficit
        if j<=v:
            candidate=(c*i+d*j,i+j,i,j)
            best=candidate if best is None else min(best,candidate)
    return best
