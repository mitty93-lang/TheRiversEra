"""Exact exchange bound for signed acceleration ideal static tether segments."""
from fractions import Fraction as F
import sys,json
def solve(c):
    if not isinstance(c,dict) or set(c)!={'initial_force','segments'}:raise ValueError('unexpected fields')
    def q(x):
        if type(x) not in (str,int) or len(str(x))>20:raise ValueError('expected bounded rational')
        y=F(x)
        if abs(y)>10**6:raise ValueError('value outside bounds')
        return y
    initial=q(c['initial_force']);s=c['segments']
    if initial<=0 or not isinstance(s,list) or not 1<=len(s)<=24:raise ValueError('invalid force or segment count')
    rows=[]
    for row in s:
        if not isinstance(row,list) or len(row)!=2:raise ValueError('segment needs acceleration and mass coefficient')
        g,w=map(q,row)
        if w<=0 or 1+g*w<=0:raise ValueError('segment must preserve positive tension and mass')
        rows.append((g,w))
    def total(order):
        t=initial;m=F(0)
        for i in order:
            g,w=rows[i];dm=t*w;m+=dm;t+=g*dm
        return dict(order=list(order),mass=str(m),terminal_force=str(t))
    a=sorted(range(len(s)),key=lambda i:rows[i][0])
    return dict(minimum=total(a),maximum=total(a[::-1]),given=total(range(len(s))))
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON path')
        with open(sys.argv[1],'rb') as f:d=f.read(4097)
        if len(d)>4096:raise ValueError('input exceeds 4 KiB')
        print(json.dumps(solve(json.loads(d)),indent=2))
    except (ValueError,TypeError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
