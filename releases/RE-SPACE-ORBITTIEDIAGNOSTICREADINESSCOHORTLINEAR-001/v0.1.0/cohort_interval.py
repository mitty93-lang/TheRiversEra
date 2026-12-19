from fractions import Fraction as F
from price_breaks import support,value
def solve(u,v,a,b,e,low,high,count):
 low,high=F(low),F(high)
 if not 0<low<=high or type(count)!=int or count<1:raise ValueError("positive price interval and cohort required")
 s=support(u,v,a,b,e)
 if not s:return None
 A,B=value(s,low),value(s,high)
 best=None
 k=a+b;n=k+e+1;T=2*k+e+1
 lo=max(k+1,T-v);hi=min(n-1,u)
 cross=((B-A)*count/(high-low)).__floor__() if high>low else 0
 for p in range((count if u>=n else 0)+1):
  for q in range((count-p if v>=n else 0)+1):
   m=count-p-q
   if m and lo>hi:continue
   l=p*n+m*lo;h=p*n+m*hi
   if m==0:l=h=p*n
   total=(p+q)*n+m*T
   for x in {l,h,min(h,max(l,cross)),min(h,max(l,cross+1))}:
    y=total-x
    t=(max((low*x+y)/count-A,(high*x+y)/count-B),x,y,p,q,m)
    if best is None or t<best:best=t
 return best
