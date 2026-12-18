import unittest
from fractions import Fraction as F
from itertools import product
from switch_price import solve
class Exact(unittest.TestCase):
    def test_enumeration(self):
        total=0
        for cost in [((5,9),(8,6)),((0,7),(4,4),(8,1))]:
            for scale in range(5):
                fee=tuple(tuple(0 if i==j else scale*(1+(i+2*j)%3) for j in range(len(cost))) for i in range(len(cost)))
                for n in range(1,6):
                    opts=[]
                    for seq in product(range(len(cost)),repeat=n):
                        c=sum(fee[a][b] for a,b in zip(seq,seq[1:]+seq[:1]))
                        worst=max(sum(cost[i][j] for i in seq) for j in range(2))
                        opts.append((F(c+worst,n),c))
                        total+=1
                    score,c,p=solve(cost,fee,n)
                    self.assertEqual((score,c),min(opts))
                    self.assertEqual(c,sum(fee[a][b] for a,b in zip(p,p[1:]+p[:1])))
        print(total,"literal campaigns")
