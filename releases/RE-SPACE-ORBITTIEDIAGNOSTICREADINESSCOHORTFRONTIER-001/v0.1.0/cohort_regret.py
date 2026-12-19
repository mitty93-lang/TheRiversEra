from fractions import Fraction as F
from mixed_price_regret import choose
from price_breaks import support,value
def cohort(u,v,a,b,e,low,high,count):
    if type(count)!=int or count<=0:raise ValueError("positive integer cohort size required")
    low,high=F(low),F(high)
    result=choose(u,v,a,b,e,low,high)
    if result is None:return None
    _,p,q,w=result
    s=support(u,v,a,b,e)
    A,B=value(s,low),value(s,high)
    k=(w*count).__floor__()
    def cost(k):
        x=F(k*p[0]+(count-k)*q[0],count)
        y=F(k*p[1]+(count-k)*q[1],count)
        return (max(low*x+y-A,high*x+y-B),k,p,q)
    return min(cost(i) for i in (k,min(k+1,count)))
