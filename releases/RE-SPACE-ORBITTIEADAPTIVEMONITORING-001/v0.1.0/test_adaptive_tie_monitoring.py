from collections import defaultdict
from itertools import product
from random import Random
import unittest
from adaptive_tie_monitoring import solve


def oracle(h,rows,cp,cost):
    C=[(-1,0,-1),*sorted(set(map(tuple,rows)))]
    N=len(C)
    free=[]
    for t in range(h):
        free.append(['down' if t in range(a,a+n) else 'marked' if t==k else 'normal' for a,n,k in C])
    def groups(H):
        d=defaultdict(list)
        for i,z in enumerate(H):d[z].append(i)
        return list(d.values())
    marks=[[int(t==k) for a,n,k in C] for t in range(h)]
    full=[() for _ in C]; exact={}
    for t in range(max(cp)+1):
        full=[s+((free[t][i],marks[t][i]),) for i,s in enumerate(full)]
        if t in cp:exact[t]=groups(full)
    # Enumerate complete forward policies by independently assigning buys to all
    # currently distinguishable down groups. Keep each per-calendar amount.
    frontier={(tuple(() for _ in C),tuple(0 for _ in C))}
    candidates=0
    for t in range(max(cp)+1):
        nxt=set()
        for H,S in frontier:
            H=[z+(free[t][i],) for i,z in enumerate(H)]
            down=[g for g in groups(H) if free[t][g[0]]=='down']
            for bits in product((0,1),repeat=len(down)):
                purchase={i for g,b in zip(down,bits) if b for i in g}
                T=tuple(z+(marks[t][i] if i in purchase else None,) for i,z in enumerate(H))
                candidates+=1
                if t in exact and sorted(groups(T))!=sorted(exact[t]):continue
                nxt.add((T,tuple(v+cost[t]*(i in purchase) for i,v in enumerate(S))))
        frontier=nxt
    adaptive=min(max(S) for H,S in frontier)
    fixed=[]
    for flags in product((0,1),repeat=max(cp)+1):
        H=[() for _ in C];S=[0]*N
        for t,b in enumerate(flags):
            for i in range(N):
                take=b and free[t][i]=='down'
                S[i]+=cost[t]*take
                H[i]+=(free[t][i],marks[t][i] if take else None)
            if t in exact and sorted(groups(H))!=sorted(exact[t]):break
        else:fixed.append(max(S))
    return adaptive,min(fixed),candidates


def replay(d,args):
    h=args['horizon'];past=set(args['checkpoints']);prices=args['costs'];rows=d['calendars']
    total=[0]*len(rows); seen={}
    def go(t,node,v,history):
        if not node:return
        a,n,k=rows[v];down=t in range(a,a+n);m=t==k
        p=next(x for x in node if x['down']==down and x['ordinary_marker']==(None if down else m))
        assert v in p['calendar_ids']
        cost=prices[t] if p['monitor'] else 0
        g=next(x for x in p['branches'] if x['paid_marker']==(m if p['monitor'] else None))
        assert v in g['calendar_ids']
        e=history+((down,None if down else m,m if p['monitor'] else None),)
        if t in past:seen[(v,t)]=e
        total[v]+=cost
        go(t+1,g['next'],v,e)
    for i in range(len(rows)):go(0,d['policy_by_free_observation'],i,())
    assert max(total)==d['adaptive_worst_cost']
    def full(i,t):
        a,n,k=rows[i];return tuple((v in range(a,a+n),v==k) for v in range(t+1))
    assert all((seen[(i,t)]==seen[(j,t)])==(full(i,t)==full(j,t))
               for t in past for i in range(len(rows)) for j in range(len(rows)))


class Tests(unittest.TestCase):
    def test_worked(self):
        d=dict(horizon=4,scenarios=[[0,2,0],[0,2,1],[1,2,1],[1,2,2]],checkpoints=[0,1,2,3],costs=[1,1,1,1])
        v=solve(**d)
        self.assertEqual((v['adaptive_worst_cost'],v['fixed_worst_cost'],v['fixed_slots']),(1,2,[0,1]))
        self.assertEqual(oracle(*d.values())[:2],(1,2))
        replay(v,d)

    def test_literal_forward_policies(self):
        rng=Random(21201217);trials=0
        for h in range(2,6):
            pool=[(a,n,k) for a in range(h) for n in range(1,h-a+1) for k in range(h)]
            for _ in range(12):
                data=dict(horizon=h,scenarios=rng.sample(pool,rng.randrange(1,min(5,len(pool))+1)),
                          checkpoints=sorted(rng.sample(range(h),rng.randrange(1,h+1))),costs=[rng.randrange(4) for _ in range(h)])
                r=solve(**data)
                a,f,c=oracle(*data.values());trials+=c
                self.assertEqual((a,f),(r['adaptive_worst_cost'],r['fixed_worst_cost']))
                self.assertLessEqual(a,f)
                replay(r,data)
        print(f"48 generated supports / {trials} forward policy transitions")

    def test_validation_and_zero_cost(self):
        with self.assertRaises(ValueError):solve(2,[[0,1,1]],[],[1,2])
        with self.assertRaises(ValueError):solve(2,[[0,1,1]],[True],[1,2])
        self.assertEqual(solve(2,[[0,1,0]],[1],[0,0])['adaptive_worst_cost'],0)

if __name__=='__main__':unittest.main()
