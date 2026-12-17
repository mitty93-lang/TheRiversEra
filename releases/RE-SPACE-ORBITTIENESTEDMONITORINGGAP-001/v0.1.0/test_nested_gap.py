from itertools import product
import unittest
from nested_gap import solve


def literal(rows,h,choose,prices):
    hist=[() for _ in rows];full=[() for _ in rows];bill=[0 for _ in rows]
    valid=True
    for t in range(h):
        for v,(a,l,k) in enumerate(rows):
            down=t in range(a,a+l);mark=t==k
            prev=hist[v]
            read=down and choose(t,prev)
            bill[v]+=read*prices[t]
            hist[v]+=(('down' if down else 'up',mark if read or not down else None),)
            full[v]+=(('down' if down else 'up',mark),)
        valid &= all((hist[i]==hist[j])==(full[i]==full[j]) for i in range(len(rows)) for j in range(i))
    return valid,max(bill)


class Checks(unittest.TestCase):
    def test_literal_fixed_and_adaptive(self):
        count=0
        for m in range(1,9):
            for prices0 in ([1]*m,list(range(1,m+1)),list(range(m,0,-1)),[1+(j%3) for j in range(m)]):
                ans=solve(prices0);h=m+1;rows=ans['calendars'];cost=prices0+[0]
                fixed=[]
                for flags in product((False,True),repeat=h):
                    ok,b=literal(rows,h,lambda t,prior:flags[t],cost)
                    if ok:fixed.append(b)
                    count+=1
                self.assertEqual(min(fixed),ans['fixed_worst_cost'])
                self.assertEqual(literal(rows,h,lambda t,prior:not any(x=='down' for x,k in prior),cost),
                                 (True,ans['adaptive_worst_cost']))
        self.assertEqual(count,4080)
    def test_bounds(self):
        for value in ([],[False],[0],[1.5],[-1],[1]*65):
            with self.assertRaises(ValueError):solve(value)
        self.assertEqual(solve([2,5,7])['adaptive_worst_cost'],7)

if __name__=="__main__":unittest.main()
