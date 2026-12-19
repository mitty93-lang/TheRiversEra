from fractions import Fraction as F
from price_breaks import value
def prefix(plan,stop):
    count,p,q,m,n,T,x=plan
    if type(stop)!=int or not 0<=stop<=count:raise ValueError("valid prefix required")
    P=stop*p//count
    rest=stop-P
    Q=rest*q//(count-p) if count>p else 0
    M=rest-Q
    X=M*x//m if m else 0
    return P*n+X,Q*n+M*T-X
def window(plan,start,stop):
    if not 0<=start<=stop:raise ValueError("ordered window required")
    x,y=prefix(plan,start); X,Y=prefix(plan,stop)
    return X-x,Y-y
def regret(plan,start,stop,plans,low,high):
    if start>=stop:raise ValueError("nonempty window required")
    low,high=F(low),F(high)
    if not 0<low<=high:raise ValueError("valid price interval required")
    x,y=window(plan,start,stop)
    return max((r*x+y)/(stop-start)-value(plans,r) for r in (low,high))
