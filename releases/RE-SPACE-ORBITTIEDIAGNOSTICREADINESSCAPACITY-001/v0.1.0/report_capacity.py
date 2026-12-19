def minimum_questions(first_cap, second_cap, false_ready, false_not_ready, omissions):
    if any(type(v)!=int or v<0 for v in (first_cap,second_cap,false_ready,false_not_ready,omissions)):
        raise ValueError("nonnegative integer capacities and fault counts required")
    k=false_ready+false_not_ready
    def endpoint(n):
        left=max(0,n-second_cap); right=min(n,first_cap)
        return max((max(0,a-k)+max(0,n-a-k),a) for a in (left,right))
    lo,hi=0,first_cap+second_cap
    if endpoint(hi)[0]<=omissions:return None
    while lo<hi:
        mid=(lo+hi)//2
        if endpoint(mid)[0]>omissions:hi=mid
        else:lo=mid+1
    _,a=endpoint(lo)
    return lo,a,lo-a
