from fractions import Fraction as F

def tail_guarantee(cover_size,confidence):
    """Return least eventual budget or a reason no eventual budget exists."""
    if type(cover_size)!=int or cover_size<1:
        raise ValueError("positive integer cover size required")
    target=F(confidence)
    if not 0<target<=1:
        raise ValueError("confidence must be in (0,1]")
    k=cover_size
    if k==1:return dict(first_stable=1,last_failure=None,equality_period=None)
    if target>F(1,k):return dict(first_stable=None,last_failure=None,equality_period=None)
    if target==F(1,k):return dict(first_stable=None,last_failure=None,equality_period=k)
    x=target*(k-1)/(1-k*target)
    last_q=(x.numerator+x.denominator-1)//x.denominator-1
    failed=k*last_q+k-1
    return dict(first_stable=failed+1,last_failure=failed,equality_period=None)
