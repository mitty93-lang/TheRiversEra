from fractions import Fraction as F
def groups(plan):
    count,p,q,m,n,T,x=plan
    if p:yield n,0,p
    if q:yield 0,n,q
    if m:
        z,high=divmod(x,m)
        if m-high:yield z,T-z,m-high
        if high:yield z+1,T-z-1,high
def select(plan,budget,price):
    budget,price=F(budget),F(price)
    if budget<0 or price<=0:raise ValueError("nonnegative budget and positive price required")
    selected=[]
    for a,b,n in sorted(groups(plan),key=lambda q:(price*q[0]+q[1],q[:2])):
        cost=price*a+b
        take=min(n,budget//cost) if cost else n
        if take:selected.append((a,b,take))
        budget-=take*cost
    return tuple(selected)
def triage(plan,budget,low,high):
    low,high=F(low),F(high)
    if not 0<low<=high:raise ValueError("valid price interval required")
    return select(plan,budget,high),select(plan,budget,low)
