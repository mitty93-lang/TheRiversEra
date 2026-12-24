"""Independent literal qualifying-window membership oracle."""
def membership(values,t,m):
    out=[0]*len(values)
    for start in range(len(values)-m+1):
        chunk=values[start:start+m]
        sign=1 if min(chunk)>=t else -1 if max(chunk)<=-t else 0
        if sign:
            for i in range(start,start+m):out[i]=sign
    return out
