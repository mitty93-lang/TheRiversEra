from fractions import Fraction as F
from price_breaks import support,value
def solve(u,v,a,b,e,low,high,count):
    low,high=F(low),F(high)
    if not 0<low<=high or type(count)!=int or count<1:
        raise ValueError("positive ordered price range and cohort size required")
    s=support(u,v,a,b,e)
    if not s:return None
    A,B=value(s,low),value(s,high)
    k=a+b;n=k+e+1;T=2*k+e+1
    plans={(i,T-i) for i in range(max(k+1,T-v),min(n-1,u)+1)}
    if u>=n:plans.add((n,0))
    if v>=n:plans.add((0,n))
    front={(0,0):()}
    for _ in range(count):
        step={}
        for (x,y),picked in front.items():
            for i,j in sorted(plans):
                t=(x+i,y+j)
                v1=picked+((i,j),)
                if t not in step or v1<step[t]:step[t]=v1
        front={};best=None
        for (x,y),picked in sorted(step.items()):
            if best is None or y<best:
                front[x,y]=picked;best=y
    return min((max((low*x+y)/count-A,(high*x+y)/count-B),x,y,witness)
               for (x,y),witness in front.items())
