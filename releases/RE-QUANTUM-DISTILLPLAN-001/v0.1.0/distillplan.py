"""Choose a finite Bell purification basis plan with a quality and availability contract."""
import json,runpy,sys
from fractions import Fraction as F
from pathlib import Path
from itertools import product
A=runpy.run_path(str(Path(__file__).with_name('distillaxis.py')))
B=runpy.run_path(str(Path(__file__).with_name('pairbudget.py')))
def solve(c):
    names='bell maximum_rounds maximum_raw target_pairs target_identity target_probability'.split()
    if not isinstance(c,dict) or set(c)!=set(names):raise ValueError('unexpected settings')
    def prob(v):
        if type(v) not in (int,str) or len(str(v))>22:raise ValueError('expected bounded rational')
        x=F(v)
        if not 0<=x<=1:raise ValueError('probability out of bounds')
        return x
    if not isinstance(c['bell'],list) or len(c['bell'])!=4:raise ValueError('require four Bell weights')
    bell=tuple(map(prob,c['bell']))
    if sum(bell)!=1:raise ValueError('Bell weights must sum to one')
    m,n,k=(c[x] for x in names[1:4]);f,p=map(lambda x:prob(c[x]),names[4:])
    if any(type(z)!=int for z in (m,n,k)) or not 0<=m<=3 or not 1<=k<=n<=64 or p<=0:raise ValueError('invalid horizon or target')
    candidates=[]
    for j in range(m+1):
        for a in product(range(3),repeat=j):
            b=bell;q=[]
            for axis in a:
                y,b=A['one'](b,axis);q.append(y)
            if b[0]<f:continue
            def tail(x):
                return sum((v for z,v in B['outcome'](x,tuple(q)).items() if z>=k),F(0))
            if tail(n)<p:continue
            lo,hi=0,n
            while hi-lo>1:
                mid=(lo+hi)//2
                if tail(mid)>=p:hi=mid
                else:lo=mid
            candidates.append((hi,j,a,b[0],tail(hi)))
    if not candidates:return dict(feasible=False)
    count,depth,seq,identity,chance=min(candidates,key=lambda q:(q[0],q[1],-q[4],q[2]))
    return dict(feasible=True,raw_pairs=count,rounds=depth,bases=seq,conditional_identity=str(identity),batch_success_probability=str(chance))
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON path')
        with open(sys.argv[1],'rb') as f:raw=f.read(16385)
        if len(raw)>16384:raise ValueError('input exceeds 16 KiB')
        print(json.dumps(solve(json.loads(raw)),indent=2))
    except (ValueError,TypeError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
