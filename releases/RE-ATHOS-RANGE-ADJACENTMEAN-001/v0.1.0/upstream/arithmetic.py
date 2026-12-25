def neighbors(b):
    return tuple((x+y)/2 for x,y in zip(b,b[1:]))
