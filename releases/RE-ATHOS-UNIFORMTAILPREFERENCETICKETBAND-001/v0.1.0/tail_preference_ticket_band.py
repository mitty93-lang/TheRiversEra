from fractions import Fraction as F
def band(cover, lower, upper):
    if any(type(x)!=int or x<1 for x in (cover,lower,upper)) or lower>upper:
        raise ValueError("positive exact integer inputs, lower at most upper")
    first=lower//cover
    mids={min(upper,(first+1)*cover-1)}
    if max(lower,(first+1)*cover)<=upper:
        mids.add(min(upper,(first+2)*cover-1))
    return min((F(n//cover,n),n) for n in mids)
def max_cover(lower,upper,target):
    target=F(target)
    if not 0<target<=1:raise ValueError("positive confidence at most one")
    band(1,lower,upper)
    lo,hi=1,lower
    while lo<hi:
        m=(lo+hi+1)//2
        if band(m,lower,upper)[0]>=target:lo=m
        else:hi=m-1
    return lo
