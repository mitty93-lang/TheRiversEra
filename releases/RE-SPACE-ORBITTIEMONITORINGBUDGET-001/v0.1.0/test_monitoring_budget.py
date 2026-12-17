"""Exhaustive mask enumeration, independently using prefix partitions."""
import itertools
import unittest
from random import Random
from monitoring_budget import minimum_monitoring


def signatures(horizon, rows, mask):
    histories = [() for _ in rows]
    partitions = []
    for t in range(horizon):
        for i, (start,length,loss) in enumerate(rows):
            outage = t in range(start,start+length)
            event = (outage, None if outage and t not in mask else t == loss)
            histories[i] += (event,)
        partitions.append(frozenset(
            frozenset(i for i,s in enumerate(histories) if s==typ)
            for typ in histories
        ))
    return partitions


class Tests(unittest.TestCase):
    def test_direct_example(self):
        rows=[(0,1,0),(0,1,4),(2,2,2),(2,2,3)]
        got=minimum_monitoring(6, rows)
        self.assertEqual(got["minimum_slots"],[0,2])
        self.assertEqual(got["cardinality"],2)
        self.assertEqual(got["calendar_count"],5)
        for w in got["witnesses"]:
            ab=[w["calendar_a"],w["calendar_b"]]
            t=w["slot"]
            self.assertEqual(signatures(6,ab,set(range(6)))[:t],signatures(6,ab,set())[:t])
            self.assertNotEqual(signatures(6,ab,{t})[t],signatures(6,ab,set())[t])

    def test_exhaustive_mask_oracle(self):
        rng=Random(202612172020)
        count=0
        for h in range(2,7):
            u=[(a,n,k) for a in range(h) for n in range(1,h-a+1) for k in range(h)]
            for _ in range(20):
                sc=rng.sample(u,rng.randrange(1,min(len(u),10)+1))
                required=set(minimum_monitoring(h,sc)["minimum_slots"])
                rows=[(-1,0,-1),*sc]
                full=signatures(h,rows,set(range(h)))
                for flags in itertools.product((False,True), repeat=h):
                    mask={i for i,b in enumerate(flags) if b}
                    self.assertEqual(signatures(h,rows,mask)==full,required<=mask)
                    count+=1
        self.assertEqual(count,2480)

    def test_dedup_and_ordinary_observation(self):
        z=minimum_monitoring(4,[(0,1,2),(0,1,2),(0,1,3),(1,1,1)])
        self.assertEqual((z["minimum_slots"],z["calendar_count"]),([],4))
        for invalid in ([],[(True,1,1)],[(0,3,1)],[(1,1,-1)],[(0,0,1)]):
            with self.assertRaises(ValueError):
                minimum_monitoring(2,invalid)

if __name__=="__main__":
    unittest.main()
