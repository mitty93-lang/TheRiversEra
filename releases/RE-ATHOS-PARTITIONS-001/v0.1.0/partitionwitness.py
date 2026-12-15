"""Count unordered partitions from allowed positive integers."""
import json,sys
def audit(d):
    if not isinstance(d,dict) or set(d)!={'total','parts','distinct'}:
        raise ValueError('expected total, parts and distinct')
    n,p,distinct=d['total'],d['parts'],d['distinct']
    if type(n) is not int or not 0<=n<=3000 or type(distinct) is not bool or not isinstance(p,list) or not 1<=len(p)<=3000 or any(type(v) is not int or not 1<=v<=3000 for v in p):
        raise ValueError('invalid total, parts, or distinct mode')
    if len(set(p))!=len(p):raise ValueError('allowed parts must be unique')
    w=[1]+[0]*n
    for v in sorted(p):
        for i in (range(n,v-1,-1) if distinct else range(v,n+1)):
            w[i]+=w[i-v]
    return {'total':n,'distinct':distinct,'count':w[n]}
def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: partitionwitness.py case.json')
        with open(sys.argv[1],'rb') as f:r=f.read(30001)
        if len(r)>30000:raise ValueError('input too large')
        print(json.dumps(audit(json.loads(r)),sort_keys=True))
    except (OSError,ValueError,RecursionError) as e:
        print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':sys.exit(main())
