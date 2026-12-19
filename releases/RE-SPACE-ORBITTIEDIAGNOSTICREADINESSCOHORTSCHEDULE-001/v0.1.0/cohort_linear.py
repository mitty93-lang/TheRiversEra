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
 cross=(B-A)*count/(high-low) if high>low else F(0)
 center=cross.__floor__()
 for m in range(count+1):
  if m and lo>hi:continue
  left,right=m*lo,m*hi
  if m==0:left=right=0
  total=(count-m)*n+m*T
  Pmin=0 if v>=n else count-m
  Pmax=count-m if u>=n else 0
  if Pmin>Pmax:continue
  pivots={(cross-left)//n,(cross-right)//n,Pmin,Pmax}
  for p in {min(Pmax,max(Pmin,p+j)) for p in pivots for j in (0,1)}:
   L=p*n+left;R=p*n+right
   for x in {L,R,min(R,max(L,center)),min(R,max(L,center+1))}:
    y=total-x
    trial=(max((low*x+y)/count-A,(high*x+y)/count-B),x,y,p,count-m-p,m)
    if best is None or trial<best:best=trial
 return best
