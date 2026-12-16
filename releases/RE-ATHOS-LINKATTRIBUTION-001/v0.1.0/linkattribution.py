"""Recover sharp Bell-probability bounds for an unknown link after a known convolution."""
import sys,json,itertools
from fractions import Fraction as F

def solve(c):
    if not isinstance(c,dict) or set(c)!={'known','observed'}:raise ValueError('expected known and observed vectors')
    def row(k):
        r=c[k]
        if not isinstance(r,list) or len(r)!=4 or any(type(x) not in (str,int) or len(str(x))>24 for x in r):raise ValueError('expected four bounded rationals')
        v=list(map(F,r))
        if min(v)<0 or sum(v)!=1:raise ValueError('invalid probability vector')
        return v
    a,b=map(row,('known','observed'))
    H=[[(-1)**((i&j).bit_count()) for j in range(4)] for i in range(4)]
    eq=[]
    for h in H:
        x=sum(u*v for u,v in zip(h,a));y=sum(u*v for u,v in zip(h,b))
        if x:eq.append([*map(F,h),y/x])
        elif y:raise ValueError('incompatible lost Fourier component')
    vertices=set()
    for zeros in itertools.combinations(range(4),4-len(eq)):
        m=[r[:] for r in eq]+[[F(i==j) for i in range(4)]+[F(0)] for j in zeros]
        for k in range(4):
            pivot=next((i for i in range(k,4) if m[i][k]),None)
            if pivot is None:break
            m[k],m[pivot]=m[pivot],m[k];v=m[k][k];m[k]=[z/v for z in m[k]]
            for i in range(4):
                if i!=k:
                    v=m[i][k];m[i]=[z-v*u for z,u in zip(m[i],m[k])]
        else:
            p=tuple(r[-1] for r in m)
            if min(p)>=0:vertices.add(p)
    if not vertices:raise ValueError('no nonnegative compatible link')
    def pick(k,key):
        p=key(vertices,key=lambda r:(r[k],r));return dict(probability=str(p[k]),witness=list(map(str,p)))
    return dict(unique=len(vertices)==1,components=[dict(minimum=pick(k,min),maximum=pick(k,max)) for k in range(4)])
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON input')
        with open(sys.argv[1],'rb') as f:d=f.read(8193)
        if len(d)>8192:raise ValueError('input exceeds 8 KiB')
        print(json.dumps(solve(json.loads(d)),indent=2))
    except (ValueError,TypeError,KeyError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
