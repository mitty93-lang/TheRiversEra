def neighboring_total(d):
    return sum(x*y for x,y in zip(d,d[1:]))
