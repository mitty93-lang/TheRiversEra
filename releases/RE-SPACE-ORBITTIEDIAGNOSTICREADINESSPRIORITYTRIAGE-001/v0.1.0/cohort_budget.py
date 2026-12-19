from fractions import Fraction as F
from cohort_prefix import prefix
def affordable_prefix(plan,budget,price):
    budget,price=F(budget),F(price)
    if budget<0 or price<=0:raise ValueError("nonnegative budget and positive price required")
    lo,hi=0,plan[0]
    while lo<hi:
        mid=(lo+hi+1)//2
        x,y=prefix(plan,mid)
        if price*x+y<=budget:lo=mid
        else:hi=mid-1
    return lo
def affordability(plan,budget,low,high):
    low,high=F(low),F(high)
    if not 0<low<=high:raise ValueError("ordered positive range required")
    return affordable_prefix(plan,budget,high),affordable_prefix(plan,budget,low)
