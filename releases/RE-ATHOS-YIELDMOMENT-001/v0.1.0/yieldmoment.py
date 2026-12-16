"""Sharp count-tail bounds with common marginal and joint pair probability."""
from fractions import Fraction as F
from itertools import combinations
import sys,json
def solve(c):
    if not isinstance(c,dict) or set(c)!={'trials','target','marginal','pair_joint'}:raise ValueError('unexpected inputs')
    n,k=c['trials'],c['target']
    if type(n)!=int or type(k)!=int or not 2<=n<=32 or not 1<=k<=n:raise ValueError('invalid count bounds')
    def prob(key):
        x=c[key]
        if type(x) not in (int,str) or len(str(x))>24:raise ValueError('expected bounded probability')
        p=F(x)
        if not 0<=p<=1:raise ValueError('probability outside unit interval')
        return p
    mu=n*prob('marginal');m2=n*(n-1)*prob('pair_joint')+mu
    candidates=[]
    for s in combinations(range(n+1),3):
        w=[]
        for i in range(3):
            a,b=[s[j] for j in range(3) if i!=j]
            w.append((m2-(a+b)*mu+a*b)/((s[i]-a)*(s[i]-b)))
        if min(w)<0:continue
        candidates.append((sum(z for x,z in zip(s,w) if x>=k),s,w))
    if not candidates:raise ValueError('infeasible count moments')
    def enc(r):
        p,s,w=r
        return dict(probability=str(p),witness=[dict(successes=i,weight=str(z)) for i,z in zip(s,w) if z])
    return dict(lower=enc(min(candidates)),upper=enc(max(candidates)))
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON input')
        with open(sys.argv[1],'rb') as f:d=f.read(4097)
        if len(d)>4096:raise ValueError('input exceeds 4 KiB')
        print(json.dumps(solve(json.loads(d)),indent=2))
    except (ValueError,TypeError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
