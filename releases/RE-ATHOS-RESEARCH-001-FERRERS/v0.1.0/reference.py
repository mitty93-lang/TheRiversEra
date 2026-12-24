"""Independent classroom reference through ordered compositions and cell sets."""
def unordered(n):
    if n==0:return {()}
    out=set()
    for mask in range(1<<(n-1)):
        acc=1;row=[]
        for i in range(n-1):
            if mask & (1<<i):row.append(acc);acc=1
            else:acc+=1
        row.append(acc);out.add(tuple(sorted(row,reverse=True)))
    return out
def cells(p):return {(i,j) for i,row in enumerate(p) for j in range(row)}
def mirror(p):
    c={(j,i) for i,j in cells(p)}
    return tuple(sum(i==r for i,j in c) for r in range(max((i for i,j in c),default=-1)+1))
def diagonal(p):
    c=cells(p);return [sum((r==i and col>=i) or (col==i and r>i) for r,col in c) for i in range(len(p)) if (i,i) in c]
