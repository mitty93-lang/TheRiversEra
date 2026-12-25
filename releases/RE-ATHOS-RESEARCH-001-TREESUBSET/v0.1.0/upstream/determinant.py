def det(a):
    n=len(a)
    if not n:
        return 1
    sign,past=1,1
    for j in range(n-1):
        pivot=next((i for i in range(j,n) if a[i][j]),None)
        if pivot is None:
            return 0
        if pivot!=j:
            a[j],a[pivot]=a[pivot],a[j]
            sign=-sign
        p=a[j][j]
        for i in range(j+1,n):
            for k in range(j+1,n):
                a[i][k],r=divmod(p*a[i][k]-a[i][j]*a[j][k],past)
                if r:
                    raise ArithmeticError('fraction-free elimination invariant')
            a[i][j]=0
        past=p
    return sign*a[-1][-1]

