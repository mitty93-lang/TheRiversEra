def certify(reports,false_ready,false_not_ready,erasures):
    """First certifying prefix, with 1 meaning ready and None an omission."""
    if any(type(x)!=int or x<0 for x in (false_ready,false_not_ready,erasures)):
        raise ValueError("nonnegative fault budgets required")
    counts=[0,0]
    missing=0
    limits=(false_not_ready,false_ready)
    for i,value in enumerate(reports,1):
        if value is None:
            missing+=1
            if missing>erasures:return None
        elif type(value) is not int or value not in (0,1):return None
        else:
            counts[value]+=1
            if counts[value]>limits[value]:return i,value
    return None
