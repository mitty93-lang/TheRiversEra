from fractions import Fraction
def solve(cost,fee,n):
    if n<1 or not cost or len(fee)!=len(cost) or any(len(r)!=len(cost) for r in fee):raise ValueError("invalid campaign")
    final=[]
    for first,(a,b) in enumerate(cost):
        d={(first,a,b,0):(first,)}
        for _ in range(n-1):
            nxt={}
            for (i,a,b,c),p in d.items():
                for j,(x,y) in enumerate(cost):
                    nxt.setdefault((j,a+x,b+y,c+fee[i][j]),p+(j,))
            d=nxt
        for (i,a,b,c),p in d.items():
            c+=fee[i][first]
            final.append((max(a,b)+c,c,p))
    v,c,p=min(final)
    return Fraction(v,n),c,p
