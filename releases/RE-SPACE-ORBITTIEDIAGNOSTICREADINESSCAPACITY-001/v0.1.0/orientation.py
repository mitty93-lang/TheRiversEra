def minimum_erasures_for_collision(first,second,false_ready,false_not_ready):
    if len(first)!=len(second) or any(v not in (0,1) for v in (*first,*second)):
        raise ValueError("same-length binary truth strings required")
    if any(type(v)!=int or v<0 for v in (false_ready,false_not_ready)):
        raise ValueError("nonnegative fault budgets required")
    cap=false_ready+false_not_ready
    plus=sum(x==0 and y==1 for x,y in zip(first,second))
    minus=sum(x==1 and y==0 for x,y in zip(first,second))
    return max(0,plus-cap)+max(0,minus-cap)
